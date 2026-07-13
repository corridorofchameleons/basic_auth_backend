from sqlalchemy.exc import IntegrityError
from sqlmodel import select, delete
from sqlmodel.ext.asyncio.session import AsyncSession

from services.security import hash_password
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


async def get_users_db(session: AsyncSession):
    result = await session.exec(
        select(User)
    )
    return result.all()


async def delete_user_by_id(user_id: int, session: AsyncSession) -> None:
    statement = delete(User).where(User.id == user_id)
    await session.exec(statement)
    await session.commit()
