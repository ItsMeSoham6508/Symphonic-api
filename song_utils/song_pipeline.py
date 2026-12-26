import asyncio
from pathlib import Path
from random import randint
from song_utils.song_downloader import SongDownloader
from song_utils.song_queue import SongQueue, SongTask, SongTaskState
from utils.util import write_to_file

class SongPipeline:
    def __init__(self, song_downloader: SongDownloader, song_queue: SongQueue):
        self.song_downloader: SongDownloader = song_downloader
        self.song_queue: SongQueue = song_queue
        self.finished_jobs_queue: SongQueue = SongQueue()

    def handle_playlist_url(self, song_task: SongTask):
        playlist_info: list[str] = self.song_downloader.get_playlist_urls(url=song_task.url)
        for url in playlist_info:
            self.song_queue.add_song(url=url)
        self.song_queue.remove()

    # This method consolidates the song metadata and lyrics but not the new file path
    async def run(self):
        while not self.song_queue.is_empty():
            task: SongTask = self.song_queue.peek()

            is_playlist = self.song_downloader.is_playlist(song_task=task)

            if is_playlist:
                self.handle_playlist_url(song_task=task)
                continue

            task.state = SongTaskState.IN_PROGRESS

            # metadata_task = asyncio.create_task(self.metadata_job(song_task=task))
            download_task = asyncio.create_task(self.download_job(song_task=task))

            # metadata_task_result = await metadata_task
            download_task_result = await download_task

            if not download_task_result:
                is_reqeued = self.song_queue.reque_first()
                if is_reqeued: 
                    task.state = SongTaskState.PENDING
                else:
                    task.state = SongTaskState.FAIL
                    removed_element = self.song_queue.remove()
                    self.finished_jobs_queue.add_song(url=task.url, state=task.state)

            else:
                removed_element = self.song_queue.remove()
                self.finished_jobs_queue.add_song(url=removed_element.url, state=SongTaskState.COMPLETED)

            await asyncio.sleep(randint(5,8))

        return {
            "jobs": self.finished_jobs_queue
        }

    # async def metadata_job(self, song_task):
    #     return await asyncio.to_thread(
    #         self._metadata_job,
    #         song_task=song_task
    #     )

    async def download_job(self, song_task):
        return await asyncio.to_thread(
            self._download_job,
            song_task=song_task
        )

    # def _metadata_job(self, song_task: SongTask):
    #     song_info: dict = self.song_downloader.get_song_info(url=song_task.url)

    #     if song_info is not None:
    #         song_lyric_params = {
    #             "track_name": song_info['title'],
    #             "artist_name": song_info['artist'],
    #             "album_name": song_info['album'],
    #             "duration": song_info['duration_secs']
    #         }

    #         song_lyrics = self.song_downloader.get_lyrics(infodict=song_lyric_params)

    #         base_path = Path(f"songs/{song_info['id']}")
    #         Path.mkdir(base_path, exist_ok=True)

    #         lyrics_filepath = base_path / "lyrics.lrc"
    #         metadata_filepath = base_path / "metadata.json"

    #         if song_lyrics is not None:
    #             write_to_file(
    #                 path=lyrics_filepath,
    #                 content=song_lyrics['syncedLyrics'],
    #             )

    #         write_to_file(
    #             path=metadata_filepath,
    #             content=song_info,
    #             is_json=True
    #         )

    def _download_job(self, song_task: SongTask):
        success = self.song_downloader.download_song(url=song_task.url)
        # result = self.song_downloader.get_song_info(url=song_task.url, download=True)
        return success

    def summarize_final_job_queue(self) -> None:
        copy_song_queue = self.finished_jobs_queue.copy()
        successful: list[SongTask] = []
        failed: list[SongTask] = []

        print(copy_song_queue)

        while not copy_song_queue.is_empty():
            task: SongTask = copy_song_queue.remove()
            if task.state == SongTaskState.COMPLETED:
                successful.append(task)
            else:
                failed.append(task)

        

        print("=======-SUMMARY OF JOBS-=======\n")
        print("----Successful Jobs----")
        if (len(successful) == 0):
            print("No successful jobs 😩")
        else:
            for job in successful:
                print(job)

        print("----Failed Jobs----")
        if (len(failed) == 0):
            print("No failed jobs 😊")
        else:
            for job in failed:
                print(job)