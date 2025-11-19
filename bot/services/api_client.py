import aiohttp
from aiohttp.client_exceptions import ClientResponseError
from io import BytesIO

from bot.configs.config import settings
from bot.configs.logging_config import setup_logger

logger = setup_logger(__name__)

class APIClient:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")

    # ---------------- Файлы ----------------
    async def complete_upload(
        self,
        user_id: int,
        filename: int,
        storage: str,
        ttl_hours: None | int = None,
    ) -> dict:
        """
        """
        data = {
            "user_id": user_id,
            "filename": filename,
            "storage_type": storage,
        }
        if ttl_hours is not None and ttl_hours != 'None':
            data['ttl_hours'] = ttl_hours
        logger.info(data)

        async with aiohttp.ClientSession() as session:
            async with session.post(f"{self.base_url}/file/complete-upload", json=data) as resp:
                resp.raise_for_status()
                return await resp.json()

    async def upload_files(
        self,
        user_id: int,
        files: list[tuple[str, bytes]],  # [(filename, file_bytes)]
        storage: str,
        ttl_hours: None | int = None,
    ) -> list[dict]:
        """Загрузить несколько файлов"""
        data = aiohttp.FormData(quote_fields=False)
        for filename, file_bytes in files:
            data.add_field("files", BytesIO(file_bytes), filename=filename, content_type="application/octet-stream")
        data.add_field("storage_type", storage)
        if ttl_hours:
            data.add_field("ttl_hours", str(ttl_hours))

        logger.info(data.__dict__)
        async with aiohttp.ClientSession() as session:
            async with session.post(f"{self.base_url}/file/upload?user_id={user_id}", data=data) as resp:
                resp.raise_for_status()
                return await resp.json()

    async def get_files(self, user_id: int) -> dict:
        """Получить файлы пользователя"""
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{self.base_url}/file/user/{user_id}") as resp:
                resp.raise_for_status()
                return await resp.json()

    async def get_link_to_upload_file(self, user_id: int, storage: str, filename: str) -> dict:
        """Получить файлы пользователя"""
        params = {
            "user_id": user_id,
            "filename": filename,
            "storage_type": storage,
        }
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{self.base_url}/file/link_to_upload_file", params=params) as resp:
                await self.raise_for_status(resp)
                data = await resp.json()
                return data['upload_link']
    
    async def search_files(self, user_id: int, name_part: str | None = None) -> dict:
        """Получить файлы пользователя"""
        params = {}
        if name_part:
            params["name_part"] = name_part

        async with aiohttp.ClientSession() as session:
            async with session.get(f"{self.base_url}/file/search/{user_id}", params=params) as resp:
                resp.raise_for_status()
                return await resp.json()

    async def get_file(self, file_id: int) -> dict:
        """Получить информацию о конкретном файле"""
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{self.base_url}/file/{file_id}") as resp:
                resp.raise_for_status()
                return await resp.json()

    async def delete_file(self, file_id: int, storage_type: str) -> dict:
        """Удалить файл"""
        async with aiohttp.ClientSession() as session:
            async with session.delete(f"{self.base_url}/file/{file_id}") as resp:
                resp.raise_for_status()
                return await resp.json()

    # ---------------- Пользователи ----------------
    async def create_user(
            self,
            id: int,
            username: str, 
            first_name: str, 
            last_name: str
        ) -> dict:
        """Создать пользователя"""
        payload = {
            "telegram_id": id,
            "username": username,
            "first_name": first_name,
            "last_name": last_name,
        }
        async with aiohttp.ClientSession() as session:
            async with session.post(f"{self.base_url}/user/create/", json=payload) as resp:
                resp.raise_for_status()
                return await resp.json()

    async def get_user(self, user_id: int) -> dict:
        """Получить информацию о пользователе"""
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{self.base_url}/user/telegram/{user_id}") as resp:
                if resp.status == 404:
                    return None
                resp.raise_for_status()
                return await resp.json()

    async def list_users(self, offset: int = 0, limit: int = 100) -> list[dict]:
        """Список пользователей"""
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{self.base_url}/user/all/?offset={offset}&limit={limit}") as resp:
                resp.raise_for_status()
                return await resp.json()

    async def update_user(
        self, 
        user_id: int, 
        username: None | str = None,
        first_name: None | str = None, 
        last_name: None | str = None,
        is_admin: None | bool = None
    ) -> dict:
        """Обновить пользователя"""
        payload = {k: v for k, v in {
            "username": username,
            "first_name": first_name,
            "last_name": last_name,
            "is_admin": is_admin,
        }.items() if v is not None}

        async with aiohttp.ClientSession() as session:
            async with session.patch(f"{self.base_url}/user/{user_id}", json=payload) as resp:
                resp.raise_for_status()
                return await resp.json()

    async def delete_user(self, user_id: int) -> dict:
        """Удалить пользователя"""
        async with aiohttp.ClientSession() as session:
            async with session.delete(f"{self.base_url}/user/{user_id}") as resp:
                resp.raise_for_status()
                return await resp.json()
    
    async def raise_for_status(self, resp):
        if not resp.ok:
            body = await resp.json()
            detail = body['detail']
            raise ClientResponseError(
                resp.request_info,
                resp.history,
                status=resp.status,
                message=detail,
                headers=resp.headers,
            )

            
api_client = APIClient(settings.api_backend)
