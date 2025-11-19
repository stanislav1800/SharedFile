# SharedFile

SharedFile — сервис для удобной загрузки файлов в облачные хранилища с ограниченным сроком хранения.
Проект включает backend на FastAPI и Telegram-бота на Aiogram, которые вместе позволяют пользователям загружать файлы и получать ссылки на них, в то время как система автоматически удаляет устаревшие файлы.

---

## Стек технологий

| Компонент          | Технология                     |
| ------------------ | ------------------------------ |
| Backend            | FastAPI                        |
| Telegram Bot       | Aiogram + Dialog-Aiogram       |
| База данных        | PostgreSQL                     |
| Очередь задач      | Redis + Celery (Worker + Beat) |
| Облачное хранилище | Яндекс.Диск                    |
| Telegram API       | Local telegram-bot-api         |


---

## Функциональность

- #### Регистрация через Telegram
Пользователи автоматически создаются в системе при первом обращении.
- #### Загрузка файлов в облачное хранилище 
На данный момент поддерживается Яндекс.Диск.
- #### Автоматическое удаление файлов 
Файлы удаляются Celery worker'ом после истечения срока жизни.
- #### Telegram бот
Удобное взаимодействие с системой через Telegram.
- #### Обход ограничений Telegram на загрузку файлов
Используется поднятый локально telegram-bot-api.

---

## Установка и запуск

### 1. Клонирование проекта

```bash
git clone <URL_репозитория>
cd SharedFile
```

### 2. Создание `.env` файла

Создайте файл `.env` и заполните его на основе примера `.env.example`


### 3. Запуск через Docker Compose

```bash
docker-compose up --build
```

После запуска будут доступны:

| Сервис           | URL                                            |
| ---------------- | ---------------------------------------------- |
| Backend          | [http://localhost:8001](http://localhost:8001) |
| Telegram-Bot-API | [http://localhost:8081](http://localhost:8081) |
| PostgreSQL       | порт 5433 (проброшенный)                       |
| Redis            | порт 6379                                      |
| Telegram Bot     | работает внутри Docker                         |


---

## Структура проекта

```
SharedFile/
├── backend/           # FastAPI backend
│   ├── main.py        # Точка входа FastAPI
│   │── celery_app.py  # Celery конфигурация
│   │── config.py      # Настройки приложения
│   │── database.py    # Подключение PostgreSQL
│   │── exceptions.py  # Ошибки
│   ├── requirements.txt
│   ├── Dockerfile     
│   ├── api/           # Роутеры FastAPI
│   ├── models/        # SQLModel модели
│   ├── schemas/       # Схемы для описания данных
│   ├── service/       # Работа с хранилищем
│   └── tasks/         # Celery задачи
│
├── bot/               # Telegram Bot
│   ├── main.py        # Точка входа бота
│   ├── states.py      # Состояния FSM
│   ├── requirements.txt
│   ├── Dockerfile     
│   ├── configs/       # Настройки бота
│   ├── handlers/      # Хендлеры Aiogram
│   ├── dialogs/       # Диалоги Dialog-Aiogram
│   └── services/      # Взаимодействие с backend
│
├── docker-compose.yml
├── .env
└── README.md
```
---

## Особенности проекта

- Использует SQLModel — современную ORM на основе Pydantic.
- Асинхронный стек: FastAPI + async SQLAlchemy + async Celery tasks.
- Чёткое разделение backend и Telegram-бота.
- Автоматическое выполнение фоновых задач через Celery Beat.
- Гибкая система хранилищ (в будущем можно добавить google, S3 и др.).

---

##  Планы на развитие

- Добавить авторизацию пользователей в веб-интерфейсе.
- Поддержка дополнительных облачных хранилищ (google, S3 и др.).
- Веб-панель управления файлами.
- Админка для просмотра пользователей и активности.
