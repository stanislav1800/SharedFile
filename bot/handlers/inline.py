from aiogram import types, Router
from aiogram.types import InlineQueryResultArticle, InputTextMessageContent, InlineQueryResultDocument

from bot.configs.logging_config import setup_logger
from bot.services.api_client import api_client

logger = setup_logger(__name__)

router = Router()

@router.inline_query()
async def inline_file_search(query: types.InlineQuery):
    user = await api_client.get_user(query.from_user.id)
    files = await api_client.search_files(user['id'], query.query)

    results = []
    for i, file in enumerate(files):
        results.append(
            InlineQueryResultArticle(
                id=str(i),
                title=file["name"],
                input_message_content=InputTextMessageContent(
                    message_text=f"Скачать файл по <a href='{file['link']}'>ссылке</a>",
                    parse_mode="HTML"
                ),
                url=file['link'],
                description=file['size'],
            )
        )

    await query.answer(
        results, 
        cache_time=1,
        is_personal=True
    )

