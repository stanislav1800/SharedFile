from aiogram.types import ContentType
from aiogram_dialog import Dialog, Window
from aiogram_dialog.widgets.text import Const, Format, Jinja
from aiogram_dialog.widgets.kbd import (
    Button,
    Next,
    Back,
    Cancel,
    SwitchTo,
    Select,
    Column,
    ScrollingGroup,
    Row,
    Multiselect,
    PrevPage,
    NextPage,
    Start,
    SwitchInlineQuery, 
)
from aiogram_dialog.widgets.input import TextInput, MessageInput
from aiogram import F

from .handlers import (
    handler_select,
    handler_text_input,
    handler_documents,
    upload_files,
    upload_files_now,
    pass_data,
    delete_file,
)
from .getters import (
    get_storage_type,
    get_files,
    get_file_detail,
)
from bot import states
from bot.configs.config import settings

menu = Dialog(
    Window(
        Const('Выберите действие'),
        Button(Const('Загрузить файл'), 'start_upload_file', pass_data),
        Button(Const('Просмотреть загруженные файлы'), 'start_view_files', pass_data),
        state=states.FileMain.main
    )
)

upload_file = Dialog(
    Window(
        Const('Выберите сервис куда загрузить файл:'),
        Column(
            Select(
                Format('{item[1]}'),
                id='select_storage_type',
                item_id_getter=lambda x: x[0],
                items='storage_types',
                on_click=handler_select,
            ),
        ),
        state=states.UploadFile.storage_type,
        getter=get_storage_type,
    ),
    Window(
        Const('Выберите время жизни ссылки или укажите свое в часах'),
        Column(
            Select(
                Format('{item[1]}'),
                id='select_hours',
                item_id_getter=lambda x: x[0],
                items='hours',
                on_click=handler_select,
            ),
        ),
        TextInput(
            id="hours_id",
            type_factory=str,
            on_success=handler_text_input,
        ),
        state=states.UploadFile.hours,
        getter={'hours': ((1,1), (5,5), (12,12), (24,24), (None, 'Всегда'))},
    ),
    Window(
        Const('Загрузите документы:'),
        Jinja(
            "Количество документов: {{ dialog_data.documents | length }}", 
            when=F['dialog_data']['documents']
        ),
        MessageInput(handler_documents, ContentType.DOCUMENT),
        # Button(Const('Подтвердить'), id='upload_files', on_click=upload_files, when=F['dialog_data']['documents']),
        Button(Const('Подтвердить'), id='upload_files_now', on_click=upload_files_now, when=F['dialog_data']['documents']),
        state=states.UploadFile.document,
    )
)

view_files = Dialog(
    Window(
        Const('Выберите интересующий вас файл:'),
        ScrollingGroup(
            Select(
                Format('{item[name]}'),
                id='select_file',
                item_id_getter=lambda x: x['id'],
                items='files',
                on_click=handler_select,
            ),
            id="scrolling_files",
            width=1,
            height=5,
            hide_pager=True,
        ),
        Row(
            PrevPage(
                scroll='scrolling_files',
                text=Const('<<'),
                when=lambda data, widget, manager: data["current_page"] > 0,
            ),
            Cancel(Const('Отмена')),
            NextPage(
                scroll='scrolling_files',
                text=Const('>>'),
                when=lambda data, widget, manager: data["current_page"] < data["pages"] - 1,
            ),
        ),
        state=states.ViewFile.files,   
        getter=get_files
    ),
    Window(
        Jinja(
            """
Файл: {{ file.name }}
Хранилище: {{ file.storage if file.storage else "-" }}
Размер: {{ file.size }}
Дата загрузки: {{ file.created_at }}
Доступен до   : {{ file.expires_at if file.expires_at else "∞" }}
Скачать по <a href="{{ file.link }}">ссылке</a>
            """
        ),
        Back(Const('Назад')),
        Button(Const('Удалить'), 'file_delete', delete_file),
        SwitchInlineQuery(Const('Поделиться'), Format('{file[name]}')),
        state=states.ViewFile.file_details,   
        getter=get_file_detail,
        parse_mode='HTML',
        disable_web_page_preview=False
    )
)
