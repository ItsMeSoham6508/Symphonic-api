from dataclasses import dataclass
from enum import Enum, auto
import urllib.parse as uparse

class SongTaskState(Enum):
    PENDING = auto()
    IN_PROGRESS = auto()
    COMPLETED = auto()
    FAIL = auto()

@dataclass
class SongTask:
    url: str
    reque: int
    state: SongTaskState

class SongQueue:
    def __init__(self, reque_max: int = 0, url_list: list[str] = []):
        self.reque_max = reque_max
        self.data = []
        self.size = 0
        self.rejected_jobs = []
        for url in url_list:
            # if self.validate(url):
            self.add_song(url=url)
            # self.rejected_jobs.append(url)

    def validate(self, url: str) -> bool:
        if type(url) == str:
            parse_result = uparse.urlparse(url=url)
            if parse_result.netloc == "www.youtube.com" or parse_result.netloc == "music.youtube.com":
                return True
        return False

    def add_song(self, url: str, reque: int = 0, state: SongTaskState = SongTaskState.PENDING) -> bool:
        # if not self.validate(url):
        #     return False

        self.data.append(SongTask(url=url, reque=reque, state=state))
        self.size += 1

        return True

    def peek(self) -> str | None:
        if self.is_empty():
            return None

        return self.data[0]

    def remove(self) -> SongTask:
        if self.is_empty():
            return None
        removed_element = self.data.pop(0)
        self.size -= 1
        return removed_element

    def reque_first(self) -> bool:
        element = self.remove()
        reque_num = element.reque + 1

        if not (reque_num > self.reque_max):
            self.add_song(url=element.url, reque=reque_num)
            return True

        return False

    def get_size(self):
        return self.size

    def is_empty(self):
        return self.size == 0

    def copy(self):
        copy_queue = SongQueue()
        for task in self.data:
            copy_queue.add_song(url=task.url, reque=task.reque, state=task.state)
        return copy_queue

    def __repr__(self):
        return f'SongQueue: {self.data}'