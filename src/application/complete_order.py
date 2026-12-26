from __future__ import annotations

import uuid

from src.application.ports import Logger, Metrics, OrdersRepository
from src.domain.entities import Order, OrderStatus
from src.domain.errors import OrderAlreadyCompletedError, OrderNotFoundError


class CompleteOrderUseCase:
    def __init__(
        self,
        repository: OrdersRepository,
        logger: Logger,
        metrics: Metrics,
    ) -> None:
        self._repository = repository
        self._logger = logger
        self._metrics = metrics

    def execute(self, order_id: uuid.UUID) -> Order:
        order = self._repository.get(order_id)
        if order is None:
            raise OrderNotFoundError(str(order_id))
        if order.is_completed:
            raise OrderAlreadyCompletedError(str(order_id))

        order.status = OrderStatus.COMPLETED
        self._metrics.set_orders_in_progress(self._repository.count_in_progress())
        self._logger.log(
            "order_completed",
            order_id=str(order.id),
        )
        return order
