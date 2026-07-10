from contextlib import asynccontextmanager
from fastapi import FastAPI
from api.auth import router as auth_router
from api.users import router as user_router
from database.database import create_db_and_tables


@asynccontextmanager
async def lifespan(app_: FastAPI):
    await create_db_and_tables()
    yield

app = FastAPI(lifespan=lifespan)
app.include_router(auth_router)
app.include_router(user_router)
