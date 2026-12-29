from __future__ import annotations
from typing import Iterable, List
from .models import Order, OrderStatus, OrderType, Side
from .matching_engine import MatchingEngine


def run_text_lines(lines: Iterable[str], symbol: str = "DEFAULT") -> List[str]:
    engine = MatchingEngine(symbol)
    out: List[str] = []

    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        parts = line.split()
        kind = parts[0]

        if kind == "X":
            oid = parts[1]
            order = engine.book.get_order(oid)
            if order is not None and engine.cancel_order(oid):
                out.append(f"CANCEL {oid} {order.remaining_qty}")
            else:
                out.append(f"REJECT {oid}")
            continue

        if kind in ("L", "M"):
            oid = parts[1]
            side = Side.parse(parts[2])
            price = int(parts[3])
            qty = int(parts[4])
            otype = OrderType.LIMIT if kind == "L" else OrderType.MARKET
            order = Order(oid, side, otype, price, qty, symbol=symbol)
            trades = engine.submit_order(order)

            if order.status == OrderStatus.REJECTED:
                out.append(f"REJECT {oid}")
                continue

            for tr in trades:
                resting_id = tr.sell_order_id if order.side == Side.BUY else tr.buy_order_id
                out.append(f"FILL {oid} {resting_id} {tr.price} {tr.quantity}")

            if order.remaining_qty > 0:
                if order.order_type == OrderType.LIMIT:
                    out.append(f"REST {oid} {order.price} {order.remaining_qty}")
                else:
                    out.append(f"EXPIRE {oid} {order.remaining_qty}")
            continue

        raise ValueError(f"Bad row: {line}")

    for o in engine.book.orders_by_id.values():
        side_char = "B" if o.side == Side.BUY else "S"
        out.append(f"OPEN {o.order_id} {side_char} {o.price} {o.remaining_qty}")

    return out
