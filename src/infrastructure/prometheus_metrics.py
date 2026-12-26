from __future__ import annotations

from prometheus_client import Counter, Gauge, Histogram

HTTP_REQUESTS_TOTAL = Counter(
    "http_requests_total",
    "Число обработанных HTTP-запросов",
    labelnames=("method", "path", "status"),
)
HTTP_REQUEST_DURATION_SECONDS = Histogram(
    "http_request_duration_seconds",
    "Длительность обработки HTTP-запроса",
    labelnames=("method", "path"),
)

ORDERS_CREATED_TOTAL = Counter(
    "orders_created_total",
    "Число созданных заказов",
    labelnames=("drink",),
)
ORDERS_IN_PROGRESS = Gauge(
    "orders_in_progress",
    "Число заказов в статусе in_progress",
)


class PrometheusMetrics:
    def order_created(self, drink: str) -> None:
        ORDERS_CREATED_TOTAL.labels(drink=drink).inc()

    # def order_completed(self) -> None:
        # pass

    def set_orders_in_progress(self, value: int) -> None:
        ORDERS_IN_PROGRESS.set(value)
