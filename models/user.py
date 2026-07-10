from pydantic import ConfigDict
from sqlmodel import SQLModel, Field


class User(SQLModel, table=True):
    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
        extra='forbid'
    )

    id: int | None = Field(default=None, primary_key=True)
    email: str = Field(index=True, unique=True)
    hashed_password: str
    role: str = Field(default='user')


class UserBase(SQLModel):
    email: str


class UserCreate(UserBase):
    password: str


class UserRead(UserBase):
    id: int
    role: str
