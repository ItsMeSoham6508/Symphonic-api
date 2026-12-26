from yt_dlp import YoutubeDL
import requests
import urllib.parse as uparse

from song_utils.song_queue import SongTask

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
            # 'cookiesfrombrowser': ('firefox',)
        }
        self.ydl = YoutubeDL(self.opts)

    def download_song(self, url: str) -> bool:
        try:
            self.ydl.download(url_list=[url])
        except Exception as err:
            print(err)
            return False
        return True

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
        print(parse_result := uparse.urlparse(url=url))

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
            print("something is happening")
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
                "duration_secs": duration_secs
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

# s = SongDownloader()

# # is playlist
# s1 = SongTask(url="https://youtube.com/playlist?list=PLh2G1hCRfgV0OvSD7Unb4WoJfT0tIMfz_&si=DXAGqqn8FeEpzWYE", reque=0, state=SongTaskState.PENDING)

# # is not
# s2 = SongTask(url="https://music.youtube.com/watch?v=4ahi1T-EqzM&si=LW6cnbeLNiZge86m&drli=1", reque=0, state=SongTaskState.PENDING)

# # youtube music playlist
# s3 = SongTask(url="https://music.youtube.com/playlist?list=PLh2G1hCRfgV2xxMKPox3e3bCQtZu1X-rw&si=sYhYIcpnkG4-N_Vl&drli=1", reque=0, state=SongTaskState.PENDING)

# s4 = SongTask(url="https://m.youtube.com/playlist?list=PLebzEVYe-VjKrfqnhdV5mNoajp7tEWCo2", reque=0, state=SongTaskState.PENDING)

# s.is_playlist(s1)
# s.is_playlist(s4)