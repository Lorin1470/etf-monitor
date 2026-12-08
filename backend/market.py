"""證交所收盤行情與 SQLite 快取。"""
import json
import logging
import os
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

TAIPEI = ZoneInfo("Asia/Taipei")
SYMBOL = "0050"
HISTORY_LIMIT = 260
CHART_LIMIT = 60
SOURCE = "https://www.twse.com.tw/rwd/zh/afterTrading/STOCK_DAY"


@dataclass(frozen=True)
class Bar:
    day: date
    close: Decimal
    difference: Decimal | None
    open: Decimal | None = None
    high: Decimal | None = None
    low: Decimal | None = None


def candle_prices(row, columns, close):
    if columns is not None:
        try:
            open_price, high, low = (Decimal(row[index].replace(",", "")) for index in columns)
            if (all(value.is_finite() for value in (open_price, high, low))
                    and 0 < low <= min(open_price, close)
                    and max(open_price, close) <= high <= 1_000_000):
                return open_price, high, low
        except (ArithmeticError, AttributeError, IndexError):
            pass
    return None, None, None


def parse_month(payload):
    if payload.get("stat") in ("很抱歉，沒有符合條件的資料!", "很抱歉，沒有符合條件的資料！"):
        return []
    if payload.get("stat") != "OK":
        raise ValueError("證交所未提供行情")
    fields = payload["fields"]
    columns = [fields.index(name) for name in ("日期", "收盤價", "漲跌價差")]
    candle_fields = ("開盤價", "最高價", "最低價")
    candle_columns = [fields.index(name) for name in candle_fields] if all(
        name in fields for name in candle_fields
    ) else None
    bars = []
    for row in payload["data"]:
        day, close, difference = [row[index] for index in columns]
        year, month, day = map(int, day.split("/"))
        if close.strip() in ("--", "---", ""):
            continue
        price = Decimal(close.replace(",", ""))
        if not price.is_finite() or not 0 < price <= 1_000_000:
            raise ValueError("無效收盤價")
        try:
            change = Decimal(difference.replace(",", ""))
        except ArithmeticError:
            change = None
        if change is not None and not change.is_finite():
            change = None
        bars.append(Bar(date(year + 1911, month, day), price, change,
                        *candle_prices(row, candle_columns, price)))
    return bars


def fetch_month(month):
    query = urlencode({"date": month.strftime("%Y%m%d"), "stockNo": SYMBOL, "response": "json"})
    source = os.environ.get("ETF_MONITOR_TWSE_URL") or SOURCE
    request = Request(f"{source}?{query}", headers={"User-Agent": "ETF-Monitor/1.0"})
    with urlopen(request, timeout=8) as response:
        bars = parse_month(json.load(response))
    if any(bar.day.replace(day=1) != month for bar in bars):
        raise ValueError("回傳資料月份不符")
    return bars


