from datetime import datetime

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from models.token_blacklist import TokenBlackList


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
