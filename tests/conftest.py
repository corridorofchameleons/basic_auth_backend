import pytest
from uuid import uuid4
from datetime import timedelta
from jose import jwt

from core.config import get_settings
from core.jwt_handler import _create_token, create_refresh_token

settings = get_settings()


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
