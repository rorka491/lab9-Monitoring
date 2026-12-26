from __future__ import annotations

import uuid
from dataclasses import dataclass

from src.application.ports import Logger, Metrics, OrdersRepository, PaymentGateway
from src.domain.entities import Order
from src.domain.errors import OrderNotFoundError  # noqa: F401  (используется только репозиторием)
from src.domain.menu import Drink, price_of


@dataclass(slots=True)
class CreateOrderResult:
    order: Order


class CreateOrderUseCase:
    def __init__(
        self,
        repository: OrdersRepository,
        payment_gateway: PaymentGateway,
        logger: Logger,
        metrics: Metrics,
    ) -> None:
        self._repository = repository
        self._payment_gateway = payment_gateway
        self._logger = logger
        self._metrics = metrics

    async def execute(self, drink: str, quantity: int) -> Order:
        drink_type = Drink(drink)

        order = Order(
            id=uuid.uuid4(),
            drink=drink_type.value,
            quantity=quantity,
            total=price_of(drink_type) * quantity,
        )

        await self._payment_gateway.pay(order)

        self._repository.add(order)
        self._metrics.order_created(order.drink)
        self._metrics.set_orders_in_progress(self._repository.count_in_progress())
        self._logger.log(
            "order_created",
            order_id=str(order.id),
        )
        return order
