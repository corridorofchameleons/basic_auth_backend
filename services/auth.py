from fastapi import Depends, Request, Cookie, HTTPException, status
from sqlmodel.ext.asyncio.session import AsyncSession

from database.database import get_session
from models.user import User
from orm.users import get_user_by_id
from services.jwt import verify_token


def can_delete_user(
        user_to_delete_id: int,
        current_user: User
) -> bool:
    if current_user.role == 'admin' and current_user.id != user_to_delete_id:
        return True
    if current_user.id != 'admin' and current_user.id == user_to_delete_id:
        return True
    return False


async def get_current_user(
        request: Request,
        access_token: str = Cookie(default=None),  # Берем напрямую из заголовка "Cookie"
        session: AsyncSession = Depends(get_session)
):

    if not access_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

    try:
        payload = await verify_token(access_token, session)
        if not payload:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token is invalid")

        user_id = int(payload.get("sub"))

        user = await get_user_by_id(user_id, session)

        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        return user

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")
