from pathlib import Path
import uuid
from yt_dlp.postprocessor import PostProcessor
import json
import os


class MyPostProcessor(PostProcessor):
    def __init__(self, dir: str) -> None:
        super().__init__(downloader=None)
        self.dir = dir

    def run(self, info):
        # print("something is runnint")
        # contents = {}
        # with open("testing.json", "r", encoding="utf-8") as file:
        #     try:
        #         contents = json.load(file)
        #     except json.JSONDecodeError as err:
        #         pass

        # with open("testing.json", "w", encoding='utf-8') as file:
        #     contents[str(uuid.uuid4())] = info
        #     json.dump(contents,fp=file, ensure_ascii=True, indent=4)

        filepath = Path(info['requested_downloads'][0]['filepath']) 
        song_name = filepath.name.split("[")[0].strip() + filepath.suffix.strip()
        Path.mkdir(Path(self.dir) / info['id'], exist_ok=True)
        new_path = Path(self.dir) / info['id'] / song_name
        os.rename(filepath, new_path)

        return [], info