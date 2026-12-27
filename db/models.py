from sqlalchemy import String, Integer, ForeignKey, Column, Table
from db.database import Base
from sqlalchemy.orm import relationship

class PlaylistSongTenancies(Base):
    __tablename__ = "playlist_song_tenancy"

    song_id = Column(Integer, ForeignKey("songs.id", ondelete="CASCADE"), primary_key=True)
    playlist_id = Column(Integer, ForeignKey("playlists.id", ondelete="CASCADE"), primary_key=True)

    def to_json(self):
        return {
            "song_id": self.song_id,
            "playlist_id": self.playlist_id
        }

class Playlists(Base):
    __tablename__ = "playlists"

    id = Column(Integer, primary_key=True, index=True)
    playlist_name = Column(String(255), index=True)
    description = Column(String(255), index=True)
    songs = relationship('Songs', secondary='playlist_song_tenancy', back_populates='playlists')

    def to_json(self, include_songs=True):
        return {
            "id": self.id,
            "playlist_name": self.playlist_name,
            "description": self.description,
            "songs": [song.to_json(include_playlists=False) for song in self.songs]
            if include_songs else []
        }

class Songs(Base):
    __tablename__ = "songs"

    id = Column(Integer, primary_key=True, index=True)
    yt_id = Column(String(20), index=True, nullable=False)
    title = Column(String(100), index=True, nullable=False)
    artist = Column(String(64), index=True)
    webpage_url = Column(String, index=True)
    album = Column(String(100), index=True)
    release_year = Column(Integer, index=True)
    directory_path = Column(String)
    song_file_path = Column(String)
    lyrics_file_path = Column(String)
    img_file_path = Column(String)
    playlists = relationship('Playlists', secondary='playlist_song_tenancy', back_populates='songs')

    def to_json(self, include_playlists=True):
        return {
            "id": self.id,
            "yt_id": self.yt_id,
            "title": self.title,
            "artist": self.artist,
            "webpage_url": self.webpage_url,
            "album": self.album,
            "release_year": self.release_year,
            "directory_path": self.directory_path,
            "song_file_path": self.song_file_path,
            "lyrics_file_path": self.lyrics_file_path,
            "img_file_path": self.img_file_path,
            "playlists": [playlist.to_json(include_songs=False) for playlist in self.playlists]
            if include_playlists else []
        }