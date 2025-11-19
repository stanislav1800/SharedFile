
from aiohttp import BasicAuth
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.telegram import TelegramAPIServer
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    bot_token: str

    api_telegram: str | None = None
    api_backend: str = "http://127.0.0.1:8000"

    proxy_url: str | None = None
    proxy_user: str | None = None
    proxy_password: str | None = None


    model_config = SettingsConfigDict(
        env_file='.env', 
        env_file_encoding='utf-8', 
        extra='ignore'
    )

    @property
    def proxy(self):
        if self.proxy_url:
            proxy_auth = BasicAuth(settings.proxy_user, settings.proxy_password)
            return AiohttpSession(
                proxy=(settings.proxy_url, proxy_auth),
                api=TelegramAPIServer.from_base(self.api_telegram)
            )
        return AiohttpSession(api=TelegramAPIServer.from_base(self.api_telegram))

settings = Settings()
