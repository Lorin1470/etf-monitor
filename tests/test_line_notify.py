import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from line.notify import LineError, deliver, message_text, push


def event(conditions, price=96.8, day="2026-12-04"):
    return {"symbol": "0050", "date": day, "price": price,
            "conditions": conditions, "evaluatedAt": "2026-12-04T14:30:00"}


class MessageTests(unittest.TestCase):
    def test_single_condition_shows_threshold(self):
        self.assertEqual(
            message_text(event(["到價"], price=98.0), target=98),
            "【測試】0050 條件提醒\n"
            "2026-12-04 收盤 98.00 元（門檻 98.00 元）\n"
            "觸發條件：到價")

    def test_two_conditions_add_daily_change(self):
        self.assertEqual(
            message_text(event(["到價", "單日跌幅"]), target=98, previous=99.1),
            "【測試】0050 條件提醒\n"
            "2026-12-04 收盤 96.80 元（門檻 98.00 元，單日 −2.32%）\n"
            "觸發條件：到價、單日跌幅")

    def test_missing_threshold_or_previous_is_omitted(self):
        self.assertEqual(
            message_text(event(["單日跌幅"]), target=None, previous=None),
            "【測試】0050 條件提醒\n"
            "2026-12-04 收盤 96.80 元\n"
            "觸發條件：單日跌幅")

    def test_conditions_follow_canonical_order(self):
        text = message_text(event(["單日跌幅", "均線", "到價"]), target=98)
        self.assertTrue(text.endswith("觸發條件：到價、均線、單日跌幅"))


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        self.directory = TemporaryDirectory()
        self.db_path = str(Path(self.directory.name) / "quotes.sqlite3")
        with closing(sqlite3.connect(self.db_path)) as db, db:
            db.executescript("""
                CREATE TABLE bars (day TEXT PRIMARY KEY, close TEXT NOT NULL, difference TEXT);
                CREATE TABLE signals (symbol TEXT NOT NULL, day TEXT NOT NULL,
                                      payload TEXT NOT NULL, PRIMARY KEY (symbol, day));
            """)

    def tearDown(self):
        self.directory.cleanup()

    def test_deliver_sends_once_then_skips(self):
        calls = []

        def sender(token, to, text, endpoint):
            calls.append((token, to, text, endpoint))
            return 200

        event = {"symbol": "0050", "date": "2026-12-04", "price": 96.8,
                 "conditions": ["到價", "單日跌幅"]}
        text = message_text(event, 98, 99.1)
        self.assertEqual(deliver(self.db_path, event, text, "t", "u",
                                 "https://example.test", sender=sender), "sent")
        self.assertEqual(deliver(self.db_path, event, text, "t", "u",
                                 "https://example.test", sender=sender), "skipped")
        self.assertEqual(deliver(self.db_path, event, text, "t", "u",
                                 "https://example.test", force=True, sender=sender), "sent")
        self.assertEqual(len(calls), 2)

    def test_failed_send_is_retried_and_not_recorded(self):
        attempts = []

        def sender(token, to, text, endpoint):
            attempts.append(text)
            raise LineError("LINE 回應 429：monthly limit")

        event = {"symbol": "0050", "date": "2026-12-04", "price": 96.8,
                 "conditions": ["到價"]}
        text = message_text(event, 98)
        with self.assertRaises(LineError):
            deliver(self.db_path, event, text, "t", "u", "https://example.test", sender=sender)
        with self.assertRaises(LineError):
            deliver(self.db_path, event, text, "t", "u", "https://example.test", sender=sender)
        self.assertEqual(len(attempts), 2)

    def test_push_rejects_text_over_limit(self):
        with self.assertRaises(LineError):
            push("token", "user", "x" * 5001)


if __name__ == "__main__":
    unittest.main()
