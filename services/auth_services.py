from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from models.user import User


async def get_user_by_email(email: str, session: AsyncSession) -> User:
    result = await session.exec(
        select(User).where(User.email == email)
    )
    return result.first()
