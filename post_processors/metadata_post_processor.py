from pathlib import Path
from urllib.parse import urlparse
from urllib.request import urlretrieve

import requests
from yt_dlp.postprocessor import PostProcessor

from song_utils.song_downloader import SongDownloader
from utils.logger import Logger
from utils.util import write_to_file, writeb_to_file


class MetadataPostProcessor(PostProcessor):
    def __init__(self) -> None:
        super().__init__(downloader=None)

    def run(self, info):
        logger = Logger('postprocessor.txt')
        try:
            webpage_url = info['webpage_url']
            song_info = SongDownloader().get_song_info(url=webpage_url)
            if song_info is not None:
                song_lyric_params = {
                    "track_name": song_info['title'],
                    "artist_name": song_info['artist'],
                    "album_name": song_info['album'],
                    "duration": song_info['duration_secs']
                }

                song_lyrics = SongDownloader().get_lyrics(infodict=song_lyric_params)

                base_path = Path(f"songs/{song_info['id']}")
                Path.mkdir(base_path, exist_ok=True)

                lyrics_filepath = base_path / "lyrics.lrc"
                metadata_filepath = base_path / "metadata.json"

                info['pertinent_info'] = song_info
                info['lyrics_filepath'] = None
                if song_lyrics is not None:
                    write_to_file(
                        path=lyrics_filepath,
                        content=song_lyrics['syncedLyrics'],
                    )
                    logger.info(f"lyrics written to {song_lyric_params['track_name']}")
                    info['lyrics_filepath'] = lyrics_filepath

                write_to_file(
                    path=metadata_filepath,
                    content=song_info,
                    is_json=True
                )

                thumbnail = song_info["thumbnail"]
                info['thumbnail_path'] = None
                if thumbnail:
                    parse_result = urlparse(thumbnail)
                    suffix = Path(parse_result.path).suffix
                    thumbnail_filepath = base_path / f'image.{suffix.split(".")[-1]}'
                    data = requests.get(thumbnail).content
                    writeb_to_file(thumbnail_filepath, content=data)
                    info['thumbnail_path'] = thumbnail_filepath


        except Exception as err:
            logger.error(f"Error: {err}")

        return [], info