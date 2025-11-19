
from aiogram_dialog import DialogManager

from bot.configs.logging_config import setup_logger
from bot.services.api_client import api_client
from bot.services.utils import StorageEnum

logger = setup_logger(__name__)

async def get_storage_type(dialog_manager: DialogManager, **kwargs):
    return {'storage_types': ((e.name, e.value) for e in StorageEnum)}

async def get_files(dialog_manager: DialogManager, **kwargs):
    files = await api_client.get_files(int(dialog_manager.start_data['user']['id']))
    return {'files': files}

async def get_file_detail(dialog_manager: DialogManager, **kwargs):
    file = await api_client.get_file(int(dialog_manager.dialog_data['file_id']))
    dialog_manager.dialog_data.update(file=file)
    return {'file': file}
