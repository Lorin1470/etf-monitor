import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from backend.market import MarketStore, Bar
from backend.server import MonitorServer
from backend.strategies.evaluate import evaluate
from datetime import date
from decimal import Decimal


class PublicRulesTests(unittest.TestCase):
    def test_public_save_validates_and_persists_including_empty_override(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / 'market.sqlite3'
            with MonitorServer(('127.0.0.1', 0), MarketStore(path)) as server:
                thread = Thread(target=server.serve_forever)
                thread.start()
                url = f'http://127.0.0.1:{server.server_port}/api/market'
                try:
                    def save(payload):
                        with urlopen(Request(url, data=json.dumps(payload).encode(),
                                             headers={'Content-Type': 'application/json'}), timeout=3) as response:
                            return json.load(response)
                    self.assertEqual(save({'target': 90, 'sell': 95})['rules'],
                                     {'target': '90', 'sell': '95'})
                    with self.assertRaises(HTTPError) as exc:
                        save({'sell': -1})
                    self.assertEqual(exc.exception.code, 400)
                    self.assertEqual(MarketStore(path).shared_rules(), {'target': '90', 'sell': '95'})
                    self.assertEqual(save({})['rules'], {})
                    with urlopen(url + '?config=1', timeout=3) as response:
                        self.assertEqual(json.load(response)['rules'], {})
                finally:
                    server.shutdown()
                    thread.join()

    def test_sell_includes_equality_and_respects_bad_price_basis(self):
        first = Bar(date(2026, 12, 7), Decimal(90), None)
        second = Bar(date(2026, 12, 8), Decimal(95), Decimal(5))
        self.assertTrue(evaluate([first, second], sell=Decimal(95))[0]['matched'])
        self.assertFalse(evaluate([first, second], sell=Decimal(96))[0]['matched'])
        abnormal = Bar(second.day, second.close, None)
        self.assertIsNone(evaluate([first, abnormal], sell=Decimal(95))[0]['matched'])
