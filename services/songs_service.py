from pydantic import BaseModel
from sqlalchemy.orm import Session
from models import Playlists, Songs
from services.services import AppService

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

#https://www.youtube.com/watch?v=H9Blu0kWdZE
class SongsService(AppService):
    def __init__(self, db: Session):
        super().__init__(db=db)

    def create_playlist(self, playlist: PlaylistBase):
        db_playlist = Playlists(playlist_name=playlist.playlist_name, description=playlist.description)
        self.db.add(db_playlist)
        self.db.commit()
        self.db.refresh(db_playlist)
        return db_playlist

    def create_song(self, song: SongBase):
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
        self.db.add(db_song)
        self.db.commit()
        self.db.refresh(db_song)
        return db_song

    def get_playlist_by_id(self, playlist_id: int):
        result = self.db.query(Playlists).filter(Playlists.id == playlist_id).first()
        return result

    def get_all_playlists(self):
        result = self.db.query(Playlists).all()
        return result

    def get_songs_from_playlist(self, playlist_id: int):
        playlist = self.db.query(Playlists).filter(Playlists.id == playlist_id).first()
        if playlist:
            return playlist.songs

    def get_playlists_from_song(self, song_id: int):
        song = self.db.query(Songs).filter(Songs.id == song_id).first()
        if song:
            return song.playlists

    def get_all_songs(self):
        result = self.db.query(Songs).all()
        return result

    def get_song_by_id(self, song_id: int):
        result = self.db.query(Songs).filter(Songs.id == song_id).first()
        return result