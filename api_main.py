from fastapi import FastAPI

from db import engine, models
from routes import setup_all_endpoints

app = FastAPI()
models.Base.metadata.create_all(bind=engine)
app = setup_all_endpoints(app=app)
