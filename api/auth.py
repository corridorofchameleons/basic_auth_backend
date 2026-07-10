from fastapi import APIRouter, Response, Request, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from services.cookies import set_auth_cookies
from services.jwt import create_access_token, create_refresh_token, verify_token, \
    revoke_token
from services.security import verify_password
from database.database import get_session
from models.user import UserCreate
from orm.users import get_user_by_id, get_user_by_email, create_user

router = APIRouter(
    prefix='/auth',
    tags=['Auth']
)

@router.post('/register', status_code=status.HTTP_201_CREATED)
async def register(
        form_data: UserCreate,
        session: AsyncSession = Depends(get_session)
):
    try:
        await create_user(form_data, session)
    except:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Email already exists'
        )

    return {
        'status': 'ok',
    }


@router.post('/login', status_code=status.HTTP_200_OK)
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

@router.post('/refresh', status_code=status.HTTP_200_OK)
async def refresh(
        response: Response,
        request: Request,
        session: AsyncSession = Depends(get_session)
):
    refresh_token = request.cookies.get('refresh_token')

    if not refresh_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Refresh token missing')

    payload = await verify_token(refresh_token, session)
    if not payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid or expired token')

    user_id = payload.get('sub')

    user = await get_user_by_id(user_id, session)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='No such user'
        )

    token_data = {
        "sub": str(user.id),
        "role": user.role,
        "email": user.email
    }

    access_token = create_access_token(data=token_data)

    set_auth_cookies(response, access_token, refresh_token)

    return {
        'status': 'ok',
        'access_token': access_token,
        'refresh_token': refresh_token
    }

@router.post('/logout', status_code=status.HTTP_200_OK)
async def logout(
    response: Response,
    request: Request,
    session: AsyncSession = Depends(get_session)
):
    access_token = request.cookies.get("access_token")
    if access_token:
        await revoke_token(access_token, session)

    refresh_token = request.cookies.get("refresh_token")
    if refresh_token:
        await revoke_token(refresh_token, session)

    set_auth_cookies(response, "", "")

    return {"status": "ok"}
