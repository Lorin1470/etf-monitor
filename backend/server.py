"""0050 收盤行情與策略 API。"""
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from threading import Event, Thread
from decimal import Decimal, InvalidOperation
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

if __package__:
    from .market import HISTORY_LIMIT, SYMBOL, TAIPEI, MarketStore, refresh_loop
    from .strategies.evaluate import comparable, evaluate
else:
    from market import HISTORY_LIMIT, SYMBOL, TAIPEI, MarketStore, refresh_loop
    from strategies.evaluate import comparable, evaluate


def options(query):
    values = {}
    for name, minimum, maximum in (
        ("target", Decimal("0.01"), Decimal("1000000")),
        ("days", Decimal(1), Decimal(HISTORY_LIMIT)),
        ("below", Decimal(0), Decimal(100)),
        ("drop", Decimal("0.01"), Decimal(100)),
    ):
        supplied = query.get(name)
        if supplied is None:
            continue
        if len(supplied) != 1:
            raise ValueError
        value = Decimal(supplied[0])
        if not value.is_finite() or not minimum <= value <= maximum:
            raise ValueError
        if name == "days" and value != int(value):
            raise ValueError
        values[name] = int(value) if name == "days" else value
    if "below" in values and "days" not in values:
        raise ValueError
    return values


class MonitorServer(ThreadingHTTPServer):
    def __init__(self, address, store):
        super().__init__(address, QuoteHandler)
        self.store = store


class QuoteHandler(BaseHTTPRequestHandler):
    def reply(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Vary", "Origin")
        self.send_header("Cache-Control", "no-store")
        origin = self.headers.get("Origin")
        if origin in ("http://localhost:8080", "http://127.0.0.1:8080"):
            self.send_header("Access-Control-Allow-Origin", origin)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlsplit(self.path)
        try:
            query = parse_qs(url.query, keep_blank_values=True, max_num_fields=20)
        except ValueError:
            self.reply(400, {"error": "查詢參數過多"})
            return
        if url.path == "/api/market":
            self.market(query)
            return
        if url.path != "/api/demo/quote":
            self.reply(404, {"error": "找不到資源"})
            return
        values = query.get("price", [])
        try:
            price = Decimal(values[0]) if len(values) == 1 else Decimal("NaN")
            if not price.is_finite() or not 90 <= price <= 110 or price * 10 != int(price * 10):
                raise ValueError
        except (ValueError, InvalidOperation):
            self.reply(400, {"error": "模擬價格須介於 90 至 110 元，最小單位為 0.1 元"})
            return
        previous = Decimal("100")
        target = Decimal("98")
        self.reply(200, {"price": float(price), "previous": float(previous),
                         "changePercent": float((price - previous) / previous * 100),
                         "target": float(target), "triggered": price <= target})


    def market(self, query):
        try:
            rules = options(query)
        except (ValueError, InvalidOperation):
            self.reply(400, {"error": "請檢查策略門檻、均線天數和百分比"})
            return
        now = datetime.now(TAIPEI)
        today = now.date()
        store = self.server.store
        bars = store.recent(today)
        if not bars:
            self.reply(503, {"error": "證交所行情尚未載入，請稍後重試"})
            return
        current = bars[-1]
        checked = store.checked_at(today.replace(day=1))
        fresh = checked is not None and timedelta(0) <= now - checked <= timedelta(minutes=70)
        same_day = current.day == today and now.weekday() < 5 and (now.hour, now.minute) >= (13, 30)
        valid_basis = len(bars) >= 2 and comparable(bars[-2], current)
        change = None
        if valid_basis:
            change = float((current.close - bars[-2].close) / bars[-2].close * 100)
        self.reply(200, {
            "symbol": SYMBOL,
            "price": float(current.close),
            "changePercent": change,
            "date": current.day.isoformat(),
            "checkedAt": checked.isoformat() if checked else None,
            "sourceAvailable": fresh,
            "eligibleForNotification": bool(fresh and same_day and valid_basis),
            "history": [{"date": bar.day.isoformat(), "close": float(bar.close)} for bar in bars],
            "strategies": evaluate(bars, **rules),
        })


if __name__ == "__main__":
    database = Path(os.environ.get("ETF_MONITOR_DB", "etf-monitor.sqlite3"))
    store = MarketStore(database)
    stop = Event()
    with MonitorServer(("127.0.0.1", 8000), store) as server:
        updater = Thread(target=refresh_loop, args=(store, stop), daemon=True)
        updater.start()
        try:
            server.serve_forever()
        finally:
            stop.set()
