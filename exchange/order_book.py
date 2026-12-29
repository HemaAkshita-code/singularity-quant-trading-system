from __future__ import annotations
import heapq
from typing import Dict, List, Optional, Tuple
from .models import Order, Side


class OrderBook:
    """
    Price-Time Priority (FIFO) Limit Order Book.

    - bids: max-heap of prices, FIFO dict per price
    - asks: min-heap of prices, FIFO dict per price
    - O(1) cancel by order_id via orders_by_id + per-level dict
    """

    def __init__(self, symbol: str = "DEFAULT"):
        self.symbol = symbol
        self.bids: Dict[int, Dict[str, Order]] = {}
        self.asks: Dict[int, Dict[str, Order]] = {}
        self._bid_heap: List[int] = []   # stores -price
        self._ask_heap: List[int] = []   # stores +price
        self.orders_by_id: Dict[str, Order] = {}  # active orders, arrival order

    def add_order(self, order: Order) -> None:
        if order.order_id in self.orders_by_id:
            raise ValueError(f"Duplicate active order_id: {order.order_id}")
        if order.remaining_qty <= 0:
            raise ValueError("Cannot rest order with non-positive quantity")
        order.symbol = self.symbol
        self.orders_by_id[order.order_id] = order

        if order.side == Side.BUY:
            book = self.bids
            heap = self._bid_heap
        else:
            book = self.asks
            heap = self._ask_heap

        if order.price not in book:
            book[order.price] = {}
            heapq.heappush(heap, -order.price if order.side == Side.BUY else order.price)
        book[order.price][order.order_id] = order

    def _clean_heaps(self) -> None:
        while self._bid_heap:
            p = -self._bid_heap[0]
            if p in self.bids and self.bids[p]:
                break
            heapq.heappop(self._bid_heap)

        while self._ask_heap:
            p = self._ask_heap[0]
            if p in self.asks and self.asks[p]:
                break
            heapq.heappop(self._ask_heap)

    def best_bid(self) -> Optional[int]:
        self._clean_heaps()
        return -self._bid_heap[0] if self._bid_heap else None

    def best_ask(self) -> Optional[int]:
        self._clean_heaps()
        return self._ask_heap[0] if self._ask_heap else None

    def peek_best(self, side: Side) -> Optional[Order]:
        side = Side.parse(side)
        p = self.best_bid() if side == Side.BUY else self.best_ask()
        if p is None:
            return None
        level = (self.bids if side == Side.BUY else self.asks).get(p)
        if not level:
            return None
        return next(iter(level.values()))  # earliest inserted = FIFO front

    def pop_best(self, side: Side) -> Optional[Order]:
        order = self.peek_best(side)
        if order is None:
            return None
        book = self.bids if order.side == Side.BUY else self.asks
        level = book.get(order.price)
        if level and order.order_id in level:
            del level[order.order_id]
            if not level:
                del book[order.price]
        self.orders_by_id.pop(order.order_id, None)
        return order

    def cancel_order(self, order_id: str) -> Optional[Order]:
        order = self.orders_by_id.get(order_id)
        if order is None or not order.is_active:
            return None
        book = self.bids if order.side == Side.BUY else self.asks
        level = book.get(order.price)
        if level and order_id in level:
            del level[order_id]
            if not level:
                del book[order.price]
        self.orders_by_id.pop(order_id, None)
        return order

    def get_order(self, order_id: str) -> Optional[Order]:
        return self.orders_by_id.get(order_id)

    def depth(self, levels: int = 10) -> Tuple[List[Tuple[int, int]], List[Tuple[int, int]]]:
        self._clean_heaps()
        bid_prices = sorted(self.bids.keys(), reverse=True)[:levels]
        ask_prices = sorted(self.asks.keys())[:levels]
        bids = [
            (p, sum(o.remaining_qty for o in self.bids[p].values()))
            for p in bid_prices
            if self.bids.get(p)
        ]
        asks = [
            (p, sum(o.remaining_qty for o in self.asks[p].values()))
            for p in ask_prices
            if self.asks.get(p)
        ]
        return bids, asks

    def snapshot(self) -> dict:
        bids, asks = self.depth()
        bb = self.best_bid()
        ba = self.best_ask()
        return {
            "symbol": self.symbol,
            "bids": [[p, q] for p, q in bids],
            "asks": [[p, q] for p, q in asks],
            "best_bid": bb,
            "best_ask": ba,
            "spread": (ba - bb) if (bb is not None and ba is not None) else None,
        }

    def assert_invariants(self) -> None:
        bb, ba = self.best_bid(), self.best_ask()
        if bb is not None and ba is not None:
            assert bb < ba, f"Crossed book: bid={bb}, ask={ba}"

        level_ids = set()
        for p, level in self.bids.items():
            assert isinstance(p, int) and p > 0
            for oid, o in level.items():
                assert oid == o.order_id
                assert o.side == Side.BUY
                assert o.price == p
                assert o.remaining_qty > 0
                assert o.is_active
                level_ids.add(oid)
        for p, level in self.asks.items():
            assert isinstance(p, int) and p > 0
            for oid, o in level.items():
                assert oid == o.order_id
                assert o.side == Side.SELL
                assert o.price == p
                assert o.remaining_qty > 0
                assert o.is_active
                level_ids.add(oid)
        assert level_ids == set(self.orders_by_id.keys()), "orders_by_id mismatch"
