"""0050 收盤行情與策略 API。"""
import json
import os
import sqlite3
from datetime import datetime
from pathlib import Path
from threading import Event, Thread
from decimal import Decimal, InvalidOperation
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

if __package__:
    from .market import SYMBOL, TAIPEI, MarketStore, fresh_source, refresh_loop, same_day_close
    from .monitor import check_rules, current_rules, options, parse_rules
    from .strategies.evaluate import comparable, evaluate
else:
    from market import SYMBOL, TAIPEI, MarketStore, fresh_source, refresh_loop, same_day_close
    from monitor import check_rules, current_rules, options, parse_rules
    from strategies.evaluate import comparable, evaluate


LOCAL_ORIGINS = {"http://localhost:8080", "http://127.0.0.1:8080"}


def history_entry(bar):
    entry = {"date": bar.day.isoformat(), "close": float(bar.close)}
    if bar.open is not None:
        entry.update(open=float(bar.open), high=float(bar.high), low=float(bar.low))
    return entry


class MonitorServer(ThreadingHTTPServer):
    def __init__(self, address, store, rules_file=None):
        super().__init__(address, QuoteHandler)
        self.store = store
        self.rules_file = rules_file


class QuoteHandler(BaseHTTPRequestHandler):
    def reply(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Vary", "Origin")
        self.send_header("Cache-Control", "no-store")
        origin = self.headers.get("Origin")
        if origin in LOCAL_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        origin = self.headers.get("Origin")
        if self.path != "/api/market" or origin not in LOCAL_ORIGINS:
            self.reply(403, {"error": "不支援的來源"})
            return
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", origin)
        self.send_header("Access-Control-Allow-Methods", "GET, POST")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Vary", "Origin")
        self.end_headers()

    def do_POST(self):
        if self.path != "/api/market":
            self.reply(404, {"error": "找不到資源"})
            return
        if self.headers.get_content_type() != "application/json":
            self.reply(415, {"error": "請使用 JSON"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 2048:
                raise ValueError
            payload = json.loads(self.rfile.read(length), parse_float=Decimal)
            rules = {key: str(value) for key, value in parse_rules(payload).items()}
        except (ValueError, ArithmeticError):
            self.reply(400, {"error": "請檢查策略門檻、均線天數和百分比"})
            return
        try:
            self.server.store.save_shared_rules(rules)
        except sqlite3.Error:
            self.reply(503, {"error": "目前無法儲存規則"})
            return
        self.reply(200, {"rules": rules})

    def do_GET(self):
        url = urlsplit(self.path)
        try:
            query = parse_qs(url.query, keep_blank_values=True, max_num_fields=20)
        except ValueError:
            self.reply(400, {"error": "查詢參數過多"})
            return
        if url.path == "/api/market":
            if query.get("config") == ["1"]:
                try:
                    rules = current_rules(self.server.store, self.server.rules_file)
                    self.reply(200, {"rules": {key: str(value) for key, value in rules.items()}})
                except (OSError, ValueError, sqlite3.Error):
                    self.reply(503, {"error": "目前無法讀取規則"})
                return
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
            rules = (current_rules(self.server.store, self.server.rules_file)
                     if query.get("shared") == ["1"] else options(query))
        except (ValueError, InvalidOperation):
            self.reply(400, {"error": "請檢查策略門檻、均線天數和百分比"})
            return
        except (OSError, sqlite3.Error):
            self.reply(503, {"error": "目前無法讀取規則"})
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
        fresh = fresh_source(checked, now)
        same_day = same_day_close(current.day, now)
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
            "history": [history_entry(bar) for bar in bars],
            "strategies": evaluate(bars, **rules),
        })


if __name__ == "__main__":
    database = Path(os.environ.get("ETF_MONITOR_DB", "etf-monitor.sqlite3"))
    store = MarketStore(database)
    stop = Event()
    rules_path = os.environ.get("ETF_MONITOR_RULES")
    rules_file = Path(rules_path) if rules_path else None

    def after_refresh(now):
        check_rules(store, rules_file, now)

    with MonitorServer(("127.0.0.1", 8000), store, rules_file) as server:
        updater = Thread(target=refresh_loop, args=(store, stop), kwargs={"after_refresh": after_refresh}, daemon=True)
        updater.start()
        try:
            server.serve_forever()
        finally:
            stop.set()
