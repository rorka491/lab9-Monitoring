from __future__ import annotations

from dishka import AsyncContainer, Provider, Scope, make_async_container, provide

from src.application.complete_order import CompleteOrderUseCase
from src.application.create_order import CreateOrderUseCase
from src.application.ports import Logger, Metrics, OrdersRepository, PaymentGateway
from src.infrastructure.in_memory_orders import InMemoryOrdersRepository
from src.infrastructure.json_logging import JsonLogger
from src.infrastructure.prometheus_metrics import PrometheusMetrics
from src.infrastructure.simulated_payment import SimulatedPaymentGateway


class ApplicationProvider(Provider):

    create_order = provide(CreateOrderUseCase, scope=Scope.REQUEST)
    complete_order = provide(CompleteOrderUseCase, scope=Scope.REQUEST)


class InfrastructureProvider(Provider):

    @provide(scope=Scope.APP)
    def get_repository(self) -> OrdersRepository:
        return InMemoryOrdersRepository()

    @provide(scope=Scope.APP)
    def get_payment_gateway(self) -> PaymentGateway:
        return SimulatedPaymentGateway()

    @provide(scope=Scope.APP)
    def get_logger(self) -> Logger:
        # JsonLogger конфигурируется здесь — это инфраструктурная настройка.
        return JsonLogger(name="coffee")

    @provide(scope=Scope.APP)
    def get_metrics(self) -> Metrics:
        return PrometheusMetrics()


def create_container() -> AsyncContainer:
    return make_async_container(
        ApplicationProvider(),
        InfrastructureProvider(),
    )
