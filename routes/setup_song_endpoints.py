import os
from pathlib import Path
from fastapi import APIRouter
from fastapi.responses import FileResponse

from db.database import SessionLocal
from services.songs_service import SongsService

router = APIRouter()

# @router.get('/')
# async def stream_song(song_title: str):
#     filepath = Path("songs") / song_title
#     if not filepath.is_dir():
#         return {"data": "This song does not exist"}

#     file_list = filepath.iterdir()
#     correct = None

#     for file in file_list:
#         if file is None:
#             continue
#         if file.suffix in ['.mp3', '.wav', '.mp4']:
#             correct = file
#             break

#     if correct is None:
#         return {"data": "no song in dir"}

#     media_types = {
#         ".mp3": "audio/mpeg",
#         ".wav": "audio/wav",
#         ".m4a": "audio/mp4",
#         ".ogg": "audio/ogg",
#     }

#     return FileResponse(
#         path=correct, 
#         media_type=media_types.get(correct.suffix.lower()),
#         filename=correct.name
#     )


@router.get('/test')
async def stream_song_id(song_id: int):
    db = SessionLocal()
    result = SongsService(db).get_song_by_id(song_id=song_id)
    if result is None:
        return {"data": "No song of this id exists"}

    song_path = Path(result.song_file_path)

    media_types = {
        ".mp3": "audio/mpeg",
        ".wav": "audio/wav",
        ".m4a": "audio/mp4",
        ".ogg": "audio/ogg",
    }

    return FileResponse(
        path=song_path,
        media_type=media_types.get(song_path.suffix.lower()),
        filename=song_path.name
    )

@router.get('/image')
async def get_image(song_id: int):
    db = SessionLocal()
    result = SongsService(db).get_song_by_id(song_id=song_id)
    if result is None:
        return {"data": "No song of this id exists"}

    image_path = Path(result.img_file_path)

    if not image_path:
        return {"data": None}

    return FileResponse(
        path=image_path,
        filename=image_path.name
    )

@router.get('/size')
async def get_library_size():
    size = 0
    for path, dirs, files in os.walk("songs"):
        for f in files:
            fp = os.path.join(path, f)
            size += os.path.getsize(fp)

    file_size_kb = size / 1024
    file_size_mb = file_size_kb / 1024
    file_size_gb = file_size_mb / 1024

    return {
        "KB": f"{file_size_kb:.2f} KB",
        "MB": f"{file_size_mb:.2f} MB",
        "GB": f"{file_size_gb:.2f} GB"
    }