from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class Side(str, Enum):
    BUY = "BUY"
    SELL = "SELL"

    @classmethod
    def parse(cls, value) -> "Side":
        if isinstance(value, cls):
            return value
        if not isinstance(value, str):
            raise ValueError(f"invalid side: {value!r}")
        v = value.strip().upper()
        if v in ("B", "BUY", "BID"):
            return cls.BUY
        if v in ("S", "SELL", "ASK"):
            return cls.SELL
        raise ValueError(f"invalid side: {value!r}")


class OrderType(str, Enum):
    LIMIT = "LIMIT"
    MARKET = "MARKET"

    @classmethod
    def parse(cls, value) -> "OrderType":
        if isinstance(value, cls):
            return value
        if not isinstance(value, str):
            raise ValueError(f"invalid order_type: {value!r}")
        v = value.strip().upper()
        if v in ("L", "LIMIT"):
            return cls.LIMIT
        if v in ("M", "MARKET"):
            return cls.MARKET
        raise ValueError(f"invalid order_type: {value!r}")


class OrderStatus(str, Enum):
    NEW = "NEW"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    FILLED = "FILLED"
    CANCELLED = "CANCELLED"
    EXPIRED = "EXPIRED"
    REJECTED = "REJECTED"


@dataclass
class Order:
    order_id: str
    side: Side
    order_type: OrderType
    price: int                 # integer ticks/paise; 0 for MARKET
    quantity: int
    symbol: str = "DEFAULT"
    timestamp: int = 0         # 0 lets engine assign deterministic clock
    remaining_qty: int = field(init=False)
    filled_qty: int = field(default=0, init=False)
    status: OrderStatus = field(default=OrderStatus.NEW, init=False)
    reason: Optional[str] = field(default=None, init=False)

    def __post_init__(self) -> None:
        if not isinstance(self.side, Side):
            self.side = Side.parse(self.side)
        if not isinstance(self.order_type, OrderType):
            self.order_type = OrderType.parse(self.order_type)
        self.remaining_qty = self.quantity

    @property
    def is_active(self) -> bool:
        return (
            self.status in (OrderStatus.NEW, OrderStatus.PARTIALLY_FILLED)
            and self.remaining_qty > 0
        )

    def mark_rejected(self, reason: str) -> None:
        self.status = OrderStatus.REJECTED
        self.reason = reason


@dataclass(frozen=True)
class Trade:
    trade_id: str
    symbol: str
    buy_order_id: str
    sell_order_id: str
    price: int
    quantity: int
    timestamp: int

    def to_dict(self, incoming_order_id: Optional[str] = None) -> dict:
        d = {
            "type": "fill",
            "trade_id": self.trade_id,
            "symbol": self.symbol,
            "buy_order_id": self.buy_order_id,
            "sell_order_id": self.sell_order_id,
            "price": self.price,
            "quantity": self.quantity,
            "timestamp": self.timestamp,
        }
        if incoming_order_id is not None:
            d["order_id"] = incoming_order_id
        return d
