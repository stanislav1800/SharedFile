import logging

from celery import Celery

from backend.config import settings

logger = logging.getLogger(__name__)

# _P = ParamSpec("_P")
# _R = TypeVar("_R")


# def async_task(app: Celery, *args: Any, **kwargs: Any):
#     def _decorator(func: Callable[_P, Coroutine[Any, Any, _R]]) -> Task:
#         sync_call = sync.AsyncToSync(func)

#         @app.task(*args, **kwargs)
#         @wraps(func)
#         def _decorated(*args: _P.args, **kwargs: _P.kwargs) -> _R:
#             return sync_call(*args, **kwargs)

#         return _decorated

#     return _decorator

celery = Celery(
    "worker",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["backend.tasks"]
)

# Конфигурация Celery
celery.conf.update(
    # Настройки сериализации
    task_serializer="json",  # Формат сериализации задач
    accept_content=["json"],  # Принимаемые форматы данных
    result_serializer="json",  # Формат сериализации результатов
    
    # # Настройки времени
    # timezone=settings.timezone,  # Часовой пояс
    # enable_utc=True,  # Использовать UTC для внутренних операций
    
    # # Настройки отслеживания
    # task_track_started=True,  # Отслеживать начало выполнения задач
    # task_ignore_result=False,  # Сохранять результаты задач
    
    # # Настройки таймаутов
    # task_time_limit=30 * 60,  # Максимальное время выполнения задачи (30 минут)
    # task_soft_time_limit=25 * 60,  # Мягкий таймаут (25 минут)
    
    # # Настройки воркера
    # worker_prefetch_multiplier=1,  # Количество задач, которые воркер берёт одновременно
    # worker_max_tasks_per_child=1000,  # Максимальное количество задач на дочерний процесс
    
    # # Настройки очередей
    # task_default_queue="default",  # Очередь по умолчанию
    # task_routes={
    #     "app.tasks.email_tasks.*": {"queue": "email"},
    #     "app.tasks.file_tasks.*": {"queue": "files"},
    #     "app.tasks.report_tasks.*": {"queue": "reports"},
    # },
    
    # # Настройки повторных попыток
    # task_acks_late=True,  # Подтверждать выполнение задачи только после успешного завершения
    # worker_disable_rate_limits=False,  # Не отключать ограничения скорости
    
    # # Настройки логирования
    # worker_log_format="[%(asctime)s: %(levelname)s/%(processName)s] %(message)s",
    # worker_task_log_format="[%(asctime)s: %(levelname)s/%(processName)s] [%(task_name)s(%(task_id)s)] %(message)s",
)

celery.conf.beat_schedule = {
    "delete-expired-files-every-minute": {
        "task": "delete_expired_files",
        "schedule": 60.0,  # каждые 60 секунд
    },
}
