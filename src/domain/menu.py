"""Меню кофейни: напитки и цены (бизнес-правило)."""

from __future__ import annotations

from enum import StrEnum


class Drink(StrEnum):
    ESPRESSO = "espresso"
    CAPPUCCINO = "cappuccino"
    TEA = "tea"


# Цена напитка в рублях.
PRICES: dict[Drink, int] = {
    Drink.ESPRESSO: 150,
    Drink.CAPPUCCINO: 220,
    Drink.TEA: 120,
}

# Количество порций в заказе — от 1 до 10.
MIN_QUANTITY = 1
MAX_QUANTITY = 10


def price_of(drink: Drink) -> int:
    return PRICES[drink]
