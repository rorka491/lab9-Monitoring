"""Слой доставки: HTTP-адаптеры FastAPI."""

from src.infrastructure.api.routes import (
    health_router,
    metrics_router,
    orders_router,
)

__all__ = ["health_router", "metrics_router", "orders_router"]
