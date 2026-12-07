"""以本機 HTTP 端點驗證完整 LINE CLI 流程，不連線 LINE、不發送真實訊息。"""
from contextlib import redirect_stdout, redirect_stderr
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import io
import json
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from threading import Thread
import unittest
from unittest.mock import patch

from line.notify import main


class TransportTests(unittest.TestCase):
    def test_cli_http_payload_deduplication_and_failed_retry(self):
        calls = []
        status = [200]

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                calls.append((self.path, self.headers['Authorization'],
                              json.loads(self.rfile.read(int(self.headers['Content-Length'])))))
                self.send_response(status[0])
                self.end_headers()
                self.wfile.write(b'{"message":"test response"}')

            def log_message(self, *args):
                pass

        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        thread = Thread(target=server.serve_forever, kwargs={'poll_interval': 0.05}, daemon=True)
        thread.start()
        try:
            with TemporaryDirectory() as directory:
                db_path = str(Path(directory) / 'market.sqlite3')
                event = {'symbol': '0050', 'date': '2026-12-07', 'price': 98,
                         'conditions': ['到價']}
                with sqlite3.connect(db_path) as db:
                    db.executescript('CREATE TABLE bars(day TEXT, close TEXT);'
                                     'CREATE TABLE signals(symbol TEXT, day TEXT, payload TEXT);')
                    db.execute('INSERT INTO bars VALUES (?, ?)', ('2026-12-04', '100'))
                    db.execute('INSERT INTO signals VALUES (?, ?, ?)',
                               ('0050', event['date'], json.dumps(event)))
                env = {'LINE_CHANNEL_ACCESS_TOKEN': 'local-test-token', 'LINE_TO': 'local-test-user',
                       'LINE_API_ENDPOINT': f'http://127.0.0.1:{server.server_port}/push'}
                with patch.dict(os.environ, env), redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                    self.assertEqual(main(['--db', db_path]), 0)
                    self.assertEqual(main(['--db', db_path]), 0)
                    self.assertEqual(len(calls), 1)
                    self.assertEqual(calls[0][0:2], ('/push', 'Bearer local-test-token'))
                    payload = calls[0][2]
                    self.assertEqual(payload['to'], 'local-test-user')
                    self.assertEqual(payload['messages'][0]['type'], 'text')
                    self.assertIn('0050 條件提醒', payload['messages'][0]['text'])
                    with sqlite3.connect(db_path) as db:
                        self.assertEqual(db.execute('SELECT COUNT(*) FROM line_deliveries').fetchone()[0], 1)
                        db.execute('DELETE FROM line_deliveries')
                    status[0] = 429
                    self.assertEqual(main(['--db', db_path]), 1)
                    self.assertEqual(main(['--db', db_path]), 1)
                    self.assertEqual(len(calls), 3)
                    with sqlite3.connect(db_path) as db:
                        self.assertEqual(db.execute('SELECT COUNT(*) FROM line_deliveries').fetchone()[0], 0)
        finally:
            server.shutdown()
            server.server_close()
            thread.join()
