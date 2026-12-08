"""以 LINE Messaging API 發送後端條件事件（signals）的通知。

憑證只從環境變數讀取，不寫入檔案或版控：
    LINE_CHANNEL_ACCESS_TOKEN  Messaging API 頻道的 Channel access token
    LINE_TO                    收件人的 user ID（測試時只填自己）

其他可選環境變數：
    ETF_MONITOR_DB      SQLite 路徑，預設 etf-monitor.sqlite3
    ETF_MONITOR_RULES   背景規則 JSON，用來取得到價門檻
    LINE_API_ENDPOINT   覆寫推播端點，預設 LINE 官方 push API
"""
import argparse
import json
import os
import sqlite3
import sys
from contextlib import closing
from datetime import datetime
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

DEFAULT_ENDPOINT = "https://api.line.me/v2/bot/message/push"
PREFIX = "【測試】"
ORDER = ("到價", "賣出到價", "均線", "單日跌幅")
TEXT_LIMIT = 5000
TIMEOUT = 8


class LineError(Exception):
    """LINE 推播失敗。"""


def message_text(event, target=None, previous=None):
    """依事件內容組成三行通知：標的、日期與價格、觸發條件。"""
    symbol = event.get("symbol") or ""
    day = event.get("date") or ""
    price = float(event.get("price"))
    conditions = [name for name in ORDER if name in (event.get("conditions") or [])]

    facts = []
    thresholds = event.get("thresholds")
    if thresholds is not None:
        target = thresholds.get("target") if "到價" in conditions else None
    if target is not None:
        facts.append(f"門檻 {float(target):.2f} 元")
    if thresholds and "賣出到價" in conditions and "sell" in thresholds:
        facts.append(f"賣出門檻 {float(thresholds['sell']):.2f} 元")
    if "單日跌幅" in conditions and previous:
        change = (price - float(previous)) / float(previous) * 100
        facts.append(f"單日 {change:.2f}%".replace("-", "−"))
    price_line = f"{day} 收盤 {price:.2f} 元"
    if facts:
        price_line += "（" + "，".join(facts) + "）"

    return "\n".join([f"{PREFIX}{symbol} 條件提醒", price_line,
                      "觸發條件：" + "、".join(conditions)])


def load_target(path):
    """從背景規則檔取出到價門檻；沒有規則或未設定時回傳 None。"""
    if not path:
        return None
    try:
        with open(path, encoding="utf-8") as handle:
            rules = json.load(handle)
        value = rules.get("target")
        return None if value is None else float(value)
    except (OSError, ValueError, TypeError, AttributeError):
        return None


def read_events(db_path, day=None):
    """讀取 signals 事件，較舊的排在前面。"""
    query = "SELECT symbol, day, payload FROM signals"
    params = ()
    if day:
        query += " WHERE day = ?"
        params = (day,)
    with closing(sqlite3.connect(db_path)) as db:
        rows = db.execute(query + " ORDER BY day", params).fetchall()
    events = []
    for symbol, event_day, payload in rows:
        event = json.loads(payload)
        event.setdefault("symbol", symbol)
        event.setdefault("date", event_day)
        events.append(event)
    return events


def previous_close(db_path, day):
    """同一標的在前一個交易日的收盤價；沒有資料時回傳 None。"""
    with closing(sqlite3.connect(db_path)) as db:
        row = db.execute("SELECT close FROM bars WHERE day < ? ORDER BY day DESC LIMIT 1",
                         (day,)).fetchone()
    return None if row is None else float(row[0])


