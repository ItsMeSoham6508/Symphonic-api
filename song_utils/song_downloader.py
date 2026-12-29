from enum import Enum, auto

from yt_dlp import YoutubeDL
import requests
import urllib.parse as uparse

from yt_dlp.utils import DownloadError
from song_utils.song_queue import SongTask

class DownloadTaskResult(Enum):
    REJECTED = auto()
    SUCCESS = auto()
    ERR = auto()

class SongDownloader:
    def __init__(self, format: str = "mp3", output_dir: str = "songs") -> None:
        self.format = format
        self.output_dir = output_dir
        self.opts = {
            'format': 'bestaudio/best',
            'postprocessors': [{  
                'key': 'FFmpegExtractAudio',
                'preferredcodec': self.format,
            }],
            'paths': {
                'home': self.output_dir
            },
            'writethumbnail': True,
            # 'cookiesfrombrowser': ('firefox')
        }
        self.ydl = YoutubeDL(self.opts)

    def download_song(self, url: str) -> bool:
        try:
            self.ydl.download(url_list=[url])
            return DownloadTaskResult.SUCCESS
        except DownloadError as err:
            if "Unsupported URL" in err.msg or "This video is unavailable" in err.msg:
                return DownloadTaskResult.REJECTED
            return DownloadTaskResult.ERR
        except Exception as err:
            print("diddy"+ err)
            return DownloadTaskResult.ERR

    def get_playlist_info(self, url: str) -> dict:
        try:
            information = self.ydl.extract_info(url=url, download=False)
            if information is not None:
                pertinent_info: list[dict] = {
                    'id': information['id'],
                    'title': information['title'],
                    'entries': [
                        {
                            'id': i['id'],
                            "title": i['title'],
                            "artist": i['channel'], # pyright: ignore[reportTypedDictNotRequiredAccess]
                            "webpage_url": i['webpage_url']
                        }
                        for i in information['entries']
                    ]
                }
                return pertinent_info
        except Exception as err:
            print(err)
            return {}

    def get_playlist_urls(self, url: str) -> list[str]:
        try:
            information = self.ydl.extract_info(url=url, download=False)
            url_list = []
            if information is not None:
                for entry in information['entries']:
                    url_list.append(entry['original_url'])
            return url_list
        except Exception as err:
            print(err)
            return []

    def is_playlist(self, song_task: SongTask) -> bool:

        url = song_task.url
        parse_result = uparse.urlparse(url=url)

        if parse_result.path == '/playlist':
            return True

        for i in [
            "https://www.youtube.com/playlist", 
            "https://music.youtube.com/playlist", 
            "https://youtube.com/playlist"
        ]:
            if i in song_task.url:
                return True
        return False

    def get_song_info(self, url: str, download: bool = False) -> dict | None:
        try:
            information = self.ydl.extract_info(url=url, download=download)
            formats = [i["audio_ext"] for i in information["formats"]]
            for x in range(0, formats.count('none')):
                formats.remove('none')
            upload_date = information['upload_date']

            dur_string: str = information['duration_string']
            dur_string_parts: list[int] = [int(i) for i in dur_string.split(":")]
            duration_secs = 0
            if (len(dur_string_parts) == 3):
                duration_secs += dur_string_parts[0] * 60 * 60
                duration_secs += dur_string_parts[1] * 60
                duration_secs += dur_string_parts[2]
            else:
                duration_secs += dur_string_parts[0] * 60
                duration_secs += dur_string_parts[1]

            if ('album' in information):
                album = information['album'] 
            else:
                album = information['title']
            
            pertinent_info = {
                "id": information['id'],
                "title": information['title'],
                "formats_available": formats,
                "artist": information['channel'],
                "webpage_url": information['webpage_url'],
                "album": album,
                "year": upload_date[0:4],
                "duration_secs": duration_secs,
                "thumbnail": information["thumbnail"]
            }

            return pertinent_info
        
        except Exception as err:
            print(err)
            return None

    def get_lyrics(self, infodict: dict):
        api_url = "https://lrclib.net/api/get"
        res = requests.get(url=api_url, params=infodict)
        if (res.status_code == 200):
            return res.json()
        return None

    def copy(self):
        return SongDownloader(format=self.format, output_dir=self.output_dir)