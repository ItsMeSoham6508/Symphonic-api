import uuid
from pathlib import Path
from typing import Annotated

import mutagen as mt
from fastapi import APIRouter, Depends, UploadFile
from sqlalchemy.orm import Session

from db import SessionLocal
from services.upload_service import UploadService
from utils import Logger

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]

@router.post('/upload-single')
async def upload_single_file(file: UploadFile, db: db_dependency):
    await UploadService(db).validate_file(file=file)
    result = await UploadService(db).upload_file(file=file)
    return {
        "data": result
    }
    

@router.post('/upload-multiple')
async def upload_multiple_file(files: list[UploadFile], db: db_dependency):
    result = {}
    for file in files:
        res = await upload_single_file(file=file, db=db)
        result[file.filename] = res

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