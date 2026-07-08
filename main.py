from contextlib import asynccontextmanager

from fastapi import FastAPI

from database.database import create_db_and_tables


@asynccontextmanager
async def lifespan(app_: FastAPI):
    await create_db_and_tables()
    yield

app = FastAPI(lifespan=lifespan)

@app.get('/ping')
async def ping():
    return {'message': 'pong'}