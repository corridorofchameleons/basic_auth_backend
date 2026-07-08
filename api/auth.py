from datetime import timedelta

from fastapi import APIRouter, Response, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.jwt_handler import settings, create_access_token, create_refresh_token, set_auth_cookies
from core.security import verify_password, hash_password
from database.database import get_session
from models.user import UserCreate, User
from services.auth_services import get_user_by_email

router = APIRouter(
    prefix='/auth',
    tags=['Auth']
)

@router.post('/register')
async def register(
        form_data: UserCreate,
        response: Response,
        session: AsyncSession = Depends(get_session)
):
    hashed_pw = hash_password(form_data.password)

    new_user = User(
        email=form_data.email,
        hashed_password=hashed_pw
    )

    try:
        session.add(new_user)
        await session.commit()
        await session.refresh(new_user)
    except Exception as e:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Email already exists'
        )

    return {
        'status': 'ok',
    }


@router.post('/login')
async def login(
        form_data: UserCreate,
        response: Response,
        session: AsyncSession = Depends(get_session)
):
    user = await get_user_by_email(email=form_data.email, session=session)

    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Wrong email or password'
        )

    token_data = {
        "sub": str(user.id),
        "role": user.role,
        "email": user.email
    }

    access_token = create_access_token(data=token_data)
    refresh_token, _ = create_refresh_token(subject=str(user.id))

    set_auth_cookies(response, access_token, refresh_token)

    return {
        'status': 'ok',
        'access_token': access_token,
        'refresh_token': refresh_token
    }