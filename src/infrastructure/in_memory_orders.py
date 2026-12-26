from __future__ import annotations

import uuid

from src.domain.entities import Order, OrderStatus


class InMemoryOrdersRepository:
    def __init__(self) -> None:
        self._orders: dict[uuid.UUID, Order] = {}

    def add(self, order: Order) -> None:
        self._orders[order.id] = order

    def get(self, order_id: uuid.UUID) -> Order | None:
        return self._orders.get(order_id)

    def count_in_progress(self) -> int:
        return sum(
            1 for order in self._orders.values()
            if order.status is OrderStatus.IN_PROGRESS
        )
