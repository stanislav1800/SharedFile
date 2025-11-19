from aiogram.fsm.state import StatesGroup, State

class FileMain(StatesGroup):
    main = State()

class UploadFile(StatesGroup):
    storage_type = State()
    hours = State()
    document = State()

class ViewFile(StatesGroup):
    files = State()
    file_details = State()
