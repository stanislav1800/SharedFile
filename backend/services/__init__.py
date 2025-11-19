from typing import Annotated

from fastapi import Form, Depends, HTTPException, Request

from backend.models.file import StorageEnum
from backend.schemas.file import CompleteUploadRequest

from .yandex_disk import YandexDiskStorage
from .base_storage import BaseStorage
from ..config import settings

async def get_storage(request: Request, data: CompleteUploadRequest | None = None) -> BaseStorage:
    if data is not None:
        storage_type = data.storage_type
    else:
        storage_type = request.query_params.get("storage_type")

    if not storage_type:
        raise HTTPException(status_code=400, detail="storage_type is required")
    
    return get_storage_by_type(storage_type)

def get_storage_by_type(storage_type: str) -> BaseStorage:
    storage_type = StorageEnum(storage_type)

    if storage_type == StorageEnum.yandex:
        return YandexDiskStorage(token=settings.yandex_token, base_path=settings.storage_base_path)
    # elif storage_type == StorageEnum.google:
    #     return GoogleDriveStorage(credentials=settings.gdrive_creds)
    # elif storage_type == StorageEnum.s3:
    #     return S3Storage(access_key=settings.s3_key, secret=settings.s3_secret)

StorageDep = Annotated[BaseStorage, Depends(get_storage)]