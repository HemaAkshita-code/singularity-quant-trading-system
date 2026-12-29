from __future__ import annotations
import argparse
import json
import socketserver
import threading
from typing import Optional
from .matching_engine import ExchangeEngine


class ExchangeTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, server_address, exchange: Optional[ExchangeEngine] = None):
        self.exchange = exchange or ExchangeEngine()
        self.lock = threading.Lock()
        super().__init__(server_address, ExchangeRequestHandler)


class ExchangeRequestHandler(socketserver.StreamRequestHandler):
    def handle(self) -> None:
        while True:
            raw = self.rfile.readline()
            if not raw:
                break
            line = raw.decode("utf-8", errors="replace").strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
                if not isinstance(msg, dict):
                    raise ValueError("message must be a JSON object")
            except Exception as e:
                responses = [{"type": "error", "message": f"invalid JSON: {e}"}]
            else:
                with self.server.lock:
                    try:
                        responses = self.server.exchange.process_message(msg)
                    except Exception as e:
                        responses = [{"type": "error", "message": f"internal error: {e}"}]
            for resp in responses:
                encoded = json.dumps(resp, separators=(",", ":"), sort_keys=True)
                self.wfile.write((encoded + "\n").encode("utf-8"))
            self.wfile.flush()


def create_server(host: str = "127.0.0.1", port: int = 0,
                  exchange: Optional[ExchangeEngine] = None) -> ExchangeTCPServer:
    return ExchangeTCPServer((host, port), exchange=exchange)


def main() -> None:
    parser = argparse.ArgumentParser(description="Singularity Exchange TCP Server")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=9000)
    parser.add_argument("--symbol", default="DEFAULT")
    args = parser.parse_args()
    exchange = ExchangeEngine(default_symbol=args.symbol)
    srv = create_server(args.host, args.port, exchange=exchange)
    print(f"Exchange listening on {args.host}:{srv.server_address[1]}")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.shutdown()
        srv.server_close()


if __name__ == "__main__":
    main()
