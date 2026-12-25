from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse


def setup_song_endpoints(app: FastAPI) -> FastAPI:
    base_url = "/api/songs"

    @app.get(f'{base_url}/')
    async def stream_song(song_title: str):
        filepath = Path("songs") / song_title
        if not filepath.is_dir():
            return {"data": "This song does not exist"}

        file_list = filepath.iterdir()
        correct = None

        for file in file_list:
            if file is None:
                continue
            if file.suffix in ['.mp3', '.wav', '.mp4']:
                correct = file
                break

        if correct is None:
            return {"data": "no song in dir"}

        media_types = {
            ".mp3": "audio/mpeg",
            ".wav": "audio/wav",
            ".m4a": "audio/mp4",
            ".ogg": "audio/ogg",
        }

        return FileResponse(
            path=correct, 
            media_type=media_types.get(correct.suffix.lower()),
            filename=correct.name
        )
    
    return app