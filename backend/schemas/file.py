
from pydantic import BaseModel

from backend.models.file import StorageEnum


class CompleteUploadRequest(BaseModel):
    user_id: int
    filename: str
    storage_type: StorageEnum
    ttl_hours: int | None = None