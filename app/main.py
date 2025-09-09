"""Точка входа FastAPI-приложения: подключаем роутеры и настраиваем заголовочный ключ API."""
from __future__ import annotations

from fastapi import FastAPI

from app.core.config import settings
from app.core.security import require_api_key
from app.db.session import engine
from app.models import *  # noqa: F401,F403 импортим модели чтобы метадата была собрана целиком
from app.routers import buildings as buildings_router
from app.routers import organizations as organizations_router

app = FastAPI(title=settings.APP_NAME, version="1.0.0")

# Подключаем роутеры
app.include_router(buildings_router.router)
app.include_router(organizations_router.router)


