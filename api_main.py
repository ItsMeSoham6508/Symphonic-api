from fastapi import FastAPI

from routes import setup_all_endpoints

app = FastAPI()
app = setup_all_endpoints(app=app)