from yt_dlp.postprocessor import EmbedThumbnailPP

from post_processors.db_post_processor import DBPostProcessor
from post_processors.metadata_post_processor import MetadataPostProcessor
from post_processors.my_post_processor import FilePostProcessor

from .song_downloader import SongDownloader
from .song_pipeline import SongPipeline
from .song_queue import SongQueue, SongTask, SongTaskState


def add_post_processors(song_downloader: SongDownloader) -> SongDownloader:
    song_downloader.ydl.add_post_processor(FilePostProcessor(song_downloader.output_dir), when='after_video')
    song_downloader.ydl.add_post_processor(MetadataPostProcessor(), when='after_video')
    song_downloader.ydl.add_post_processor(DBPostProcessor(), when='after_video')
    song_downloader.ydl.add_post_processor(EmbedThumbnailPP())

__all__ = (
    "SongDownloader",
    "SongPipeline",
    "SongQueue",
    "SongTask",
    "SongTaskState",
    "add_post_processors()"
)