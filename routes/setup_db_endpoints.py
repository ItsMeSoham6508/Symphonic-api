
from typing import Annotated
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from database import SessionLocal
from sqlalchemy.orm import Session
from services import SongsService, PlaylistSongTenancy, SongBase, PlaylistBase

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
router = APIRouter()

# Crud
@router.post('/playlist')
async def create_playlist(playlist: PlaylistBase, db: db_dependency):
    result = SongsService(db).create_playlist(playlist=playlist)
    return {"data": result}

@router.post('/songs-list/')
async def create_song(song: SongBase, db: db_dependency):
    result = SongsService(db).create_song(song=song)
    return {"data": result}

@router.get('/playlist/' + '{playlist_id}')
async def get_playlist_by_id(playlist_id: int, db: db_dependency):
    result = SongsService(db).get_playlist_by_id(playlist_id=playlist_id)
    return {"data": result}

@router.get('/playlist')
async def get_all_playlists(db: db_dependency):
    result = SongsService(db).get_all_playlists()
    return {"data": result}

@router.get('/songs-list/' + '{playlist_id}')
async def get_songs_from_playlist(playlist_id: int, db: db_dependency):
    result = SongsService(db).get_songs_from_playlist(playlist_id=playlist_id)
    return {"data": result}

@router.get('/playlist-list/' + '{song_id}')
async def get_playlists_from_song(song_id: int, db: db_dependency):
    result = SongsService(db).get_playlists_from_song(song_id=song_id)
    return {"data": result}

@router.get('/songs')
async def get_all_songs(db: db_dependency):
    result = SongsService(db).get_all_songs()
    return {"data": result}

@router.get('/songs/' + '{song_id}')
async def get_song_by_id(song_id: int, db: db_dependency):
    result = SongsService(db).get_song_by_id(song_id=song_id)
    return {"data": result}
