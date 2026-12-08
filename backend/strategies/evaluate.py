"""以日收盤價計算到價、均線與單日跌幅。"""
from decimal import Decimal


def comparable(before, after):
    if after.difference is None:
        return False
    delta = after.close - before.close
    return abs(delta - after.difference) <= Decimal("0.02") and abs(delta) <= before.close * Decimal("0.11")


def evaluate(bars, target=None, days=None, below=Decimal(0), drop=None, blocked=None, sell=None):
    results = []
    if not blocked and len(bars) < 2:
        blocked = "收盤資料不足"
    if not blocked and not comparable(bars[-2], bars[-1]):
        blocked = "最新資料可能涉及除息、分割或價格基準變動"

    def add(name, matched=None, reference=None, reason=None):
        results.append({"name": name, "matched": matched, "reference": reference,
                        "reason": blocked or reason})

    if blocked:
        for name, enabled in (("到價", target), ("賣出到價", sell), ("均線", days), ("單日跌幅", drop)):
            if enabled is not None:
                add(name)
        return results

    price = bars[-1].close
    if target is not None:
        add("到價", price <= target, float(target))
    if sell is not None:
        add("賣出到價", price >= sell, float(sell))
    if days is not None:
        window = bars[-days:]
        if len(window) < days:
            add("均線", reason=f"需要 {days} 個交易日的資料")
        elif not all(comparable(a, b) for a, b in zip(window, window[1:])):
            add("均線", reason="均線區間內有價格基準變動")
        else:
            average = sum(bar.close for bar in window) / days
            add("均線", price <= average * (1 - below / 100), float(average))
    if drop is not None:
        previous = bars[-2].close
        add("單日跌幅", (previous - price) / previous * 100 >= drop, float(previous))
    return results
