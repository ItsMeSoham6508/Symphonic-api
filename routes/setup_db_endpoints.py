
from typing import Annotated
from fastapi import APIRouter, Depends, FastAPI
from pydantic import BaseModel
from database import SessionLocal
from sqlalchemy.orm import Session
from models import Playlists, Songs
from services import SongsService

class PlaylistBase(BaseModel):
    playlist_name: str
    description: str

class SongBase(BaseModel):
    yt_id: str
    title: str
    artist: str | None
    webpage_url: str | None
    album: str | None
    release_year: int | None
    directory_path: str | None
    song_file_path: str | None
    lyrics_file_path: str | None

class PlaylistSongTenancy(BaseModel):
    song_id: int
    playlist_id: int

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
    db_playlist = Playlists(playlist_name=playlist.playlist_name, description=playlist.description)
    db.add(db_playlist)
    db.commit()
    db.refresh(db_playlist)

@router.post('/songs-list/')
async def create_song(song: SongBase, db: db_dependency):
    db_song = Songs(
        yt_id=song.yt_id,
        title=song.title,
        artist=song.artist,
        webpage_url=song.webpage_url,
        album=song.album,
        release_year=song.release_year,
        directory_path=song.directory_path,
        song_file_path=song.song_file_path,
        lyrics_file_path=song.lyrics_file_path,
    )
    db.add(db_song)
    db.commit()
    db.refresh(db_song)

@router.get('/playlist/' + '{playlist_id}')
async def get_playlist_by_id(playlist_id: int, db: db_dependency):
    result = db.query(Playlists).filter(Playlists.id == playlist_id).first()
    return {"data": result}

@router.get('/playlist')
async def get_all_playlists(db: db_dependency):
    result = db.query(Playlists).all()
    return {"data": result}

@router.get('/songs-list/' + '{playlist_id}')
async def get_songs_from_playlist(playlist_id: int, db: db_dependency):
    playlist = db.query(Playlists).filter(Playlists.id == playlist_id).first()
    return {"data": playlist.songs}

@router.get('/playlist-list/' + '{song_id}')
async def get_playlists_from_song(song_id: int, db: db_dependency):
    song = db.query(Songs).filter(Songs.id == song_id).first()
    return {"data": song.playlists}
    

@router.get('/songs')
async def get_all_songs(db: db_dependency):
    result = db.query(Songs).all()
    return {"data": result}

@router.get('/songs/' + '{song_id}')
async def get_song_by_id(song_id: int, db: db_dependency):
    result = db.query(Songs).filter(Songs.id == song_id).first()
    return {"data": result}
