from __future__ import annotations
import math
from typing import Dict, List, Optional, Set
from .models import Order, OrderStatus, OrderType, Side, Trade
from .order_book import OrderBook


def parse_int(value, field: str) -> int:
    if isinstance(value, bool):
        raise ValueError(f"{field} must be an integer, not bool")
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        if math.isfinite(value) and value.is_integer():
            return int(value)
        raise ValueError(f"{field} must be an integer tick, got {value!r}")
    if isinstance(value, str):
        s = value.strip()
        if s and (s.lstrip("-").isdigit()):
            return int(s)
    raise ValueError(f"{field} must be an integer, got {value!r}")


class MatchingEngine:
    def __init__(self, symbol: str = "DEFAULT", seen_ids: Optional[Set[str]] = None):
        self.symbol = symbol
        self.book = OrderBook(symbol)
        self.trades: List[Trade] = []
        self._trade_counter = 0
        self._clock = 0
        self._seen_ids: Set[str] = seen_ids if seen_ids is not None else set()

    def _validate_order(self, order: Order) -> bool:
        if not isinstance(order.order_id, str) or not order.order_id.strip():
            order.mark_rejected("invalid_order_id")
            return False
        if order.order_id in self._seen_ids or order.order_id in self.book.orders_by_id:
            order.mark_rejected("duplicate_order_id")
            return False
        if isinstance(order.quantity, bool) or not isinstance(order.quantity, int) or order.quantity <= 0:
            order.mark_rejected("invalid_quantity")
            return False
        if isinstance(order.price, bool) or not isinstance(order.price, int):
            order.mark_rejected("invalid_price")
            return False
        if order.order_type == OrderType.LIMIT:
            if order.price <= 0:
                order.mark_rejected("invalid_price")
                return False
        else:
            if order.price < 0:
                order.mark_rejected("invalid_price")
                return False
            order.price = 0
        return True

    def submit_order(self, order: Order) -> List[Trade]:
        if not self._validate_order(order):
            return []

        self._seen_ids.add(order.order_id)
        order.symbol = self.symbol
        if not order.timestamp:
            self._clock += 1
            order.timestamp = self._clock

        executed: List[Trade] = []
        opposite = Side.SELL if order.side == Side.BUY else Side.BUY

        while order.remaining_qty > 0:
            resting = self.book.peek_best(opposite)
            if resting is None:
                break
            if order.order_type == OrderType.LIMIT:
                if order.side == Side.BUY and order.price < resting.price:
                    break
                if order.side == Side.SELL and order.price > resting.price:
                    break

            qty = min(order.remaining_qty, resting.remaining_qty)
            trade_price = resting.price

            order.remaining_qty -= qty
            order.filled_qty += qty
            resting.remaining_qty -= qty
            resting.filled_qty += qty

            if resting.remaining_qty == 0:
                resting.status = OrderStatus.FILLED
                self.book.pop_best(resting.side)
            else:
                resting.status = OrderStatus.PARTIALLY_FILLED

            order.status = (
                OrderStatus.FILLED if order.remaining_qty == 0 else OrderStatus.PARTIALLY_FILLED
            )

            self._trade_counter += 1
            buy_id = order.order_id if order.side == Side.BUY else resting.order_id
            sell_id = resting.order_id if order.side == Side.BUY else order.order_id
            trade = Trade(
                trade_id=f"T{self._trade_counter}",
                symbol=self.symbol,
                buy_order_id=buy_id,
                sell_order_id=sell_id,
                price=trade_price,
                quantity=qty,
                timestamp=max(order.timestamp, resting.timestamp),
            )
            self.trades.append(trade)
            executed.append(trade)

        if order.remaining_qty > 0:
            if order.order_type == OrderType.LIMIT:
                self.book.add_order(order)
            else:
                order.status = OrderStatus.EXPIRED
                order.reason = "market_remainder_expired"

        return executed

    def cancel_order(self, order_id: str) -> bool:
        order = self.book.cancel_order(order_id)
        if order is None:
            return False
        order.status = OrderStatus.CANCELLED
        return True


