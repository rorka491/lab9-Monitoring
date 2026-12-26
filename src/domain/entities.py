"""Доменные сущности заказа."""

from __future__ import annotations

import enum
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from src.domain.enums import OrderStatus


@dataclass(slots=True)
class Order:

    id: uuid.UUID
    drink: str
    quantity: int
    total: int
    status: OrderStatus = OrderStatus.IN_PROGRESS
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @property
    def is_completed(self) -> bool:
        return self.status is OrderStatus.COMPLETED
