from fastapi import APIRouter, Response, Request, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from models.user import User, UserRead
from database.database import get_session
from orm.users import delete_user_by_id, get_users_db
from services.auth import can_delete_user, get_current_user

router = APIRouter(
    prefix='/users',
    tags=['Users']
)

@router.delete('/delete/{user_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    if not can_delete_user(user_id, current_user):
        raise HTTPException(status_code=403, detail="Forbidden")

    await delete_user_by_id(user_id, session)


@router.get('/me', status_code=status.HTTP_200_OK)
async def get_me(current_user = Depends(get_current_user)):
    profile_data = UserRead.model_validate(current_user)
    return profile_data


@router.get('/', status_code=status.HTTP_200_OK)
async def get_users(session: AsyncSession = Depends(get_session)):
    return await get_users_db(session)
