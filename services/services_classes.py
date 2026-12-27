from pydantic import BaseModel
from sqlalchemy.orm import Session

class DBSessionMixin:
    def __init__(self, db: Session):
        self.db: Session = db

class AppService(DBSessionMixin):
    pass

class PlaylistBase(BaseModel):
    playlist_name: str
    description: str

class UpdatePlaylistBase(BaseModel):
    id: int
    playlist_name: str
    description: str

class SongBase(BaseModel):
    yt_id: str = "None"
    title: str
    artist: str | None
    webpage_url: str | None
    album: str | None
    release_year: int | None
    directory_path: str | None
    song_file_path: str | None
    lyrics_file_path: str | None
    img_file_path: str | None

class UpdateSongBase(BaseModel):
    update_id: int
    yt_id: str = "None"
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