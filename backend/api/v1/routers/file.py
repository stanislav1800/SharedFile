from datetime import datetime, timedelta, timezone
from io import BytesIO
from typing import Annotated

from fastapi import APIRouter, Depends, UploadFile, Form, File, Query
from sqlmodel import select

from backend.database import SessionDep
from backend.models.file import FileCreate, FilePublic, File as File_model, StorageEnum
from backend.schemas.file import CompleteUploadRequest
from backend.services import StorageDep, get_storage_by_type
from backend.exceptions import FileNotFoundException
from backend.tasks.file_tasks import delete_file_task
from backend.models.file import StorageEnum
from backend.config import settings

router = APIRouter()

@router.post('/upload', response_model=list[FilePublic])
async def upload_files(
    session: SessionDep,
    storage: StorageDep,
    user_id: int,
    ttl_hours: int | None = Form(None),
    storage_type: StorageEnum = Form(...),
    files: list[UploadFile] = File(...)
):
    expires_at = (
        datetime.now(settings.utc) + timedelta(hours=ttl_hours)
        if ttl_hours is not None else None
    )
    uploaded_files = []
    for file in files:
            
        file_bytes = await file.read()
        size = len(file_bytes)
        file_like = BytesIO(file_bytes)
        link = await storage.upload(str(user_id), file.filename, file_like)
        file_db = File_model(
            name=file.filename,
            size=size,
            user_id=user_id,
            expires_at=expires_at,
            link=link,
            storage=storage_type
        )
        session.add(file_db)
        uploaded_files.append(file_db)

        if file_db.expires_at:
            delete_file_task.apply_async(args=[file_db.id], eta=file_db.expires_at)

    await session.commit()

    for f in uploaded_files:
        await session.refresh(f)
        
    return uploaded_files

@router.get('/link_to_upload_file')
async def get_link_to_upload_file(
    user_id: int,
    filename: str,
    storage_type: StorageEnum,
    storage: StorageDep,
):
    upload_link = await storage.find_upload_link(user_id, filename)
    return {"upload_link": upload_link}

@router.post("/complete-upload", response_model=FilePublic)
async def complete_upload(
    data: CompleteUploadRequest,
    session: SessionDep,
    storage: StorageDep,
):
    expires_at = (
        datetime.now(settings.utc) + timedelta(hours=data.ttl_hours)
        if data.ttl_hours else None
    )

    file_db = File_model(
        name=data.filename,
        size=await storage.find_size(data.user_id, data.filename),
        user_id=data.user_id,
        expires_at=expires_at,
        link=await storage.find_download_link(data.user_id, data.filename),
        storage=data.storage_type
    )

    session.add(file_db)
    await session.commit()
    await session.refresh(file_db)

    # if file_db.expires_at:
    #     delete_file_task.apply_async(args=[file_db.id], eta=file_db.expires_at)

    return file_db


@router.get('/{file_id}', response_model=FilePublic)
async def get_file(file_id: int, session: SessionDep):
    file = await session.get(File_model, file_id)
    if not file:
        raise FileNotFoundException
    return file

@router.get("/user/{user_id}", response_model=list[FilePublic])
async def get_user_files(user_id: int, session: SessionDep):
    files = await session.exec(select(File_model)
        .where(File_model.user_id==user_id, File_model.is_delete == False)
        .order_by(File_model.created_at)
    )
    return files

@router.get('/search/{user_id}', response_model=list[FilePublic])
async def search_files(user_id: int, session: SessionDep, name_part: str | None = Query(default=None)):
    query = select(File_model).where(
        File_model.user_id == user_id,
        File_model.is_delete == False
    )

    if name_part:
        query = query.where(File_model.name.ilike(f"%{name_part}%"))

    query = query.order_by(File_model.created_at)

    files = await session.exec(query)
    return files

@router.delete('/{file_id}')
async def delete_file(file_id: int, session: SessionDep):
    file = await session.get(File_model, file_id)
    if not file:
        raise FileNotFoundException
    storage = get_storage_by_type(file.storage)
    await storage.delete(file.path)
    file.is_delete = True
    await session.commit()
    return {"ok": True}
