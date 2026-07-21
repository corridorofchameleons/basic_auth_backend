from contextlib import asynccontextmanager
from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware

from api.auth import router as auth_router
from api.users import router as user_router
from database.database import create_db_and_tables


@asynccontextmanager
async def lifespan(app_: FastAPI):
    await create_db_and_tables()
    yield

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],

    expose_headers=["set-cookie"],
)

app.include_router(auth_router)
app.include_router(user_router)


@app.post("/debug_cookie")
def debug_set_cookie():
    """Чистая проверка установки куки"""
    response = Response(content="OK", media_type="text/plain")
    response.set_cookie(
        key="test_jwt",
        value="hello_world",
        httponly=True,
        path="/"
    )
    return response
