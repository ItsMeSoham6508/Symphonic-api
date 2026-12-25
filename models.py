from sqlalchemy import String, Integer, ForeignKey, Column, Table
from database import Base
from sqlalchemy.orm import relationship

# class PlaylistSongTenancies(Base):
#     __tablename__ = "playlist_song_tenancy"

#     song_id = Column(Integer, ForeignKey("songs.id"), primary_key=True)
#     playlist_id = Column(Integer, ForeignKey("playlists.id"), primary_key=True)

playlist_song_tenancy = Table(
    'playlist_song_tenancy', 
    Base.metadata, 
    Column('song_id', Integer, ForeignKey("songs.id")),
    Column('playlist_id', Integer, ForeignKey("playlists.id"))
)

class Playlists(Base):
    __tablename__ = "playlists"

    id = Column(Integer, primary_key=True, index=True)
    playlist_name = Column(String(255), index=True)
    description = Column(String(255), index=True)
    songs = relationship('Songs', secondary='playlist_song_tenancy', back_populates='playlists')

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
    playlists = relationship('Playlists', secondary='playlist_song_tenancy', back_populates='songs')


# CREATE TABLE playlist_song_tenancy(
# 	song_id INT REFERENCES songs(id),
# 	playlist_id INT REFERENCES playlists(id),
# 	PRIMARY KEY (song_id, playlist_id)
# )

