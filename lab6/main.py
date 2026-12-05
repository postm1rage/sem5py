import logging

from fastapi import FastAPI

from app.config import Settings
from app.routers.items import router


logging.basicConfig(level=logging.INFO)
settings = Settings()
app = FastAPI(
    title=settings.app_name,
    description="API для создания, просмотра и обновления товаров.",
    version="1.0.0",
    contact={"name": "Студент", "email": settings.admin_email},
)
app.include_router(router)


@app.get("/")
def read_root():
    return {"message": "Hello, FastAPI!"}


@app.get("/info")
def get_info():
    return settings.model_dump()
