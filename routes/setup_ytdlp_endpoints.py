import asyncio

from fastapi.routing import APIRouter
from pydantic import BaseModel

from song_utils import add_post_processors
from song_utils.song_downloader import SongDownloader
from song_utils.song_pipeline import SongPipeline
from song_utils.song_queue import SongQueue, SongTask, SongTaskState


class UrlList(BaseModel):
    url_list: list[str]

router = APIRouter()

@router.get('/')
def root():
    return {"message": "POST: /download-song, BODY: UrlList"}

@router.get('/song-info')
async def song_info(url: str):
    songdl = SongDownloader()
    is_playlist = songdl.is_playlist(song_task=SongTask(url=url, reque=0, state=SongTaskState.PENDING))
    if is_playlist:
        list_info = songdl.get_playlist_info(url=url)
        return {"data": list_info}
    else:
        info = songdl.get_song_info(url=url)
        return {"data": info}

@router.post('/download-song')
async def download_song(url_list: UrlList):
    song_dl = SongDownloader(format="mp3", output_dir="songs")
    my_queue = SongQueue(reque_max=1, url_list=url_list.url_list)
    my_pipeline = SongPipeline(song_downloader=song_dl, song_queue=my_queue)
    add_post_processors(song_downloader=song_dl)
    run_task = asyncio.create_task(my_pipeline.run())
    result = await run_task

    return {"data": result}