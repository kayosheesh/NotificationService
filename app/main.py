from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.routes.notifications import router as notifications_router
from app.database.mongodb import check_mongodb
from app.services.rabbitmq_service import (
    connect_rabbitmq,
    close_rabbitmq
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_rabbitmq()
    yield
    await close_rabbitmq()


app = FastAPI(
    title="Notification Service",
    description="REST API для управления уведомлениями",
    version="1.0.0",
    lifespan=lifespan
)

app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(notifications_router)

@app.get("/")
async def root():
    return FileResponse(
        Path(__file__).resolve().parent.parent / "static" / "index.html"
    )


@app.get("/health")
async def health_check():
    return {
        "status": "ok"
    }


@app.get("/health/mongodb")
async def mongodb_health_check():
    try:
        check_mongodb()
        return {
            "status": "ok",
            "mongodb": "connected"
        }
    except Exception as error:
        return {
            "status": "error",
            "mongodb": str(error)
        }


@app.get("/health/rabbitmq")
async def rabbitmq_health_check():
    from app.services.rabbitmq_service import connection

    if connection and not connection.is_closed:
        return {
            "status": "ok",
            "rabbitmq": "connected"
        }

    return {
        "status": "error",
        "rabbitmq": "disconnected"
    }
