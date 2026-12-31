from pathlib import Path
from typing import override

from yt_dlp.postprocessor import PostProcessor

from db.database import SessionLocal
from services import SongBase
from services.songs_service import SongsService


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class DBPostProcessor(PostProcessor):
    def __init__(self) -> None:
        super().__init__(downloader=None)

    @override
    def run(self, info) -> tuple[dict]:
        try:
            new_path = Path(info["new_path"])
            song_info = info['pertinent_info']

            insert_song = SongBase(
                yt_id=song_info['id'],
                title=song_info['title'],
                artist=song_info['artist'],
                webpage_url=song_info['webpage_url'],
                album=song_info['album'],
                release_year=int(song_info['year']),
                lyrics_file_path=str(info['lyrics_filepath']),
                song_file_path=str(new_path),
                directory_path=str(new_path.parent),
                img_file_path=str(info['thumbnail_path'])
            )

            db = SessionLocal()
            created_song = SongsService(db).create_song(song=insert_song)

        except Exception as err:
            print(err)

        return [], info