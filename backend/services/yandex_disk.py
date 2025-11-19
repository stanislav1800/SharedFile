import os
import yadisk

from .base_storage import BaseStorage
from backend.exceptions import FileNotFoundException, DiskResourceAlreadyExistsException

class YandexDiskStorage(BaseStorage):
    def __init__(self, token: str, base_path: str = "/telegram_uploads"):
        """
        token — OAuth токен Яндекс.Диска
        base_path — папка, куда будут складываться файлы
        """
        self.client = yadisk.AsyncClient(token=token)
        self.base_path = base_path

    async def find_download_link(self, user_id: int, filename: str) -> str:
        """
        Возвращает публичную ссылку, если файл существует.
        file_id — путь вида /telegram_uploads/filename.ext
        """
        file_path = os.path.join(self.base_path, str(user_id), filename)
        await self._exists(file_path)
        return await self._get_download_link(file_path)
    
    async def find_upload_link(self, user_id: int, filename: str) -> str:
        """
        Возвращаем ссылку для загрузки файлов
        """
        dir_path = os.path.join(self.base_path, str(user_id))
        file_path = os.path.join(dir_path, filename)

        if await self.client.exists(file_path):
            raise DiskResourceAlreadyExistsException
        
        await self._ensure_folder(dir_path)
        return await self.client.get_upload_link(file_path)

    async def find_size(self, user_id: int, filename: str) -> str:
        """
        Возвращает публичную ссылку, если файл существует.
        file_id — путь вида /telegram_uploads/filename.ext
        """
        file_path = os.path.join(self.base_path, str(user_id), filename)
        await self._exists(file_path)
        meta = await self.client.get_meta(file_path)
        return meta.size

    async def upload(self, user_id: str, filename: str, file_bytes: bytes) -> str:
        """
        Загружает файл и возвращает публичную ссылку.
        file_id в данной реализации = путь на Я.Диске
        """
        file_path = os.path.join(self.base_path, user_id, filename)

        await self._ensure_folder(os.path.join(self.base_path, user_id))
        await self.client.upload(file_bytes, file_path, overwrite=True)

        return await self._get_download_link(file_path)

    async def delete(self, file_path: str):
        """
        Удаляет файл с Яндекс.Диска
        """
        await self._exists(file_path)
        await self.client.remove(file_path, permanently=True)

    async def _get_download_link(self, file_path: str):
        """
        Получаем публичную ссылку (если файл не опубликован — публикуем)
        """
        await self.client.publish(file_path)
        meta = await self.client.get_meta(file_path)
        public_meta = await self.client.get_public_meta(meta.public_key)
        return public_meta.public_url

    async def _ensure_folder(self, folder_path: str):
        """
        Создаёт папку, если её ещё нет.
        """
        if not await self.client.exists(folder_path):
            await self.client.mkdir(folder_path)
    
    async def _exists(self, file_path: str):
        """
        Проверяем существует ли файл
        """
        if not await self.client.exists(file_path):
            raise FileNotFoundException

