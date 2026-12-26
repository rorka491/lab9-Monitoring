from __future__ import annotations
import asyncio
from src.domain.entities import Order


PAYMENT_DELAY_SECONDS = 0.2

class SimulatedPaymentGateway:
    async def pay(self, order: Order) -> None:
        await asyncio.sleep(PAYMENT_DELAY_SECONDS)
