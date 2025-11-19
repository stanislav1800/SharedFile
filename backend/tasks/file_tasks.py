import asyncio
from datetime import datetime, timezone
import logging

from sqlmodel import select

from backend.celery_app import celery
from backend.database import async_session
from backend.models.file import File
from backend.services import get_storage_by_type
from backend.config import settings

logger = logging.getLogger(__name__)

@celery.task(name="delete_file")
def delete_file_task(file_id: int):
    """Синхронная обёртка — Celery всегда вызывает sync функцию."""
    loop = asyncio.get_event_loop()
    loop.run_until_complete(_delete_file(file_id))


async def _delete_file(file_id: int):
    async with async_session() as session:
        file = await session.get(File, file_id)
        if not file or file.is_delete:
            return

        storage = get_storage_by_type(file.storage)
        await storage.delete(file.path)
        file.is_delete = True
        await session.commit()


@celery.task(name="delete_expired_files")
def delete_expired_files():
    loop = asyncio.get_event_loop()
    loop.run_until_complete(_delete_expired_files())

async def _delete_expired_files():
    logger.info('Запуск _delete_expired_files')
    async with async_session() as session:
        files = await session.exec(select(File).where(File.expires_at <= datetime.now(settings.utc), File.is_delete == False))
        logger.info(files)

        for file in files:

            storage = get_storage_by_type(file.storage)
            await storage.delete(file.path)

            file.is_delete = True
            
        await session.commit()
