import os
from pathlib import Path
from typing import override

from yt_dlp.postprocessor import PostProcessor


class FilePostProcessor(PostProcessor):
    def __init__(self, dir: str) -> None:
        super().__init__(downloader=None)
        self.dir = dir

    # Processes the file into a new file path but does not incude metadata or lyrics file
    @override
    def run(self, info) -> tuple[dict]:
        filepath = Path(info['requested_downloads'][0]['filepath']) 
        song_name = filepath.name.split("[")[0].strip() + filepath.suffix.strip()
        Path.mkdir(Path(self.dir) / info['id'], exist_ok=True)
        new_path = Path(self.dir) / info['id'] / song_name
        os.rename(filepath, new_path)
        info['new_path'] = new_path
        
        return [], info