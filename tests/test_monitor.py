import unittest
from datetime import date
from decimal import Decimal

from backend.market import Bar, parse_month
from backend.strategies.evaluate import evaluate


def sample(price, difference, day):
    return Bar(date(2026, 12, day), Decimal(price), Decimal(difference))


class MonitorTests(unittest.TestCase):
    def test_boundaries_and_disabled_strategies(self):
        bars = [sample("100", "0", 1), sample("98", "-2", 2)]
        result = evaluate(bars, target=Decimal("98"), days=2,
                          below=Decimal("1"), drop=Decimal("2"))
        self.assertEqual([item["matched"] for item in result], [True, True, True])
        self.assertEqual(evaluate(bars), [])

    def test_average_needs_enough_comparable_days(self):
        bars = [sample("200", "0", 1), sample("50", "0", 2), sample("49", "-1", 3)]
        self.assertIsNone(evaluate(bars, days=3)[0]["matched"])
        self.assertIsNotNone(evaluate(bars, days=2)[0]["matched"])

    def test_reference_change_blocks_strategies(self):
        bars = [sample("100", "0", 1), sample("95", "0", 2)]
        result = evaluate(bars, target=Decimal("98"), drop=Decimal("2"))
        self.assertTrue(all(item["matched"] is None for item in result))

    def test_month_parses_roc_dates_and_rejects_bad_values(self):
        fields = ["日期", "收盤價", "漲跌價差"]
        result = parse_month({"stat": "OK", "fields": fields,
                              "data": [["115/12/04", "96.40", "-2.80"]]})
        self.assertEqual(result, [sample("96.40", "-2.80", 4)])
        with self.assertRaises(ValueError):
            parse_month({"stat": "OK", "fields": fields,
                         "data": [["115/12/04", "NaN", "-2.80"]]})


class ScheduledMonitorTests(unittest.TestCase):
    def test_fresh_close_creates_one_combined_record(self):
        from datetime import datetime, timedelta
        from pathlib import Path
        from tempfile import TemporaryDirectory

        from backend.market import MarketStore, TAIPEI
        from backend.monitor import record_signal

        now = datetime(2026, 12, 2, 15, tzinfo=TAIPEI)
        rules = {"target": Decimal("98"), "days": 2, "drop": Decimal("2")}
        bars = [sample("100", "0", 1), sample("98", "-2", 2)]
        with TemporaryDirectory() as directory:
            store = MarketStore(Path(directory) / "quotes.sqlite3")
            month = now.date().replace(day=1)
            store.save(month, bars, now - timedelta(hours=2))
            self.assertFalse(record_signal(store, rules, now))
            store.save(month, bars, now)
            self.assertTrue(record_signal(store, rules, now))
            self.assertFalse(record_signal(store, rules, now))
            self.assertFalse(record_signal(store, rules, now + timedelta(days=1)))
            events = store.signals()
            self.assertEqual(len(events), 1)
            self.assertEqual(events[0]["conditions"], ["到價", "均線", "單日跌幅"])

    def test_rejects_invalid_operator_rules(self):
        from backend.monitor import parse_rules
        self.assertEqual(parse_rules({"days": 20, "below": 1}), {"days": 20, "below": Decimal(1)})
        for input_rules in ({"days": 0}, {"target": None}, {"drop": True}, {"below": 2}, {"typo": 1}):
            with self.subTest(input_rules=input_rules), self.assertRaises(ValueError):
                parse_rules(input_rules)


if __name__ == "__main__":
    unittest.main()
