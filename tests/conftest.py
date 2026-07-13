import pytest
from uuid import uuid4
from datetime import timedelta

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

from core.config import get_settings, AppSettings
from main import app
from services.jwt import _create_token, create_refresh_token

from database.database import get_session as original_get_session

settings = get_settings()


class TestSettings(AppSettings):
    database_url: str = 'sqlite+aiosqlite:///./testing.db'


@pytest.fixture(scope='session')
def test_settings():
    return TestSettings()


@pytest.fixture(scope="session")
def anyio_backend():
    return "asyncio"  # Для поддержки асинхронности в pytest-asyncio


@pytest.fixture(scope="session")
async def test_engine(test_settings):
    engine = create_async_engine(test_settings.database_url, echo=True)
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest.fixture(scope="module")
async def db_session(test_engine):
    connection = await test_engine.connect()
    trans = await connection.begin()

    TestingSessionLocal = async_sessionmaker(
        bind=connection,
        expire_on_commit=False,
        class_=AsyncSession
    )

    session = TestingSessionLocal()

    yield session

    await trans.rollback()
    await connection.close()
    await session.close()


@pytest.fixture(autouse=True)
def override_get_session(test_settings, db_session):
    """
    Говорим нашему приложению: 'Когда попросишь сессию БД,
    возьми вот эту нашу временную из теста'.
    """

    async def _get_test_session():
        return db_session

    app.dependency_overrides[original_get_session] = _get_test_session
    yield
    app.dependency_overrides.clear()


# @pytest.fixture
# async def test_db_user(db_session: AsyncSession):
#     user = User(
#         email='test@example.com',
#         password=hash_password('password123')
#     )
#     db_session.add(user)
#     await db_session.commit()
#     await db_session.refresh(user)
#     return user


@pytest.fixture
def test_user():
    return {
        "sub": str(uuid4()),
        "role": "admin"
    }


@pytest.fixture
def valid_access_token(test_user):
    token_data = {"sub": test_user["sub"], "role": test_user["role"]}

    expires_delta = timedelta(minutes=settings.access_token_expire_minutes)

    return _create_token(data=token_data, expires_delta=expires_delta)


@pytest.fixture
def invalid_access_token():
    return 'this-is-not-a-token'


@pytest.fixture
def expired_access_token(test_user):
    token_data = {"sub": test_user["sub"], "role": test_user["role"]}

    expires_delta = timedelta(minutes=-1)

    return _create_token(data=token_data, expires_delta=expires_delta)


@pytest.fixture
def tampered_access_token(valid_access_token):
    """
    Берет валидный токен и ломает его сигнатуру (подпись).
    """
    parts = valid_access_token.split('.')

    if len(parts) == 3:
        broken_jwt = f"{parts[0]}.{parts[1]}.broken_signature"
        return broken_jwt

    return valid_access_token


@pytest.fixture
def valid_refresh_token(test_user):
    """
    Возвращает кортеж из (валидная_строка_токена, строка_jti)
    Используется как эталонный токен для тестов безопасности.
    """
    user_id = test_user.get('sub')

    token_str, jti = create_refresh_token(subject=user_id)

    return token_str, jti
