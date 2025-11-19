import logging

from aiogram import Dispatcher

from . import start, inline
from ..dialogs import setup

logger = logging.getLogger(__name__)

def setup_handlers(dp: Dispatcher):
    dp.include_routers(
        start.router,
        inline.router,
        setup()
    )
    logger.debug("handlers configured successfully")
    return dp
