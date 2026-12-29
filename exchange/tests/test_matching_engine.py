from pathlib import Path
import random
import pytest
from exchange.models import Order, OrderStatus, OrderType, Side
from exchange.matching_engine import MatchingEngine, ExchangeEngine
from exchange.text_compat import run_text_lines
from exchange.server import create_server
from exchange.simulator import run_session

GUIDE = Path(__file__).resolve().parent.parent / "Guide02"


def test_guide02_main():
    assert run_text_lines((GUIDE / "orders.txt").read_text().splitlines()) == \
           (GUIDE / "expected.txt").read_text().splitlines()


@pytest.mark.parametrize("case", ["empty", "no_cross", "fifo", "levels", "cancel", "sweep", "my_test"])
def test_guide02_case_folders(case):
    folder = GUIDE / "tests" / case
    assert run_text_lines((folder / "orders.txt").read_text().splitlines()) == \
           (folder / "expected.txt").read_text().splitlines()


def test_empty_market_expires():
    eng = MatchingEngine()
    m = Order("M1", Side.BUY, OrderType.MARKET, 0, 5)
    assert eng.submit_order(m) == []
    assert m.status == OrderStatus.EXPIRED
    assert eng.book.best_bid() is None and eng.book.best_ask() is None


def test_no_cross_rests():
    eng = MatchingEngine()
    ask = Order("A", Side.SELL, OrderType.LIMIT, 103, 5)
    bid = Order("B", Side.BUY, OrderType.LIMIT, 102, 2)
    eng.submit_order(ask); eng.submit_order(bid)
    assert eng.book.best_ask() == 103 and eng.book.best_bid() == 102
    eng.book.assert_invariants()


def test_resting_price_and_fifo():
    eng = MatchingEngine()
    s1 = Order("S1", Side.SELL, OrderType.LIMIT, 100, 3)
    s2 = Order("S2", Side.SELL, OrderType.LIMIT, 100, 5)
    eng.submit_order(s1); eng.submit_order(s2)
    b1 = Order("B1", Side.BUY, OrderType.LIMIT, 105, 5)
    trades = eng.submit_order(b1)
    assert [(t.sell_order_id, t.price, t.quantity) for t in trades] == [("S1", 100, 3), ("S2", 100, 2)]
    assert s1.status == OrderStatus.FILLED and s2.remaining_qty == 3


def test_sweep_and_market_expire():
    eng = MatchingEngine()
    eng.submit_order(Order("S1", Side.SELL, OrderType.LIMIT, 100, 2))
    eng.submit_order(Order("S2", Side.SELL, OrderType.LIMIT, 102, 3))
    m = Order("M1", Side.BUY, OrderType.MARKET, 0, 7)
    trades = eng.submit_order(m)
    assert [(t.price, t.quantity) for t in trades] == [(100, 2), (102, 3)]
    assert m.status == OrderStatus.EXPIRED and m.remaining_qty == 2


def test_cancel_and_duplicate_ids():
    eng = MatchingEngine()
    eng.submit_order(Order("O1", Side.SELL, OrderType.LIMIT, 100, 5))
    assert eng.cancel_order("O1") is True
    assert eng.cancel_order("O1") is False
    dup = Order("O1", Side.BUY, OrderType.LIMIT, 90, 2)
    eng.submit_order(dup)
    assert dup.status == OrderStatus.REJECTED


def test_invalid_orders_rejected():
    eng = MatchingEngine()
    b1 = Order("B1", Side.BUY, OrderType.LIMIT, 100, 0)
    b2 = Order("B2", Side.BUY, OrderType.LIMIT, -5, 2)
    eng.submit_order(b1); eng.submit_order(b2)
    assert b1.status == OrderStatus.REJECTED and b2.status == OrderStatus.REJECTED


def test_exchange_engine_json_flow():
    ex = ExchangeEngine(default_symbol="TCS")
    res1 = ex.process_message({"type": "new_order", "order_id": "S1", "side": "SELL",
                               "order_type": "LIMIT", "price": 100, "quantity": 5})
    assert any(r["type"] == "book_update" and r["best_ask"] == 100 for r in res1)
    res2 = ex.process_message({"type": "new_order", "order_id": "B1", "side": "BUY",
                               "order_type": "LIMIT", "price": 105, "quantity": 3})
    assert any(r["type"] == "fill" and r["price"] == 100 for r in res2)
    res3 = ex.process_message({"type": "cancel", "order_id": "S1", "symbol": "TCS"})
    assert res3[0]["status"] == "CANCELLED"


def test_exchange_engine_malformed_rejected():
    ex = ExchangeEngine()
    r = ex.process_message({"type": "new_order", "order_id": "B1", "side": "BUY",
                            "order_type": "LIMIT", "price": "bad", "quantity": 1})
    assert r[0]["status"] == "REJECTED"
    assert ex.process_message({"type": "bogus"})[0]["type"] == "error"


def test_multi_symbol_isolated():
    ex = ExchangeEngine(default_symbol="TCS")
    ex.process_message({"type": "new_order", "symbol": "TCS", "order_id": "A1",
                        "side": "SELL", "order_type": "LIMIT", "price": 100, "quantity": 5})
    ex.process_message({"type": "new_order", "symbol": "INFY", "order_id": "A1",
                        "side": "SELL", "order_type": "LIMIT", "price": 200, "quantity": 5})
    snaps = ex.snapshot_all()
    assert snaps["TCS"]["best_ask"] == 100 and snaps["INFY"]["best_ask"] == 200


def test_determinism_random_replay():
    rng = random.Random(42)
    msgs = []
    oid = 0
    for _ in range(200):
        oid += 1
        if rng.choice([True, False]):
            msgs.append({"type": "cancel", "order_id": f"O{rng.randint(1, oid)}"})
        else:
            msgs.append({"type": "new_order", "order_id": f"O{oid}",
                         "side": rng.choice(["BUY", "SELL"]),
                         "order_type": rng.choice(["LIMIT", "MARKET"]),
                         "price": rng.randint(90, 110), "quantity": rng.randint(1, 10)})
    def run_once():
        ex = ExchangeEngine(default_symbol="STK")
        return [r for m in msgs for r in ex.process_message(m)]
    assert run_once() == run_once()


def test_tcp_server_smoke():
    import json, socket, threading
    srv = create_server("127.0.0.1", 0)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=3) as sock:
            f = sock.makefile("rwb")
            f.write((json.dumps({"type": "new_order", "order_id": "T1", "side": "SELL",
                                 "order_type": "LIMIT", "price": 100, "quantity": 2}) + "\n").encode())
            f.flush()
            lines = [json.loads(f.readline().decode()) for _ in range(2)]
            assert {"ack", "book_update"} <= {m["type"] for m in lines}
    finally:
        srv.shutdown(); srv.server_close()


def test_simulator_step_cap():
    class Bot:
        def __init__(self): self.n = 0
        def generate_messages(self, step, snapshots):
            out = []
            for _ in range(8):
                self.n += 1
                out.append({"type": "new_order", "order_id": f"B{self.n}",
                            "side": "BUY" if self.n % 2 else "SELL", "order_type": "LIMIT",
                            "price": 100 + (self.n % 5), "quantity": 1})
            return out
    ex = ExchangeEngine(default_symbol="SIM")
    assert len(run_session(ex, [Bot()], steps=20, max_messages_per_step=5)) == 100
