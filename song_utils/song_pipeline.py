import asyncio
from random import randint
from song_utils.song_downloader import SongDownloader
from song_utils.song_queue import SongQueue, SongTask, SongTaskState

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

            is_playlist = self.song_downloader.is_playlist(song_task=task)

            if is_playlist:
                self.handle_playlist_url(song_task=task)
                continue

            task.state = SongTaskState.IN_PROGRESS
            download_task = asyncio.create_task(self.download_job(song_task=task))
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