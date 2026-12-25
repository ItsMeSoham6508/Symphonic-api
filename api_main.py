from fastapi import FastAPI
from routes import setup_all_endpoints
import models
from database import engine

app = FastAPI()
models.Base.metadata.create_all(bind=engine)
app = setup_all_endpoints(app=app)
