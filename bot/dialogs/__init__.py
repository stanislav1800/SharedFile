from aiogram import Router, F

from . import file

def setup() -> Router:
    router = Router()
    
    router.include_router(file.setup())

    return router