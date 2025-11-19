from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import AnyUrl
from zoneinfo import ZoneInfo
from typing import ClassVar
import zoneinfo

class Settings(BaseSettings):
    database_url: str
    storage_base_path: str
    yandex_token: str
    
    celery_broker_url: str
    celery_result_backend: str

    timezone: str = 'Asia/Krasnoyarsk'
    utc: ClassVar[zoneinfo.ZoneInfo] = ZoneInfo("UTC")

    @property
    def astimezone(self) -> ZoneInfo:
        return ZoneInfo(self.timezone)

    model_config = SettingsConfigDict(
        env_file='.env', 
        env_file_encoding='utf-8', 
        extra='ignore'
    )

settings = Settings()
