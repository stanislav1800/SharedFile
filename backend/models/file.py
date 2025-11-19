from datetime import datetime
import os
from enum import Enum
from zoneinfo import ZoneInfo

from sqlmodel import SQLModel, Field, Relationship, Column, TIMESTAMP
from pydantic import ConfigDict, field_serializer

from .user import User
from ..config import settings

class StorageEnum(str, Enum):
    yandex = "yandex"
    google = "google"
    s3 = "s3"

class FileBase(SQLModel):
    name: str
    size: float = Field(ge=0)
    expires_at: datetime | None = Field(
        sa_column=Column(TIMESTAMP(timezone=True), nullable=True)
    )
    link: str | None = None
    storage: StorageEnum

class File(FileBase, table=True):
    id: int = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key='user.id')
    created_at: datetime = Field(default_factory=lambda: datetime.now(settings.utc), sa_column=Column(TIMESTAMP(timezone=True), nullable=False))
    is_delete: bool = Field(default=False)

    user: User = Relationship(back_populates='files')
    
    @property
    def path(self) -> str:
        return os.path.join(settings.storage_base_path, str(self.user_id), self.name)

class FilePublic(FileBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    path: str
    user_id: int
    created_at: datetime

    @field_serializer("created_at", "expires_at")
    def serialize_datetime(self, v: datetime | None, _info):
        if v is None:
            return None
        
        v_in_tz = v.astimezone(settings.astimezone)
        return v_in_tz.strftime("%d.%m.%Y %H:%M")
    
    @field_serializer("size")
    def serialize_size(self, v: float, _info):
        """Превращает размер файла в удобные единицы"""
        if v < 1024:
            return f"{v:.0f} Б"
        elif v < 1024 ** 2:
            return f"{v / 1024:.2f} КБ"
        elif v < 1024 ** 3:
            return f"{v / 1024 ** 2:.2f} МБ"
        else:
            return f"{v / 1024 ** 3:.2f} ГБ"

class FileCreate(FileBase):
    pass
