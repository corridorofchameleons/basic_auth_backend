from fastapi import Response

from core.config import get_settings

settings = get_settings()

def set_auth_cookies(
        response: Response,
        access_token: str,
        refresh_token: str
):
    response.set_cookie(key="access_token", value=access_token, httponly=True,
                        max_age=settings.access_token_expire_minutes * 60,
                        secure=False, domain='localhost', samesite='lax')
    response.set_cookie(key="refresh_token", value=refresh_token, httponly=True,
                        max_age=settings.refresh_token_expire_days * 86400,
                        secure=False, domain='localhost', samesite='lax')
