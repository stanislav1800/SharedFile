from aiogram import Router

from .dialogs import menu, upload_file, view_files

def setup():
    router = Router()
    router.include_routers(
        menu,
        upload_file,
        view_files,
    )
    return router