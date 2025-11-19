import io
from aiohttp.client_exceptions import ClientResponseError

from aiogram.types import Message, CallbackQuery, BufferedInputFile, InputFile, FSInputFile
from aiogram_dialog.widgets.input import MessageInput, TextInput
from aiogram_dialog import DialogManager, ShowMode, StartMode, BaseDialogManager
from aiogram_dialog.widgets.kbd import Select, Button, Multiselect
from aiogram.exceptions import TelegramBadRequest

from bot.services.api_client import api_client
from bot import states
from bot.configs.logging_config import setup_logger
from bot.services.utils import StorageEnum, download_file, upload_file_to_storage

logger = setup_logger(__name__)

async def handler_text_input(message: Message, widget: TextInput, manager: DialogManager, data: str):
    logger.info(f'Запоминаем данные ввода "{data}" для "{widget.widget_id}"')
    manager.dialog_data.update(**{widget.widget_id: data})
    
    switch_to = manager.dialog_data.get('switch_to')
    if switch_to:
        await manager.switch_to(switch_to)
    else:
        await manager.next()

async def handler_select(callback: CallbackQuery, select: Select, manager: DialogManager, data: str):
    field = select.widget_id.replace('select_', '') + '_id'

    if data.isdigit():
        data = int(data)

    manager.dialog_data.update(**{field: data})

    switch_to = manager.dialog_data.get('switch_to')
    if switch_to:
        await manager.switch_to(switch_to)
    else:
        await manager.next()

async def handler_documents(message: Message, message_input: MessageInput, manager: DialogManager):
    documents = manager.dialog_data.get('documents', [])
    file_size = message.document.file_size
    documents.append((message.document.file_id, message.document.file_name, message.message_id))
    manager.dialog_data.update(documents=documents)
    manager.show_mode = ShowMode.DELETE_AND_SEND

async def upload_files(callback: CallbackQuery, widget: Button, manager: DialogManager):
    dialog_data = manager.dialog_data
    documents = dialog_data.get('documents', [])
    files_to_upload = []

    for file_id, file_name, message_id in documents:
        file = await callback.bot.get_file(file_id)
        logger.info(file)
        buf = io.BytesIO()
        await callback.bot.download_file(file.file_path, buf)
        buf.seek(0)
        files_to_upload.append((file_name, buf.read()))

    if files_to_upload:
        result = await api_client.upload_files(
            user_id=manager.start_data['user']['id'],
            files=files_to_upload, 
            storage=dialog_data['storage_type_id'],
            ttl_hours=dialog_data['hours_id'],
        )

    await callback.message.answer("Файлы успешно загружены!")
    await manager.done(show_mode=ShowMode.DELETE_AND_SEND)

async def upload_files_now(callback: CallbackQuery, widget: Button, manager: DialogManager):
    await callback.message.edit_text('Загружаем файлы')
    dialog_data = manager.dialog_data
    documents = dialog_data.get('documents', [])
    documents_upload = []
    for file_id, file_name, message_id in documents:
        logger.info(f'Обрабатываем файл "{file_name}"')
        try:
            logger.info('Получаем ссылку для загрузке файла')
            link_to_upload_file = await api_client.get_link_to_upload_file(manager.start_data['user']['id'], dialog_data['storage_type_id'], file_name)
        except ClientResponseError as exc:
            logger.error(f'Ошибка при получении ссылки для загрузки "{exc}"')
            await callback.bot.send_message(
                chat_id=callback.from_user.id,
                text=exc.message,
                reply_to_message_id=message_id,
            )
            documents_upload.append(False)
            continue

        try:
            logger.info('Скачиваем файл из телеги')
            buf = io.BytesIO()
            file = await callback.bot.get_file(file_id)
            logger.info(file)
            await callback.bot.download_file(file.file_path, buf)

            # buf = await download_file(file_id)
        except Exception as exc:
            logger.exception(f'Ошибка при скачивании файлы из телеги "{exc}"')
            await callback.bot.send_message(
                chat_id=callback.from_user.id,
                text=str(exc),
                reply_to_message_id=message_id,
            )
            documents_upload.append(False)
            continue

        try:
            logger.info('Загружаем в storage')
            await upload_file_to_storage(link_to_upload_file, buf)
            logger.info('Отправляем данные на сервер')
            file_db = await api_client.complete_upload(
                manager.start_data['user']['id'],
                file_name,
                dialog_data['storage_type_id'],
                dialog_data['hours_id'],
            )
        except Exception as exc:
            logger.exception(f"Ошибка загрузки в storage '{file_name}': {exc}")
            documents_upload.append(False)
            await callback.message.answer(f"❌ Ошибка загрузки '{file_name}': {exc}")
            continue

        documents_upload.append(file_db)
    
    if not any(documents_upload):
        await callback.message.answer("❌ Все файлы не загружены")
    elif not all(documents_upload):
        await callback.message.answer('Не все файлы загрузились успешно')
    else:
        await callback.message.answer("Файлы успешно загружены!")

    await manager.done(show_mode=ShowMode.DELETE_AND_SEND)



async def pass_data(callback: CallbackQuery, button: Button, manager: DialogManager):
    button_id = button.widget_id

    states_dict = {
        'start_upload_file': states.UploadFile.storage_type,
        'start_view_files': states.ViewFile.files,
    }
    data = manager.start_data

    await manager.start(states_dict[button_id], data, show_mode=ShowMode.EDIT)

async def delete_file(callback: CallbackQuery, button: Button, manager: DialogManager):
    file = manager.dialog_data['file']
    await api_client.delete_file(file['id'], file['storage'])
    await manager.back()
