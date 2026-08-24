from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Side(str, Enum):
    BUY = "BUY"
    SELL = "SELL"

    @property
    def opposite(self) -> "Side":
        return Side.SELL if self is Side.BUY else Side.BUY


class OrderType(str, Enum):
    LIMIT = "LIMIT"
    MARKET = "MARKET"


@dataclass
class Order:
    order_id: int
    agent_id: str
    side: Side
    quantity: int
    remaining: int
    timestamp: int
    order_type: OrderType
    price: float | None = None


@dataclass(frozen=True)
class Trade:
    timestamp: int
    price: float
    quantity: int
    maker_order_id: int
    taker_order_id: int
    maker_agent_id: str
    taker_agent_id: str
    maker_side: Side
