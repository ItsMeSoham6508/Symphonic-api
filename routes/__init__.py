from fastapi import FastAPI

from .setup_song_endpoints import setup_song_endpoints
from .setup_upload_endpoints import setup_upload_endpoints
from .setup_ytdlp_endpoints import setup_ytdlp_endpoints

def setup_all_endpoints(app: FastAPI) -> FastAPI:
    app = setup_ytdlp_endpoints(app=app)
    app = setup_upload_endpoints(app=app)
    app = setup_song_endpoints(app=app)
    return app

__all__ = (
    "setup_song_endpoints",
    "setup_upload_endpoints",
    "setup_ytdlp_endpoints",
    "setup_all_endpoints"
)