from datetime import timedelta, datetime, timezone
from uuid import uuid4

import pendulum
from jose import jwt
from fastapi import Response
from sqlmodel.ext.asyncio.session import AsyncSession

from core.config import get_settings
from services.auth_services import is_jti_revoked, revoke_jti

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

def get_payload(token: str) -> dict | None:
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        return payload
    except Exception:
        return None

async def verify_token(token: str, session: AsyncSession) -> dict | None:
    payload = get_payload(token)
    if not payload:
        return None

    current_time = pendulum.now().int_timestamp
    exp_timestamp = payload.get('exp')

    if exp_timestamp is None or current_time >= exp_timestamp:
        return None

    jti = payload.get('jti')
    if not jti:
        return None

    revoked = await is_jti_revoked(jti, session)
    if revoked:
        return None

    return payload


async def revoke_token(token: str, session: AsyncSession) -> None:
    payload = get_payload(token)
    jti = payload.get("jti")
    if not jti:
        return

    expires_at = datetime.fromtimestamp(payload.get('exp'), tz=timezone.utc)
    await revoke_jti(jti=jti, expires_at=expires_at, session=session)


def set_auth_cookies(
        response: Response,
        access_token: str,
        refresh_token: str
):
    response.set_cookie(key="access_token", value=access_token, httponly=True,
                        max_age=settings.access_token_expire_minutes * 60)
    response.set_cookie(key="refresh_token", value=refresh_token, httponly=True, path="/auth/refresh",
                        max_age=settings.refresh_token_expire_days * 86400)
