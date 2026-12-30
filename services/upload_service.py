from pathlib import Path
from time import process_time

import magic
import mutagen
from fastapi import HTTPException, UploadFile
from mutagen.id3 import ID3, TIT2
from mutagen.mp3 import MP3
from pydantic import BaseModel
from sqlalchemy.orm import Session

from db import Songs
from services.services_classes import AppService, SongBase
from utils import writeb_to_file


class MetadataWrapper(BaseModel):
    title: str = None
    album: str = None
    artist: str = None
    release_year: int = None
    webpage_url: str = None
    img_file_path: str = None

class UploadService(AppService):
    def __init__(self, db: Session):
        super().__init__(db=db)

    def get_content_type(self, content_type: str, not_mtype: bool = False):
        acceptable_audio_types = {
            "mp3": "audio/mpeg",
            "wav": "audio/wav",
            "m4a": "audio/mp4",
            "ogg": "audio/ogg",
        }

        if not_mtype:
            for k in list(acceptable_audio_types.keys()):
                if k == content_type:
                    return k
            return None

        if content_type not in list(acceptable_audio_types.values()):
            return None
        else:
            for k,v in acceptable_audio_types.items():
                if v == content_type:
                    return k

        
    async def validate_file(self, file: UploadFile):
        file.file.seek(0, 2)
        file_size = file.file.tell()

        await file.seek(0)
        
        if file_size > 1024 * 1024 * 1024 * 5:
            raise HTTPException(status_code=400, detail="File is over 5 gb")

        f = mutagen.File(file.file)

        if f is None:
            raise HTTPException(status_code=400, detail=f"{file.filename} is not a valid audio file")

    async def upload_file(self, file: UploadFile) -> dict[str, str | bool]:
        if file.filename:
            dir_path = Path("songs") / file.filename.split(".")[0]
            filepath = Path("songs") / file.filename.split(".")[0] / file.filename
            if self.db.query(Songs).filter(Songs.song_file_path == str(filepath)).first() is not None:
                return {
                    "file": file.filename,
                    "completed": False,
                    "reason": "File already exists on server"
                }

            Path.mkdir(dir_path, exist_ok=True)
            await file.seek(0)
            content = await file.read()

            if content is None:
                return {
                    "file": file.filename,
                    "completed": False,
                    "reason": "File has no content"
                }

            writeb_to_file(path=filepath, content=content)

            content_type = self.get_content_type(content_type=file.filename.split(".")[-1], not_mtype=True)
            # print("Content type of file" + content_type)
            result = None
            print("fds")
            match (content_type):
                case "mp3":
                    result = self.process_mp3(file=str(filepath), dir_path=dir_path)

            if result:
                insert_song = SongBase(
                    yt_id=None,
                    title=result.title if result.title else file.filename,
                    artist=result.artist if result else "Unknown",
                    webpage_url=None,
                    album=result.album if result else "Unknown",
                    release_year=result.release_year if result else None,
                    directory_path=str(dir_path),
                    song_file_path=str(filepath),
                    lyrics_file_path=None,
                    img_file_path=result.img_file_path if result.img_file_path else None
                )
                
            
            return {
                "file": file.filename,
                "completed": True,
                "reason": f"{insert_song.model_dump_json()}" 
            }

    def process_mp3(self, file: Path, dir_path: Path) -> MetadataWrapper:
        metadata = MetadataWrapper()
        t = ID3(file)
        if t:
            year = int(str(t['TDRC'].text[0])) if t.getall('TDRC') != [] else None
            metadata.release_year = year
            metadata.title = str(t['TIT2'].text[0]) if t.getall('TIT2') else None
            metadata.artist = t['TPE1'].text[0] if t.getall('TPE1') else None
            metadata.album = t['TALB'].text[0] if t.getall('TALB') else None

        pict = t.getall('APIC')
        
        if len(pict) > 0:
            pict = pict[0]
            pict_data = pict.data
            pict_type = pict.mime.split('/')[-1]
            img_path = dir_path / f"image.{pict_type}"
            writeb_to_file(img_path, pict_data)
            metadata.img_file_path = str(img_path)
        
        return metadata