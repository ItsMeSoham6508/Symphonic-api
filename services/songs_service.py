from typing import Annotated
from fastapi import Depends
from pydantic import BaseModel
from requests import Session
from database import SessionLocal
from models import Playlists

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

#https://www.youtube.com/watch?v=H9Blu0kWdZE
class SongsService:
    def __init__(self):
        pass

    async def create_playlist(self, playlist: PlaylistBase, db: db_dependency):
        db_playlist = Playlists(playlist_name=playlist.playlist_name, description=playlist.description)
        db.add(db_playlist)
        db.commit()
        db.refresh(db_playlist)
        return db_playlist

    