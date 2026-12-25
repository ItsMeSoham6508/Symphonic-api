import asyncio
from fastapi import FastAPI
from song_utils.song_downloader import SongDownloader
from song_utils.song_pipeline import SongPipeline
from song_utils.song_queue import SongQueue, SongTask, SongTaskState
from pydantic import BaseModel

class UrlList(BaseModel):
    url_list: list[str]

def setup_ytdlp_endpoints(app: FastAPI) -> FastAPI:
    base_url = "/api/ytdlp"

    @app.get(f'{base_url}/')
    def root():
        return {"message": "POST: /download-song, BODY: UrlList"}

    @app.get(f'{base_url}/song-info')
    async def song_info(url: str):
        songdl = SongDownloader()
        is_playlist = songdl.is_playlist(song_task=SongTask(url=url, reque=0, state=SongTaskState.PENDING))
        if is_playlist:
            list_info = songdl.get_playlist_info(url=url)
            return {"data": list_info}
        else:
            info = songdl.get_song_info(url=url)
            return {"data": info}

    @app.post(f'{base_url}/download-song')
    async def download_song(url_list: UrlList):
        song_dl = SongDownloader(format="mp3", output_dir="songs")
        my_queue = SongQueue(reque_max=1, url_list=url_list.url_list)
        my_pipeline = SongPipeline(song_downloader=song_dl, song_queue=my_queue)

        run_task = asyncio.create_task(my_pipeline.run())
        result = await run_task

        return {"data": result}

    return app