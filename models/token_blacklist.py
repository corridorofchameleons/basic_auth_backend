from datetime import datetime

from sqlmodel import SQLModel, Field


class TokenBlackList(SQLModel, table=True):
    """
    Таблица "черного списка" для отзыва JWT по их JTI.
    Хранит ID отозванных токенов до момента их естественного истечения.
    """
    jti: str = Field(primary_key=True, nullable=False)
    expires_at: datetime = Field(index=True, nullable=False)
