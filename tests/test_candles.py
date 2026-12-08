import json
import sqlite3
import unittest
from contextlib import closing
from datetime import date, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event, Thread
from urllib.request import urlopen

from backend.market import MarketStore, TAIPEI, parse_month, refresh_loop
from backend.server import MonitorServer


class CandlestickTests(unittest.TestCase):
    def test_backfills_finalized_month_in_existing_database(self):
        today = datetime.now(TAIPEI).date()
        current_month = today.replace(day=1)
        previous_day = date.fromordinal(current_month.toordinal() - 1)
        previous_month = previous_day.replace(day=1)
        checked_at = datetime.now(TAIPEI)
        roc_date = f"{previous_day.year - 1911}/{previous_day:%m/%d}"
        bars = parse_month({
            "stat": "OK",
            "fields": ["日期", "開盤價", "最高價", "最低價", "收盤價", "漲跌價差"],
            "data": [[roc_date, "98", "102", "97", "100", "+2"]],
        })
        fetched = []

        def fetch(month):
            fetched.append(month)
            return bars if month == previous_month else []

        class OneRefresh(Event):
            def wait(self, timeout=None):
                return self.is_set()

        with TemporaryDirectory() as directory:
            path = Path(directory) / "market.sqlite3"
            with closing(sqlite3.connect(path)) as db, db:
                db.execute("CREATE TABLE bars (day TEXT PRIMARY KEY, close TEXT NOT NULL, difference TEXT)")
                db.execute("INSERT INTO bars VALUES (?, ?, ?)", (previous_day.isoformat(), "100", "2"))
                db.execute("CREATE TABLE refresh (month TEXT PRIMARY KEY, fetched_at TEXT NOT NULL)")
                db.execute("INSERT INTO refresh VALUES (?, ?)", (previous_month.isoformat(), checked_at.isoformat()))
            store = MarketStore(path)
            with MonitorServer(("127.0.0.1", 0), store) as server:
                thread = Thread(target=server.serve_forever)
                thread.start()
                url = f"http://127.0.0.1:{server.server_port}/api/market"
                try:
                    with urlopen(url, timeout=3) as response:
                        self.assertEqual(json.load(response)["history"][-1],
                                         {"date": previous_day.isoformat(), "close": 100})
                    refresh = OneRefresh()
                    refresh_loop(store, refresh, fetch, lambda _now: refresh.set())
                    self.assertIn(previous_month, fetched)
                    with urlopen(url, timeout=3) as response:
                        self.assertEqual(json.load(response)["history"][-1],
                                         {"date": previous_day.isoformat(), "close": 100,
                                          "open": 98, "high": 102, "low": 97})
                    with closing(sqlite3.connect(path)) as db, db:
                        db.execute("INSERT OR REPLACE INTO bars VALUES (?, ?, ?)",
                                   (previous_day.isoformat(), "101", "3"))
                    with urlopen(url, timeout=3) as response:
                        self.assertEqual(json.load(response)["history"][-1],
                                         {"date": previous_day.isoformat(), "close": 101})
                finally:
                    server.shutdown()
                    thread.join()
