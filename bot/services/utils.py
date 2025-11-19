from enum import Enum
import io
import aiohttp

from bot.configs.logging_config import setup_logger
from bot.configs.config import settings

logger = setup_logger(__name__)

class StorageEnum(str, Enum):
    yandex = "yandex"
    google = "google"
    s3 = "s3"

async def upload_file_to_storage(upload_url: str, buf: bytes):
    async with aiohttp.ClientSession() as session:
        async with session.put(upload_url, data=buf) as resp:
            resp.raise_for_status()
            return resp.status

async def download_file(file_id: str) -> bytes:
    # Получаем путь до файла
    async with aiohttp.ClientSession() as session:
        url = f'https://api.telegram.org/bot{settings.bot_token}/getFile?file_id={file_id}'
        async with session.get(url) as resp:
            resp.raise_for_status()
            data = await resp.json()
            file_path = data['result']['file_path']

        # Скачиваем сам файл
        file_url = f'https://api.telegram.org/file/bot{settings.bot_token}/{file_path}'
        async with session.get(file_url) as resp:
            resp.raise_for_status()
            file_bytes = await resp.read()

    return file_bytes
