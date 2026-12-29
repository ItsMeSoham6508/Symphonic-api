
from typing import Annotated

from db.database import SessionLocal
from fastapi import APIRouter, Depends
from services import (
    PlaylistBase,
    PlaylistSongTenancy,
    SongBase,
    SongsService,
    UpdatePlaylistBase,
    UpdateSongBase,
)
from sqlalchemy.orm import Session


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
router = APIRouter()

# C - playlist
@router.post('/playlist')
async def create_playlist(playlist: PlaylistBase, db: db_dependency):
    result = SongsService(db).create_playlist(playlist=playlist)
    return {"data": result}

# C - song
@router.post('/songs')
async def create_song(song: SongBase, db: db_dependency):
    result = SongsService(db).create_song(song=song)
    return {"data": result}

# C - playlist song association
@router.post('/playsong-association')
async def create_playsong_association(association: PlaylistSongTenancy, db: db_dependency):
    result = SongsService(db).create_playsong_association(association=association)
    return {"data": result}

# R - playlist
@router.get('/playlist/' + '{playlist_id}')
async def get_playlist_by_id(playlist_id: int, db: db_dependency):
    result = SongsService(db).get_playlist_by_id(playlist_id=playlist_id)
    return {"data": result}

# R - playlist
@router.get('/playlist')
async def get_all_playlists(db: db_dependency):
    result = SongsService(db).get_all_playlists()
    return {"data": result}

# R - songs
@router.get('/songs-list/' + '{playlist_id}')
async def get_songs_from_playlist(playlist_id: int, db: db_dependency):
    result = SongsService(db).get_songs_from_playlist(playlist_id=playlist_id)
    return {"data": result}

# R playlists
@router.get('/playlist-list/' + '{song_id}')
async def get_playlists_from_song(song_id: int, db: db_dependency):
    result = SongsService(db).get_playlists_from_song(song_id=song_id)
    return {"data": result}

# R - songs
@router.get('/songs')
async def get_all_songs(db: db_dependency):
    result = SongsService(db).get_all_songs()
    return {"data": result}

# R - songs
@router.get('/songs/' + '{song_id}')
async def get_song_by_id(song_id: int, db: db_dependency):
    result = SongsService(db).get_song_by_id(song_id=song_id)
    return {"data": result}

# NO need for update playsong, only ever need to add or delete

# U - songs
@router.put('/songs')
async def update_song(update_song: UpdateSongBase, db: db_dependency):
    result = SongsService(db).update_song(update_song=update_song)
    return {"data": result.to_json() if result is not None else None}

# U - playlist
@router.put('/playlist')
async def update_playlist(update_playlist: UpdatePlaylistBase, db: db_dependency):
    result = SongsService(db).update_playlist(update_playlist=update_playlist)
    return {"data": result.to_json() if result is not None else None}

# D - playsong
@router.delete('/playsong-association')
async def delete_playsong_association(association: PlaylistSongTenancy, db: db_dependency):
    result = SongsService(db).delete_playsong_association(association=association)
    return {"data": result}

# D - song
@router.delete('/songs')
async def delete_song(delete_id: int, db: db_dependency):
    result = SongsService(db).delete_song(delete_id=delete_id)
    return {"data": result}

# D - playlist
@router.delete('/playlist')
async def delete_playlist(delete_id: int, db:db_dependency):
    result = SongsService(db).delete_playlist(delete_id=delete_id)
    return {"data": result}