from datetime import datetime

from sqlmodel import Column, SQLModel, Field, Relationship
from sqlalchemy import BigInteger

from backend.config import settings
# from .file import File

class UserBase(SQLModel):
    username: str | None = None
    first_name: str | None = None
    last_name: str | None = None

class User(UserBase, table=True):
    id: int = Field(default=None, primary_key=True)
    telegram_id: int = Field(default=None, sa_column=Column(BigInteger, unique=True))
    is_admin: bool = Field(default=False)
    created_at: datetime = Field(default_factory=lambda: datetime.now(settings.utc).replace(tzinfo=None))

    files: list["File"]  = Relationship(back_populates="user")

class UserPublic(UserBase):
    id: int
    is_admin: bool
    created_at: datetime

class UserCreate(UserBase):
    telegram_id: int | None = None

class UserUpdate(UserBase):
    username: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    is_admin: bool = False
