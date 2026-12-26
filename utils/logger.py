from utils.util import read_file, write_to_file
import datetime
from pathlib import Path

class Logger:
    def __init__(self, filepath: str):
        self.filepath = filepath

    def read_write_log(self, content: str) -> None:
        if content is None:
            return

        prev = ""
        if Path(self.filepath).exists():
            prev = read_file(path=self.filepath)

        new_content = prev + content
        write_to_file(self.filepath, new_content)

    def get_formatted_time(self):
        now = datetime.datetime.now()
        return now.strftime("%m-%d-%Y: %I:%M:%S %p")

    def info(self, msg: str) -> None:
        message = f"[{self.get_formatted_time()}]\n[LOG: INFO]\n{msg}\n\n"
        self.read_write_log(message)

    def debug(self, msg: str) -> None:
        message = f"[{self.get_formatted_time()}]\n[LOG: DEBUG]\n{msg}\n\n"
        self.read_write_log(message)

    def warning(self, msg: str) -> None:
        message = f"[{self.get_formatted_time()}]\n[LOG: WARNING]\n{msg}\n\n"
        self.read_write_log(message)

    def error(self, msg: str) -> None:
        message = f"[{self.get_formatted_time()}]\n[LOG: ERROR]\n{msg}\n\n"
        self.read_write_log(message)

    def critical(self, msg: str) -> None:
        message = f"[{self.get_formatted_time()}]\n[LOG: CRITICAL]\n{msg}\n\n"
        self.read_write_log(message)