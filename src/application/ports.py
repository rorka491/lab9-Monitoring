from __future__ import annotations
import uuid
from typing import Protocol
from src.domain.entities import Order


class OrdersRepository(Protocol):

    def add(self, order: Order) -> None: ...

    def get(self, order_id: uuid.UUID) -> Order | None: ...

    def count_in_progress(self) -> int: ...


class PaymentGateway(Protocol):

    async def pay(self, order: Order) -> None:
        """Проводит оплату; бросает PaymentError при отказе."""


class PaymentError(Exception):
    """Отказ оплаты."""


class Logger(Protocol):
    """Структурированный логгер."""

    def log(self, event: str, *, level: str = "INFO", order_id: str | None = None) -> None: ...


class Metrics(Protocol):
    """Технические и бизнес-метрики."""

    def order_created(self, drink: str) -> None: ...

    def order_completed(self) -> None: ...

    def set_orders_in_progress(self, value: int) -> None: ...
