from abc import ABC, abstractmethod

class BaseStorage(ABC):

    @abstractmethod
    async def upload(self, user_id: int, filename: str, file_bytes: bytes) -> str:
        """Возвращает публичную ссылку"""

    @abstractmethod
    async def find_download_link(self, user_id: int, filename: str) -> str:
        """Возвращает публичной ссылки для скачивания"""
    
    @abstractmethod
    async def find_upload_link(self, user_id: int, filename: str) -> str:
        """Возвращаем ссылку для загрузки файлов"""

    @abstractmethod
    async def find_size(self, user_id: int, filename: str) -> str:
        """Получение размера файла"""

    @abstractmethod
    async def delete(self, file_path: str):
        """Удаляем файл"""
