from pathlib import Path
from time import process_time

import mutagen
from fastapi import HTTPException, UploadFile
from mutagen.id3 import ID3, TIT2
from mutagen.mp3 import MP3
from sqlalchemy.orm import Session

from db import Songs
from services.services_classes import AppService, SongBase
from utils import writeb_to_file


class UploadService(AppService):
    def __init__(self, db: Session):
        super().__init__(db=db)

    def get_content_type(self, content_type: str):
        acceptable_audio_types = {
            "mp3": "audio/mpeg",
            "wav": "audio/wav",
            "m4a": "audio/mp4",
            "ogg": "audio/ogg",
        }

        if content_type not in list(acceptable_audio_types.keys()):
            return None

        # for k, v in acceptable_audio_types.items():
        #     if v == content_type:
        #         print("key: " + k)
        #         return k
        return True
            
    
    async def validate_file(self, file: UploadFile):
        file.file.seek(0, 2)
        file_size = file.file.tell()

        await file.seek(0)
        
        if file_size > 1024 * 1024 * 1024 * 5:
            raise HTTPException(status_code=400, detail="File is over 5 gb")

        if self.get_content_type(content_type=file.filename.split(".")[-1]) is None:
            raise HTTPException(status_code=400, detail=f"{file.content_type} is not a supported type for Symphonic. (File: {file.filename})")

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

            # Path.mkdir(dir_path, exist_ok=True)
            content = await file.read()

            if content is None:
                return {
                    "file": file.filename,
                    "completed": False,
                    "reason": "File has no content"
                }

            # writeb_to_file(path=filepath, content=content)

            content_type = self.get_content_type(content_type=file.content_type)
            # print("Content type of file" + content_type)
            result = None
            match (content_type):
                case ".mp3":
                    result = self.process_mp3(file=file)

            # if result:
            #     insert_song = SongBase(
            #         yt_id=None,
            #         title=result['title'],
            #         artist=result['artist'],
            #         webpage_url=None,
            #         album=result['album'],
            #         release_year=int(result['release_year']),
            #         directory_path=str(dir_path),
            #         song_file_path=str(filepath),
            #         lyrics_file_path=None,
            #         img_file_path=None
            #     )
                
            
            return {
                "file": file.filename,
                "completed": True,
                "reason": f"{result}" 
            }

    def process_mp3(self, file: UploadFile):
        f= MP3(file.file)
        t = f.tags
        if t:
            year = t['TDRC'].text[0]
            data = {
                "title": str(t['TIT2'].text[0]),
                "artist": t['TPE1'].text[0],
                "album": t['TALB'].text[0],
                "webpage_url": None,
                "release_year": int(str(year)) if year else None
            }

            # APIC
            pict = t.getall("APIC")
            print(pict)
            # pict_data = pict.data
            # pict_type = pict.mime.split('/')[-1]
            # writeb_to_file(f'test.{pict_type}', pict_data)
            
            return t

        
        
        return None

    
            

        