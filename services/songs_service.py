import shutil
from urllib.parse import urlparse, parse_qs
from sqlalchemy.orm import Session
from db.models import PlaylistSongTenancies, Playlists, Songs
from services.services_classes import (
    AppService, 
    PlaylistBase, 
    PlaylistSongTenancy, 
    SongBase, 
    UpdatePlaylistBase, 
    UpdateSongBase
)
from utils.logger import Logger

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
            img_file_path=song.img_file_path
        )
        self.db.add(db_song)
        self.db.commit()
        self.db.refresh(db_song)
        return db_song

    def create_playsong_association(self, association: PlaylistSongTenancy):
        db_playsong_association = PlaylistSongTenancies(song_id=association.song_id, playlist_id=association.playlist_id)
        self.db.add(db_playsong_association)
        self.db.commit()
        self.db.refresh(db_playsong_association)
        return db_playsong_association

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

    # def is_supported(url):
    #     extractors = 
    #     for e in extractors:
    #         if e.suitable(url) and e.IE_NAME != 'generic':
    #             return True
    #     return False

    def check_url_exists(self, url: str):
        logger = Logger('custom.txt')
        parse_result = urlparse(url=url)
        if not parse_result:
            return True
        if parse_result.netloc not in ["music.youtube.com", "www.youtube.com", "youtube.com", "m.youtube.com"]:
            return True
        try:
            v_param = parse_qs(parse_result.query)['v'][0]
            result = self.db.query(Songs).filter(Songs.yt_id == v_param).all()
            
            logger.info(f"{result}, vparam={v_param}")
            if result is None or result == []:
                return False
        except KeyError as err:
            logger.error(f"KeyError: {err}")
            return True
        except Exception as err:
            logger.error(f"Error: {err}" + str(type(err).__name__)) 
            return True

        logger.info(f"{url} exists in db alr")
        return True

    def get_playsong_association(self, association: PlaylistSongTenancy):
        playsong_association = self.db.query(
            PlaylistSongTenancies
        ).filter(
            PlaylistSongTenancies.playlist_id == association.playlist_id 
            and PlaylistSongTenancies.song_id == association.song_id
        ).first()
        return playsong_association

    def update_song(self, update_song: UpdateSongBase):
        if (song := self.get_song_by_id(song_id=update_song.update_id)) is not None:
            song.yt_id = update_song.yt_id
            song.title = update_song.title
            song.artist = update_song.artist
            song.webpage_url = update_song.webpage_url
            song.album = update_song.album
            song.release_year = update_song.release_year
            song.directory_path = update_song.directory_path
            song.song_file_path = update_song.song_file_path
            song.lyrics_file_path = update_song.lyrics_file_path
            self.db.commit()
            return song
        return None

    def update_playlist(self, update_playlist: UpdatePlaylistBase):
        if (playlist := self.get_playlist_by_id(playlist_id=update_playlist.id)):
            playlist.description = update_playlist.description
            playlist.playlist_name = update_playlist.playlist_name
            self.db.commit()
            return playlist
        return None

    def delete_playsong_association(self, association: PlaylistSongTenancy):
        if (playsong_association := self.get_playsong_association(association=association)):
            self.db.delete(playsong_association)
            self.db.commit()
            return playsong_association
        return None

    def delete_song(self, delete_id: int):
        if (song := self.get_song_by_id(song_id=delete_id)) is not None:
            folder = song.directory_path
            song.playlists.clear()
            self.db.delete(song)
            self.db.commit()
            shutil.rmtree(folder)
            return song
        return None

    def delete_playlist(self, delete_id: int):
        if (playlist := self.get_playlist_by_id(playlist_id=delete_id)) is not None:
            playlist.songs.clear()
            self.db.delete(playlist)
            self.db.commit()
            return playlist
        return None