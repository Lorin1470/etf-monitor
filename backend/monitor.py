"""組員 A 管理的背景規則與組員 C 可讀取的條件事件。"""
import json
import logging
import sqlite3
from decimal import Decimal, InvalidOperation

if __package__:
    from .market import HISTORY_LIMIT, SYMBOL, fresh_source, same_day_close
    from .strategies.evaluate import comparable, evaluate
else:
    from market import HISTORY_LIMIT, SYMBOL, fresh_source, same_day_close
    from strategies.evaluate import comparable, evaluate


def options(query):
    values = {}
    for name, minimum, maximum in (
        ("target", Decimal("0.01"), Decimal("1000000")),
        ("sell", Decimal("0.01"), Decimal("1000000")),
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


def parse_rules(payload):
    if not isinstance(payload, dict):
        raise ValueError("規則設定必須為 JSON 物件")
    known = {"target", "sell", "days", "below", "drop"}
    if any(key not in known or type(value) not in (int, float, Decimal, str)
           for key, value in payload.items()):
        raise ValueError("不支援的規則欄位或值")
    try:
        return options({key: [str(value)] for key, value in payload.items()})
    except (ValueError, InvalidOperation) as exc:
        raise ValueError("請檢查規則門檻及均線天數") from exc


def record_signal(store, rules, now):
    today = now.date()
    checked = store.checked_at(today.replace(day=1))
    if not rules or not fresh_source(checked, now):
        return False
    bars = store.recent(today)
    if len(bars) < 2 or not same_day_close(bars[-1].day, now) or not comparable(bars[-2], bars[-1]):
        return False
    matched = [result["name"] for result in evaluate(bars, **rules) if result["matched"] is True]
    if not matched:
        return False
    return store.save_signal(today, {"symbol": SYMBOL, "date": today.isoformat(),
                                      "price": float(bars[-1].close), "conditions": matched,
                                      "thresholds": {key: float(rules[key]) for key in ("target", "sell")
                                                     if key in rules},
                                      "evaluatedAt": now.isoformat()})


def current_rules(store, rules_file):
    saved = store.shared_rules()
    if saved is not None:
        return parse_rules(saved)
    if rules_file is None:
        return {}
    return parse_rules(json.loads(rules_file.read_text(), parse_float=Decimal))


def check_rules(store, rules_file, now):
    try:
        rules = current_rules(store, rules_file)
        if record_signal(store, rules, now):
            logging.info("已記錄 %s 的條件事件", now.date())
    except (OSError, ValueError, sqlite3.Error) as exc:
        logging.warning("本輪未記錄背景條件事件：%s", exc)
