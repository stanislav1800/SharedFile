from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.api.v1.routers import router
from backend.database import init_db

description = '''

'''

@asynccontextmanager
async def lifespan(app: FastAPI):
    # код, который выполняется **до** приема запросов (инициализация базы, соединения и т.д.)
    await init_db()  
    yield
    # код, который выполняется **при завершении** приложения (завершение сессий, выгрузка, etc.)
    # await shutdown_cleanup()

app = FastAPI(
    title="WeatherApp",
    version='0.1.0',
    lifespan=lifespan
)

app.include_router(
    router, 
    # prefix="/yadisk", 
    tags=["Yadisk"]
)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)