def ensure_deliveries(db_path):
    with closing(sqlite3.connect(db_path)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS line_deliveries (
                          symbol TEXT NOT NULL,
                          day TEXT NOT NULL,
                          sent_at TEXT NOT NULL,
                          PRIMARY KEY (symbol, day)
                      )""")


def already_sent(db_path, event):
    ensure_deliveries(db_path)
    with closing(sqlite3.connect(db_path)) as db:
        row = db.execute("SELECT 1 FROM line_deliveries WHERE symbol = ? AND day = ?",
                         (event.get("symbol"), event.get("date"))).fetchone()
    return row is not None


def mark_sent(db_path, event):
    ensure_deliveries(db_path)
    with closing(sqlite3.connect(db_path)) as db, db:
        db.execute("INSERT OR REPLACE INTO line_deliveries VALUES (?, ?, ?)",
                   (event.get("symbol"), event.get("date"), datetime.now().isoformat(timespec="seconds")))


def push(token, to, text, endpoint=DEFAULT_ENDPOINT):
    """呼叫 LINE push API，成功時回傳 HTTP 狀態碼。"""
    if len(text) > TEXT_LIMIT:
        raise LineError(f"訊息長度 {len(text)} 超過 {TEXT_LIMIT} 字元上限")
    body = json.dumps({"to": to, "messages": [{"type": "text", "text": text}]},
                      ensure_ascii=False).encode("utf-8")
    request = Request(endpoint, data=body, method="POST", headers={
        "Content-Type": "application/json; charset=utf-8",
        "Authorization": f"Bearer {token}",
    })
    try:
        with urlopen(request, timeout=TIMEOUT) as response:
            return response.status
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace").strip()[:300]
        raise LineError(f"LINE 回應 {exc.code}：{detail}") from exc
    except (URLError, OSError) as exc:
        raise LineError(f"無法連線 LINE：{exc}") from exc


def deliver(db_path, event, text, token, to, endpoint=DEFAULT_ENDPOINT,
            force=False, sender=push):
    """未發送過才送出，成功後寫入發送紀錄。回傳 sent 或 skipped。"""
    if not force and already_sent(db_path, event):
        return "skipped"
    sender(token, to, text, endpoint)
    mark_sent(db_path, event)
    return "sent"


def main(argv=None):
    parser = argparse.ArgumentParser(description="把 signals 事件以 LINE 訊息送到手機")
    parser.add_argument("--dry-run", action="store_true", help="只印出訊息，不呼叫 LINE")
    parser.add_argument("--date", help="只處理指定交易日，格式 YYYY-MM-DD")
    parser.add_argument("--force", action="store_true", help="忽略發送紀錄重送同日事件")
    parser.add_argument("--db", default=os.environ.get("ETF_MONITOR_DB", "etf-monitor.sqlite3"),
                        help="SQLite 路徑，預設讀 ETF_MONITOR_DB")
    parser.add_argument("--rules", default=os.environ.get("ETF_MONITOR_RULES"),
                        help="背景規則 JSON，預設讀 ETF_MONITOR_RULES")
    args = parser.parse_args(argv)

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")

    try:
        events = read_events(args.db, args.date)
    except sqlite3.Error as exc:
        print(f"讀不到事件：{exc}", file=sys.stderr)
        return 2
    if not events:
        print("沒有符合條件的待發送事件。")
        return 0

    token = os.environ.get("LINE_CHANNEL_ACCESS_TOKEN")
    to = os.environ.get("LINE_TO")
    endpoint = os.environ.get("LINE_API_ENDPOINT") or DEFAULT_ENDPOINT
    if not args.dry_run and not (token and to):
        print("缺少 LINE_CHANNEL_ACCESS_TOKEN 或 LINE_TO 環境變數，未發送。", file=sys.stderr)
        return 2

    target = load_target(args.rules)
    failed = 0
    for event in events:
        try:
            text = message_text(event, target, previous_close(args.db, event.get("date")))
        except (TypeError, ValueError):
            print(f"略過格式不完整的事件：{event}", file=sys.stderr)
            failed += 1
            continue
        print(text)
        if args.dry_run:
            print("（乾跑，未呼叫 LINE）\n")
            continue
        try:
            result = deliver(args.db, event, text, token, to, endpoint, args.force)
        except LineError as exc:
            print(f"發送失敗：{exc}\n", file=sys.stderr)
            failed += 1
            continue
        print("已發送。\n" if result == "sent" else "先前已發送，略過。\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
