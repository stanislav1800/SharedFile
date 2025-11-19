import json
import os
import logging
from logging.handlers import RotatingFileHandler
import requests

from bot.configs.config import settings

class TelegramHandler(logging.Handler):
    def __init__(self, bot_token: int, chat_id: int, message_thread_id: int | None = None):
        super().__init__()
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.message_thread_id = message_thread_id
        self.proxies = settings.proxies

    def emit(self, record):
        self.send_message(record)

    def send_message(self, record):
        logging.info('Отправка сообщения об ошибке')
        try:
            text = '❗ Ошибка в боте по мониторингу каналов:\n'
            if record.exc_info:
                exc_type, exc_value, _ = record.exc_info
                error_name = exc_type.__name__
                error_message = str(exc_value)
                text += f"{error_name}: {error_message}"
            else:
                text += f"{record.getMessage()}"

            url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
            requests.post(
                url, 
                data={"chat_id": self.chat_id, "message_thread_id": self.message_thread_id, "text": text}, 
                proxies=self.proxies
            )
            logging.info('Сообщение отправлено')
        except Exception as exc:
            logging.error(f"Ошибка при отправке сообщения в Telegram: {exc}")

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_data = {
            'timestamp': self.formatTime(record, "%d.%m.%Y %H:%M:%S"),
            'level': record.levelname,
            # 'name': record.name,
            'function': record.funcName,
            'line': record.lineno,
            'message': record.getMessage()
        }
        if record.exc_info:
            log_data['exception'] = self.formatException(record.exc_info)
        return json.dumps(log_data, indent=2, ensure_ascii=False)

def setup_logger(name: str, log_file: str | None = None, level: int | None = None, use_telegram: bool = False):
    if level is None:
        level = logger_level

    logger = logging.getLogger(name)
    if logger.handlers:  # Проверяем, не настроен ли логгер ранее
        return logger

    logger.setLevel(level)
    logger.handlers.clear()  # Очищаем handlers, чтобы избежать дублирования

    # FileHandler с ротацией
    if log_file:
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=20 * 1024 * 1024,  # 20 MB
            backupCount=3,
            encoding="utf-8"
        )
        file_handler.setFormatter(JSONFormatter())
        file_handler.setLevel(logging.INFO)
        logger.addHandler(file_handler)

    # ConsoleHandler
    # console_handler = logging.StreamHandler()
    # console_handler.setFormatter(formatter)
    # console_handler.setLevel(logging.INFO)
    # logger.addHandler(console_handler)

    # TelegramHandler для ошибок
    # if use_telegram:
    #     telegram_handler = TelegramHandler(settings.TELEGRAM_TOKEN_LOGS_BOT, settings.CHAT_ID, settings.TOPIC_ID)
    #     telegram_handler.setFormatter(formatter)
    #     telegram_handler.setLevel(logging.ERROR)
    #     logger.addHandler(telegram_handler)

    # logger.propagate = False  # Отключаем передачу логов корневому логгеру
    return logger

# logger_level = logging.INFO if settings.ENV == "production" else logging.DEBUG
logger_level = logging.INFO
# Создаём папку для логов, если её нет
os.makedirs("logs", exist_ok=True)

# Формат логов
formatter = logging.Formatter(
    '%(asctime)s | %(levelname)-8s | %(name)s:%(funcName)s - %(message)s',
    datefmt="%d.%m.%Y %H:%M:%S"
)

# FileHandler с ротацией
os.makedirs(os.path.dirname('logs/logs.log'), exist_ok=True)
file_handler = RotatingFileHandler(
    "logs/logs.log",                # путь к файлу
    maxBytes=20 * 1024 * 1024,      # макс размер файла 20 МБ
    backupCount=3,                  # сохраняем 3 старых файла
    encoding="utf-8"
)
file_handler.setFormatter(formatter)
file_handler.setLevel(logger_level)

# ConsoleHandler (вывод в консоль)
console_handler = logging.StreamHandler()
console_handler.setFormatter(formatter)
console_handler.setLevel(logging.INFO)

# Handler доля телеграмма
# telegram_handler = TelegramHandler(settings.TELEGRAM_TOKEN_LOGS_BOT, settings.CHAT_ID, settings.TOPIC_ID)
# telegram_handler.setFormatter(formatter)
# telegram_handler.setLevel(logging.ERROR)

# Корневой логгер
root_logger = logging.getLogger()
root_logger.setLevel(logging.DEBUG)
# root_logger.handlers.clear()

root_logger.addHandler(file_handler)
root_logger.addHandler(console_handler)
# root_logger.addHandler(telegram_handler)

logging.getLogger('telethon').setLevel(logging.INFO)
logging.getLogger('tortoise').setLevel(logging.INFO)
logging.getLogger('apscheduler').setLevel(logging.INFO)