from __future__ import annotations

from .order_book import LimitOrderBook
from .orders import Order, OrderType, Side, Trade


class Exchange:
    def __init__(self, tick_size: float = 0.01):
        self.book = LimitOrderBook(tick_size=tick_size)
        self._next_order_id = 1
        self._timestamp = 0
        self.trades: list[Trade] = []

    def _new_order(self, agent_id: str, side: Side, quantity: int, order_type: OrderType, price: float | None = None) -> Order:
        self._timestamp += 1
        order = Order(
            order_id=self._next_order_id,
            agent_id=agent_id,
            side=side,
            quantity=quantity,
            remaining=quantity,
            timestamp=self._timestamp,
            order_type=order_type,
            price=price,
        )
        self._next_order_id += 1
        return order

    def limit_order(self, agent_id: str, side: Side, price: float, quantity: int) -> tuple[int, list[Trade]]:
        order = self._new_order(agent_id, side, quantity, OrderType.LIMIT, price)
        trades, _ = self.book.submit(order)
        self.trades.extend(trades)
        return order.order_id, trades

    def market_order(self, agent_id: str, side: Side, quantity: int) -> tuple[int, list[Trade]]:
        order = self._new_order(agent_id, side, quantity, OrderType.MARKET)
        trades, _ = self.book.submit(order)
        self.trades.extend(trades)
        return order.order_id, trades

    def cancel(self, order_id: int) -> bool:
        return self.book.cancel(order_id)