class ExchangeEngine:
    def __init__(self, default_symbol: str = "DEFAULT"):
        self.default_symbol = default_symbol
        self.engines: Dict[str, MatchingEngine] = {}
        self._seen_ids: Set[str] = set()
        self.order_symbol: Dict[str, str] = {}
        self._global_clock = 0

    def _next_timestamp(self) -> int:
        self._global_clock += 1
        return self._global_clock

    def get_engine(self, symbol: str) -> MatchingEngine:
        symbol = symbol or self.default_symbol
        if symbol not in self.engines:
            self.engines[symbol] = MatchingEngine(symbol)
        return self.engines[symbol]

    def submit_order(self, symbol: str, order: Order) -> List[Trade]:
        return self.get_engine(symbol).submit_order(order)

    def cancel_order(self, symbol: str, order_id: str) -> bool:
        engine = self.engines.get(symbol)
        return engine.cancel_order(order_id) if engine else False

    def snapshot_all(self) -> Dict[str, dict]:
        return {s: e.book.snapshot() for s, e in self.engines.items()}

    def _ack(self, order_id: str, symbol: str, status: str, *,
             reason: Optional[str] = None,
             remaining_qty: Optional[int] = None,
             action: Optional[str] = None) -> dict:
        d = {"type": "ack", "order_id": order_id, "symbol": symbol, "status": status}
        if reason:
            d["reason"] = reason
        if remaining_qty is not None:
            d["remaining_qty"] = remaining_qty
        if action:
            d["action"] = action
        return d

    def _book_update(self, symbol: str) -> dict:
        engine = self.engines.get(symbol)
        if engine is not None:
            snap = engine.book.snapshot()
        else:
            snap = {
                "symbol": symbol, "bids": [], "asks": [],
                "best_bid": None, "best_ask": None, "spread": None,
            }
        return {"type": "book_update", **snap}

    def _handle_new_order(self, msg: dict) -> List[dict]:
        oid_raw = msg.get("order_id")
        oid = str(oid_raw) if oid_raw is not None else ""
        symbol = str(msg.get("symbol") or self.default_symbol)

        if not oid:
            return [
                self._ack(oid, symbol, "REJECTED", reason="missing_order_id"),
                self._book_update(symbol),
            ]

        try:
            side = Side.parse(msg.get("side"))
            otype = OrderType.parse(msg.get("order_type", msg.get("ord_type", "LIMIT")))
            qty_raw = msg["quantity"] if "quantity" in msg else msg["qty"]
            qty = parse_int(qty_raw, "quantity")
            price_raw = msg["price"] if "price" in msg else 0
            price = parse_int(price_raw, "price")
            ts_raw = msg.get("timestamp")
            ts = self._next_timestamp() if (ts_raw is None or ts_raw == 0) else parse_int(ts_raw, "timestamp")
            order = Order(oid, side, otype, price, qty, symbol=symbol, timestamp=ts)
        except Exception as e:
            return [
                self._ack(oid, symbol, "REJECTED", reason=str(e)),
                self._book_update(symbol),
            ]

        engine = self.get_engine(symbol)
        trades = engine.submit_order(order)

        if order.status != OrderStatus.REJECTED and oid not in self.order_symbol:
            self.order_symbol[oid] = symbol

        responses = [
            self._ack(oid, symbol, order.status.value,
                      reason=order.reason, remaining_qty=order.remaining_qty)
        ]
        for t in trades:
            responses.append(t.to_dict(incoming_order_id=oid))
        responses.append(self._book_update(symbol))
        return responses

    def _handle_cancel(self, msg: dict) -> List[dict]:
        oid_raw = msg.get("order_id")
        oid = str(oid_raw) if oid_raw is not None else ""
        symbol = msg.get("symbol") or self.order_symbol.get(oid, self.default_symbol)
        symbol = str(symbol)

        if not oid:
            return [
                self._ack(oid, symbol, "REJECTED", reason="missing_order_id", action="cancel"),
                self._book_update(symbol),
            ]

        engine = self.engines.get(symbol)
        ok = engine.cancel_order(oid) if engine is not None else False
        return [
            self._ack(oid, symbol, "CANCELLED" if ok else "REJECTED",
                      reason=None if ok else "cancel_rejected", action="cancel"),
            self._book_update(symbol),
        ]

    def process_message(self, msg: dict) -> List[dict]:
        if not isinstance(msg, dict):
            return [{"type": "error", "message": "message must be a JSON object"}]
        mtype = msg.get("type") or msg.get("msg_type")
        if mtype == "new_order":
            return self._handle_new_order(msg)
        if mtype == "cancel":
            return self._handle_cancel(msg)
        if mtype in ("get_book", "snapshot", "book_update"):
            symbol = str(msg.get("symbol") or self.default_symbol)
            return [self._book_update(symbol)]
        return [{"type": "error", "message": f"unknown message type: {mtype!r}"}]
