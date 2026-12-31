import asyncio
from random import randint

from db.database import SessionLocal
from services.songs_service import SongsService
from song_utils.song_downloader import DownloadTaskResult, SongDownloader
from song_utils.song_queue import SongQueue, SongTask, SongTaskState
from utils.logger import Logger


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

    async def run(self):
        while not self.song_queue.is_empty():
            task: SongTask = self.song_queue.peek()
            # logger = Logger('pipeline.txt')
            is_playlist = self.song_downloader.is_playlist(song_task=task)

            if is_playlist:
                self.handle_playlist_url(song_task=task)
                continue

            db = SessionLocal()
            url_exists = SongsService(db).check_url_exists(url=task.url)
            
            if url_exists:
                removed = self.song_queue.remove()
                self.finished_jobs_queue.add_song(url=removed.url, reque=removed.reque, state=SongTaskState.FAIL)
                # logger.info(f"{task.url} exists")
                continue

            task.state = SongTaskState.IN_PROGRESS
            download_task = asyncio.create_task(self.download_job(song_task=task))
            download_task_result = await download_task


            if download_task_result is None:
                self.song_queue.remove()
                continue

            if download_task_result == DownloadTaskResult.REJECTED:
                self.finished_jobs_queue.add_song(url=task.url, reque=0 , state=SongTaskState.FAIL)
                self.song_queue.remove()
                # logger.info(f"{task.url} got rejected")
                continue
            if download_task_result == DownloadTaskResult.ERR:
                is_reqeued = self.song_queue.reque_first()
                if is_reqeued: 
                    task.state = SongTaskState.PENDING
                    # logger.info(f"{task.url} got requed")
                else:
                    task.state = SongTaskState.FAIL
                    removed_element = self.song_queue.remove()
                    # logger.info(f"{task.url} failed")
                    self.finished_jobs_queue.add_song(url=task.url, state=task.state)

            else:
                removed_element = self.song_queue.remove()
                # logger.info(f"{task.url} succeeded")
                self.finished_jobs_queue.add_song(url=removed_element.url, state=SongTaskState.COMPLETED)

            await asyncio.sleep(randint(5,8))

        return {
            "status": self.return_status()
        }

    async def download_job(self, song_task):
        return await asyncio.to_thread(
            self._download_job,
            song_task=song_task
        )

    def _download_job(self, song_task: SongTask):
        success = self.song_downloader.download_song(url=song_task.url)
        return success

    def summarize_final_job_queue(self) -> None:
        copy_song_queue = self.finished_jobs_queue.copy()
        successful: list[SongTask] = []
        failed: list[SongTask] = []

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

        print()

        print("----Failed Jobs----")
        if (len(failed) == 0):
            print("No failed jobs 😊")
        else:
            for job in failed:
                print(job)

    def return_status(self):
        copy_song_queue = self.finished_jobs_queue.copy()
        successful: list[SongTask] = []
        failed: list[SongTask] = []

        while not copy_song_queue.is_empty():
            task: SongTask = copy_song_queue.remove()
            if task.state == SongTaskState.COMPLETED:
                successful.append(task)
            else:
                failed.append(task)
        status = "=======-SUMMARY OF JOBS-=======\n\n" +  "----Successful Jobs----\n"

        if (len(successful) == 0):
            status += "No successful jobs 😩\n"
        else:
            for job in successful:
                status += str(job) + '\n\n'

        status += '\n'

        status += "----Failed Jobs----\n"
        if (len(failed) == 0):
            status += "No failed jobs 😊\n"
        else:
            for job in failed:
                status += str(job) + '\n\n'
        
        return status