from datetime import timedelta
from uuid import uuid4

import pendulum
from jose import jwt
from sqlmodel import Session, select
from fastapi import Response

from database.database import engine
from models.token_blacklist import TokenBlackList
from core.config import get_settings

settings = get_settings()

def _create_token(data: dict, expires_delta: timedelta) -> str:
    to_encode = data.copy()
    expire = pendulum.now('UTC') + expires_delta
    to_encode.update({'exp': expire.int_timestamp})

    jti = str(uuid4())
    to_encode.update({'jti': jti})

    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt

def create_access_token(data: dict) -> str:
    expires_delta = timedelta(minutes=settings.access_token_expire_minutes)
    return _create_token(data, expires_delta)

def create_refresh_token(subject: str) -> tuple:
    expires_delta = timedelta(days=settings.refresh_token_expire_days)
    to_encode_data = {'sub': subject}
    token_str = _create_token(to_encode_data, expires_delta)

    unverified_payload = jwt.decode(
        token_str,
        settings.secret_key,
        algorithms=[settings.algorithm],
        options={'verify_signature': False}
    )
    jti = unverified_payload.get('jti')
    return token_str, jti

def verify_jwt(token: str) -> dict | None:
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        return payload
    except Exception:
        return None

async def verify_access_token(token: str):
    payload = verify_jwt(token)
    if not payload:
        return None

    jti = payload.get('jti')
    if not jti:
        return None

    async with Session(engine) as session:
        statement = select(TokenBlackList).where(TokenBlackList.jti == jti)
        revoked = await session.exec(statement).first()

        if revoked:
            return None

    return payload

def set_auth_cookies(
        response: Response,
        access_token: str,
        refresh_token: str
):
    response.set_cookie(key="access_token", value=access_token, httponly=True,
                        max_age=settings.access_token_expire_minutes * 60)
    response.set_cookie(key="refresh_token", value=refresh_token, httponly=True, path="/auth/refresh",
                        max_age=settings.refresh_token_expire_days * 86400)
