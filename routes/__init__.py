from fastapi import FastAPI

from .setup_song_endpoints import router as song_router
from .setup_upload_endpoints import router as upload_router
from .setup_ytdlp_endpoints import router as ytdlp_router
from .setup_db_endpoints import router as db_router

def setup_all_endpoints(app: FastAPI) -> FastAPI:
    app.include_router(router=upload_router, prefix="/api/upload")
    app.include_router(router=ytdlp_router, prefix="/api/ytdlp")
    app.include_router(router=song_router, prefix="/api/songs")
    app.include_router(router=db_router, prefix="/api/songs-manager")
    return app

__all__ = (
    "setup_song_endpoints",
    "upload_router",
    "setup_ytdlp_endpoints",
    "setup_all_endpoints"
)