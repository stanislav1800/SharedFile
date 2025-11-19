import io
from aiogram import Router
from aiogram.filters import Command, CommandStart, CommandObject
from aiogram.types import Message
from aiogram.types.input_file import FSInputFile, BufferedInputFile, URLInputFile
from aiogram_dialog import DialogManager, StartMode

from bot.configs.logging_config import setup_logger
from bot.states import FileMain
from bot.services.api_client import api_client

logger = setup_logger(__name__)

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message, dialog_manager: DialogManager, command: CommandObject):
    user = await api_client.get_user(message.from_user.id)
    if not user:
        user = await api_client.create_user(
            id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            last_name=message.from_user.last_name,
        )

    await dialog_manager.start(FileMain.main, mode=StartMode.RESET_STACK, data={'user': user})