class MarketStore:
    def __init__(self, path):
        self.path = path
        with closing(sqlite3.connect(path)) as db, db:
            # A separate table lets older releases keep writing bars after a rollback.
            db.executescript("""
                CREATE TABLE IF NOT EXISTS bars (
                    day TEXT PRIMARY KEY, close TEXT NOT NULL, difference TEXT
                );
                CREATE TABLE IF NOT EXISTS bar_ohlc (
                    day TEXT PRIMARY KEY,
                    open TEXT NOT NULL, high TEXT NOT NULL, low TEXT NOT NULL
                );
                CREATE TRIGGER IF NOT EXISTS invalidate_bar_ohlc AFTER INSERT ON bars
                BEGIN
                    DELETE FROM bar_ohlc WHERE day = NEW.day;
                END;
                CREATE TABLE IF NOT EXISTS signals (
                    symbol TEXT NOT NULL,
                    day TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    PRIMARY KEY (symbol, day)
                );
                CREATE TABLE IF NOT EXISTS shared_rules (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    payload TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS refresh (
                    month TEXT PRIMARY KEY, fetched_at TEXT NOT NULL
                );
            """)

    def save(self, month, bars, checked_at):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.executemany("INSERT OR REPLACE INTO bars VALUES (?, ?, ?)", [
                (bar.day.isoformat(), str(bar.close),
                 None if bar.difference is None else str(bar.difference)) for bar in bars
            ])
            db.executemany("INSERT OR REPLACE INTO bar_ohlc VALUES (?, ?, ?, ?)", [
                (bar.day.isoformat(), str(bar.open), str(bar.high), str(bar.low))
                for bar in bars if bar.open is not None and bar.high is not None and bar.low is not None
            ])
            db.execute("INSERT OR REPLACE INTO refresh VALUES (?, ?)",
                       (month.isoformat(), checked_at.isoformat()))

    def checked_at(self, month):
        with closing(sqlite3.connect(self.path)) as db:
            row = db.execute("SELECT fetched_at FROM refresh WHERE month = ?",
                             (month.isoformat(),)).fetchone()
        return datetime.fromisoformat(row[0]) if row else None

    def recent(self, today, limit=HISTORY_LIMIT):
        with closing(sqlite3.connect(self.path)) as db:
            rows = db.execute("""
                SELECT bars.day, bars.close, bars.difference, bar_ohlc.open, bar_ohlc.high, bar_ohlc.low
                FROM bars LEFT JOIN bar_ohlc ON bars.day = bar_ohlc.day
                WHERE bars.day <= ? ORDER BY bars.day DESC LIMIT ?
            """, (today.isoformat(), limit)).fetchall()
        return [Bar(date.fromisoformat(day), Decimal(close),
                    *(Decimal(value) if value is not None else None for value in prices))
                for day, close, *prices in reversed(rows)]

    def shared_rules(self):
        with closing(sqlite3.connect(self.path)) as db:
            row = db.execute("SELECT payload FROM shared_rules WHERE id = 1").fetchone()
        return json.loads(row[0]) if row else None

    def save_shared_rules(self, rules):
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("INSERT OR REPLACE INTO shared_rules VALUES (1, ?)",
                       (json.dumps(rules),))

    def save_signal(self, day, payload):
        with closing(sqlite3.connect(self.path)) as db, db:
            result = db.execute("INSERT OR IGNORE INTO signals VALUES (?, ?, ?)",
                                (SYMBOL, day.isoformat(), json.dumps(payload, ensure_ascii=False)))
        return result.rowcount == 1

    def signals(self):
        with closing(sqlite3.connect(self.path)) as db:
            rows = db.execute("SELECT payload FROM signals ORDER BY day").fetchall()
        return [json.loads(row[0]) for row in rows]


def fresh_source(checked, now):
    return checked is not None and timedelta(0) <= now - checked <= timedelta(minutes=70)


def same_day_close(day, now):
    return day == now.date() and now.weekday() < 5 and (now.hour, now.minute) >= (13, 30)


def refresh_loop(store, stop, fetch=fetch_month, after_refresh=None):
    while not stop.is_set():
        now = datetime.now(TAIPEI)
        month = now.date().replace(day=1)
        missing_candle_months = {
            bar.day.replace(day=1) for bar in store.recent(now.date(), CHART_LIMIT)
            if bar.open is None
        }
        for index in range(15):
            checked = store.checked_at(month)
            # 當月每 30 分鐘更新，跨月重抓上月。已封存月份缺日 K 線時一起補抓。
            valid_after = datetime.combine((month + timedelta(days=32)).replace(day=1),
                                              datetime.min.time(), TAIPEI)
            if index == 0 or not checked or checked < valid_after or month in missing_candle_months:
                try:
                    store.save(month, fetch(month), datetime.now(TAIPEI))
                except (OSError, ValueError, ArithmeticError, KeyError, TypeError, IndexError) as exc:
                    logging.warning("無法更新 %s 行情，保留先前資料：%s", month, exc)
                if stop.wait(1):
                    return
            month = (month - timedelta(days=1)).replace(day=1)
        if after_refresh is not None:
            after_refresh(datetime.now(TAIPEI))
        stop.wait(30 * 60)
