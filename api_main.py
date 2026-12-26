from fastapi import FastAPI
from routes import setup_all_endpoints
import db.models as models
from db.database import engine

app = FastAPI()
models.Base.metadata.create_all(bind=engine)
app = setup_all_endpoints(app=app)
