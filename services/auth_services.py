from datetime import timezone, datetime

from sqlalchemy.exc import IntegrityError
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from core.security import hash_password
from models.token_blacklist import TokenBlackList
from models.user import User, UserCreate


async def create_user(user_data: UserCreate, session: AsyncSession) -> User:
    hashed_pw = hash_password(user_data.password)

    new_user = User(
        email=user_data.email,
        hashed_password=hashed_pw
    )

    try:
        session.add(new_user)
        await session.commit()
        await session.refresh(new_user)
    except IntegrityError:
        await session.rollback()
        raise

    return new_user


async def get_user_by_email(email: str, session: AsyncSession) -> User | None:
    result = await session.exec(
        select(User).where(User.email == email)
    )
    return result.first()


async def get_user_by_id(user_id: int, session: AsyncSession) -> User | None:
    result = await session.exec(
        select(User).where(User.id == user_id)
    )
    return result.first()


async def is_jti_revoked(jti: str, session: AsyncSession) -> bool:
    stmt = select(TokenBlackList).where(TokenBlackList.jti == jti)
    result = await session.exec(stmt)
    return result.first() is not None


async def revoke_jti(jti: str, expires_at: datetime, session: AsyncSession) -> None:
    blacklisted_entry = TokenBlackList(
        jti=jti,
        expires_at=expires_at
    )

    session.add(blacklisted_entry)
    await session.commit()
