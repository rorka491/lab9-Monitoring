import uuid
from dishka.integrations.fastapi import FromDishka, inject
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import PlainTextResponse
from prometheus_client import generate_latest
from src.application.complete_order import CompleteOrderUseCase
from src.application.create_order import CreateOrderUseCase
from src.domain.entities import Order
from src.domain.errors import OrderAlreadyCompletedError, OrderNotFoundError
from src.infrastructure.api.schemas import OrderCreateRequest, OrderResponse

orders_router = APIRouter(prefix="/orders", tags=["orders"])


@orders_router.post("/{order_id}/complete", status_code=status.HTTP_200_OK)
@inject
def complete_order_endpoint(
    order_id: uuid.UUID,
    use_case: FromDishka[CompleteOrderUseCase],
) -> OrderResponse:
    try:
        order = use_case.execute(order_id)
    except OrderNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)
        ) from exc
    except OrderAlreadyCompletedError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(exc)
        ) from exc
    return _to_response(order)


@orders_router.post("", status_code=status.HTTP_201_CREATED)
@inject
async def create_order_endpoint(
    payload: OrderCreateRequest,
    use_case: FromDishka[CreateOrderUseCase],
) -> OrderResponse:
    try:
        order = await use_case.execute(payload.drink, payload.quantity)
    except ValueError as exc: 
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Unknown drink: {payload.drink}",
        ) from exc
    return _to_response(order)


def _to_response(order: Order) -> OrderResponse:
    return OrderResponse(
        id=order.id,
        drink=order.drink,
        quantity=order.quantity,
        total=order.total,
        status=order.status,
    )


metrics_router = APIRouter(tags=["metrics"])


@metrics_router.get("/metrics")
def metrics_endpoint() -> PlainTextResponse:
    return PlainTextResponse(
        generate_latest().decode("utf-8"),
        media_type="text/plain; version=0.0.4; charset=utf-8",
    )


health_router = APIRouter(tags=["health"])


@health_router.get("/health")
def health_endpoint() -> dict[str, str]:
    return {"status": "ok"}
