import logging
from pathlib import Path

from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand, BotCommandScopeChat
from aiogram_dialog import setup_dialogs
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.telegram import TelegramAPIServer, SimpleFilesPathWrapper

from bot.configs.config import settings
from bot.handlers import setup_handlers

logger = logging.getLogger(__name__)

# Создаём кастомный сервер для локального Bot API
api_server = TelegramAPIServer.from_base(
    settings.api_telegram,
    # wrap_local_file=SimpleFilesPathWrapper(
    #     server_path=Path("/var/lib/telegram-bot-api"),
    #     local_path=Path("/home/admin-rkc/tg-data"),
    # ),
    is_local=True,
)

# Создаём сессию с этим сервером
session = AiohttpSession(api=api_server)

bot = Bot(
    token=settings.bot_token,
    session=session,
)

dp = Dispatcher()

async def start_bot():
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    setup_handlers(dp)
    setup_dialogs(dp)
    
    await dp.start_polling(bot)

async def set_chat_commands():
    user_commands = [
        BotCommand(command='/start', description='Старт'),
        BotCommand(command='/book', description='book'),
        BotCommand(command='/services', description='services'),
        BotCommand(command='/profile', description='profile'),
        BotCommand(command='/doctors', description='doctors'),
        BotCommand(command='/my_appointments', description='my_appointments'),
        BotCommand(command='/cancel', description='cancel'),
    ]
    admin_commands = [
        *user_commands,
        BotCommand(command='/book', description='Отправить свое сообщение'),
        BotCommand(command='/send_risk_message', description='Отправить сообщение о рисках'),
        BotCommand(command='/cancel_job', description='Отменить запланированные отправки'),
    ]

    # await bot.set_my_commands(user_commands, scope=BotCommandScopeDefault())
    await bot.set_my_commands(user_commands, scope=BotCommandScopeChat(chat_id=5430724288))

async def on_shutdown():
    pass

async def on_startup():
    pass
