"""Точка сборки FastAPI-приложения."""

from dishka.integrations.fastapi import setup_dishka
from fastapi import FastAPI

from src.di import create_container
from src.infrastructure.api import health_router, metrics_router, orders_router
from src.infrastructure.api.metrics_middleware import MetricsMiddleware

app = FastAPI(title="Coffee Orders API", version="0.1.0")

app.add_middleware(MetricsMiddleware)

setup_dishka(create_container(), app)

app.include_router(orders_router)
app.include_router(metrics_router)
app.include_router(health_router)
