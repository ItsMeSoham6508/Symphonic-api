from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .setup_db_endpoints import router as db_router
from .setup_song_endpoints import router as song_router
from .setup_upload_endpoints import router as upload_router
from .setup_ytdlp_endpoints import router as ytdlp_router


def setup_all_endpoints(app: FastAPI) -> FastAPI:
    app.include_router(router=upload_router, prefix="/api/upload")
    app.include_router(router=ytdlp_router, prefix="/api/ytdlp")
    app.include_router(router=song_router, prefix="/api/songs")
    app.include_router(router=db_router, prefix="/api/songs-manager")

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content={"ERROR": f"{exc}"}
        )

    app.add_middleware(
        CORSMiddleware,
        allow_origins = ["*"],
        allow_methods = ["*"],
        allow_headers = ["*"]
    )

    @app.get("/")
    async def root():
        return {"data": "yup"}

    return app

__all__ = (
    "setup_all_endpoints"
)