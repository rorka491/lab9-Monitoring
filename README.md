# Лабораторная работа №9 — Сбор телеметрии и построение панелей мониторинга в Grafana

Сервис заказов кофейни на FastAPI с телеметрией (Prometheus), структурным JSON-логированием,
панелью мониторинга Grafana и алертом ServiceDown.

## Архитектура (DI через Dishka)

```
src/
├── domain/            # Домен: сущности, меню, ошибки. Не зависит ни от чего.
│   ├── entities.py    #   Order, OrderStatus
│   ├── menu.py        #   напитки и цены (150/220/120), лимит quantity 1..10
│   └── errors.py      #   OrderNotFoundError, OrderAlreadyCompletedError
├── application/       # Сценарии использования, знают только о домене и портах.
│   ├── ports.py       #   интерфейсы: OrdersRepository, PaymentGateway, Logger, Metrics
│   ├── create_order.py
│   └── complete_order.py
├── infrastructure/    # Реализации портов.
│   ├── in_memory_orders.py    # хранилище заказов в памяти процесса
│   ├── simulated_payment.py   # имитация оплаты: 200 мс, всегда успешна
│   ├── json_logging.py        # JSON-логи в stdout (timestamp, level, event, order_id)
│   ├── prometheus_metrics.py  # метрики prometheus-client
│   └── api/
│       ├── routes.py            # роутеры /orders, /metrics, /health (Dishka inject)
│       ├── schemas.py           # Pydantic-схемы запросов/ответов
│       └── metrics_middleware.py # http_requests_total + duration (кроме /metrics, /health)
├── di.py              # контейнер Dishka: провайдеры всех слоёв
└── main.py            # сборка FastAPI-приложения
```

Зависимости направлены внутрь: `infrastructure → application → domain`.
Use cases внедряются в обработчики через `dishka.integrations.fastapi` (`FromDishka` + `inject`).

## Запуск

```bash
docker compose up --build
```

- сервис: http://localhost:8000
- Prometheus: http://localhost:9090 (цель `app` — UP)
- Grafana: http://localhost:3000 (admin/admin), панель «Кофейня» provisioned

## Эндпоинты

| Метод | Путь | Описание |
|---|---|---|
| POST | `/orders` | создать заказ (drink, quantity 1..10) → 201; 422 при неверных данных |
| POST | `/orders/{id}/complete` | выполнить заказ; 404 если не найден, 409 если уже выполнен |
| GET | `/health` | `{"status": "ok"}` |
| GET | `/metrics` | метрики Prometheus |

## Демонстрационные запросы

```bash
./requests_demo.sh   # 6 заказов + 6 complete + повторный complete (409)
```

Поиск логов выполненного заказа:

```bash
docker compose logs app | grep <order_id>
```

## Grafana: PromQL-запросы панелей

1. **Запросы в секунду** (reqps):
   `sum by (path) (rate(http_requests_total[1m]))`
2. **Доля ошибок** (percent):
   `100 * sum(rate(http_requests_total{status=~"5.."}[1m])) / sum(rate(http_requests_total[1m]))`
3. **Время ответа** (s):
   `histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket{method="POST", path="/orders"}[1m])))`

## Алерт ServiceDown

`prometheus/alerts.yml`: `up{job="app"} == 0` в течение 30 секунд.

```bash
docker compose stop app      # через ~30-40 с алерт -> Firing
docker compose start app     # после восстановления -> алерт снят
```
# lab9-Monitoring
