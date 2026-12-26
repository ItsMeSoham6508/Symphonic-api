from pathlib import Path
from typing import List
import uuid
import mutagen as mt
from fastapi import  UploadFile, APIRouter
from utils import Logger
from utils import writeb_to_file

router = APIRouter()

@router.post('/upload-single')
async def upload_single_file(file: UploadFile):
    logger = Logger("upload_endpoints.txt")

    if not validate_file(file=file):
        return {"data": "literally not real"}

    else:
        if file.filename:
            Path.mkdir(Path("songs") / file.filename.split(".")[0], exist_ok=True)
            filepath = Path("songs") / file.filename.split(".")[0] / file.filename

            if filepath.exists():
                logger.info(msg=f"{filepath} already exists. From: {__name__}")
                return {"data": "this already exists"}

            content = await file.read()
            if content is not None:
                writeb_to_file(path=filepath, content=content)

            return {"filename": file.filename}
    return {"data": "fail bru"}

@router.post('/upload-multiple')
async def upload_multiple_file(files: List[UploadFile]):
    result = {}
    for file in files:
        res = await upload_single_file(file=file)
        result = {**result, f'{uuid.uuid4()}': {**res}}

    return result

# @PendingDeprecationWarning("this shit is f*****g garbage")
# def _transcribe_audio(file: str):
#     import ssl
#     ssl._create_default_https_context = ssl._create_unverified_context
#     model = whisper.load_model("small")
#     result = model.transcribe(file)
#     return result

def validate_file(file: UploadFile) -> bool:
    logger = Logger('endpoints.txt')
    try:
        f = mt.File(file.file)
        return f is not None
    except mt.MutagenError as err:
        logger.error(f"Error: {err}")
        return False