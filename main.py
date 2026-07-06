from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends
from sqlmodel import Session

from database import engine, create_db_and_tables, get_session

def on_startup():
    create_db_and_tables()

@asynccontextmanager
async def lifespan(app_: FastAPI):
    on_startup()
    yield

app = FastAPI(lifespan=lifespan)

@app.get('/ping')
async def ping():
    return {'message': 'pong'}