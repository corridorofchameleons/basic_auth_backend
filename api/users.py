from fastapi import APIRouter, Response, Request, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from models.user import User
from database.database import get_session
from orm.users import delete_user_by_id
from services.auth import can_delete_user, get_current_user

router = APIRouter(
    prefix='/users',
    tags=['Users']
)

@router.delete('/{user_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    if not can_delete_user(user_id, current_user):
        raise HTTPException(status_code=403, detail="Forbidden")

    await delete_user_by_id(user_id, session)
