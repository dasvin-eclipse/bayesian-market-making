from __future__ import annotations

from collections import defaultdict, deque

from .orders import Order, OrderType, Side, Trade


class LimitOrderBook:
    """Clear price-time-priority limit order book with partial fills."""

    def __init__(self, tick_size: float = 0.01):
        if tick_size <= 0:
            raise ValueError("tick_size must be positive")
        self.tick_size = float(tick_size)
        self._bids: dict[float, deque[Order]] = defaultdict(deque)
        self._asks: dict[float, deque[Order]] = defaultdict(deque)
        self._orders: dict[int, Order] = {}

    def _round_price(self, price: float) -> float:
        ticks = round(price / self.tick_size)
        return round(ticks * self.tick_size, 10)

    @property
    def best_bid(self) -> float | None:
        return max(self._bids) if self._bids else None

    @property
    def best_ask(self) -> float | None:
        return min(self._asks) if self._asks else None

    @property
    def spread(self) -> float | None:
        if self.best_bid is None or self.best_ask is None:
            return None
        return self.best_ask - self.best_bid

    def depth(self, side: Side, levels: int = 5) -> list[tuple[float, int]]:
        book = self._bids if side is Side.BUY else self._asks
        prices = sorted(book, reverse=(side is Side.BUY))[:levels]
        return [(p, sum(o.remaining for o in book[p])) for p in prices]

    def get_order(self, order_id: int) -> Order | None:
        return self._orders.get(order_id)

    def cancel(self, order_id: int) -> bool:
        order = self._orders.pop(order_id, None)
        if order is None or order.price is None:
            return False
        book = self._bids if order.side is Side.BUY else self._asks
        queue = book.get(order.price)
        if queue is None:
            return False
        kept = deque(o for o in queue if o.order_id != order_id)
        if kept:
            book[order.price] = kept
        else:
            book.pop(order.price, None)
        return True

    def submit(self, order: Order) -> tuple[list[Trade], Order | None]:
        if order.quantity <= 0 or order.remaining <= 0:
            raise ValueError("order quantity must be positive")
        if order.order_type is OrderType.LIMIT and order.price is None:
            raise ValueError("limit order requires a price")
        if order.price is not None:
            order.price = self._round_price(order.price)

        trades = self._match(order)
        resting = None
        if order.remaining > 0 and order.order_type is OrderType.LIMIT:
            self._rest(order)
            resting = order
        return trades, resting

    def _can_cross(self, incoming: Order, best_price: float) -> bool:
        if incoming.order_type is OrderType.MARKET:
            return True
        assert incoming.price is not None
        if incoming.side is Side.BUY:
            return incoming.price >= best_price
        return incoming.price <= best_price

    def _match(self, incoming: Order) -> list[Trade]:
        trades: list[Trade] = []
        while incoming.remaining > 0:
            opposite = self._asks if incoming.side is Side.BUY else self._bids
            if not opposite:
                break
            best_price = min(opposite) if incoming.side is Side.BUY else max(opposite)
            if not self._can_cross(incoming, best_price):
                break
            queue = opposite[best_price]
            while queue and incoming.remaining > 0:
                maker = queue[0]
                qty = min(incoming.remaining, maker.remaining)
                trades.append(
                    Trade(
                        timestamp=incoming.timestamp,
                        price=best_price,
                        quantity=qty,
                        maker_order_id=maker.order_id,
                        taker_order_id=incoming.order_id,
                        maker_agent_id=maker.agent_id,
                        taker_agent_id=incoming.agent_id,
                        maker_side=maker.side,
                    )
                )
                incoming.remaining -= qty
                maker.remaining -= qty
                if maker.remaining == 0:
                    queue.popleft()
                    self._orders.pop(maker.order_id, None)
            if not queue:
                opposite.pop(best_price, None)
        return trades

    def _rest(self, order: Order) -> None:
        assert order.price is not None
        book = self._bids if order.side is Side.BUY else self._asks
        book[order.price].append(order)
        self._orders[order.order_id] = order

    def snapshot(self, levels: int = 5) -> dict[str, list[tuple[float, int]]]:
        return {"bids": self.depth(Side.BUY, levels), "asks": self.depth(Side.SELL, levels)}
