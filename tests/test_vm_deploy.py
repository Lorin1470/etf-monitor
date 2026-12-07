import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import tarfile
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


class HealthTests(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location('vm_health', ROOT / 'deployment/cloud/healthcheck.py')
        self.health = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.health)

    def test_complete_flow_and_stale_frontend(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'frontend').mkdir()
            (root / 'frontend/app.js').write_bytes(b'new frontend')

            def response(url, timeout):
                if url.endswith('/app.js'):
                    return io.BytesIO(b'new frontend')
                if '/api/market' in url:
                    return io.BytesIO(json.dumps({'symbol': '0050', 'history': [1]}).encode())
                price = float(url.split('price=')[1])
                return io.BytesIO(json.dumps({'price': price, 'target': 98, 'triggered': price <= 98}).encode())

            with patch.object(self.health, 'urlopen', side_effect=response):
                self.health.check(root)
            (root / 'frontend/app.js').write_bytes(b'wrong version')
            with patch.object(self.health, 'urlopen', side_effect=response):
                with self.assertRaises(AssertionError):
                    self.health.check(root)

    def test_empty_market_is_failure(self):
        with patch.object(self.health, 'urlopen', return_value=io.BytesIO(b'{"symbol":"0050","history":[]}')):
            with self.assertRaises(AssertionError):
                self.health.check(ROOT)


class DeploymentTests(unittest.TestCase):
    def test_deploy_rollback_and_external_data_preserved(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            live = root / 'live'
            live.mkdir()
            (live / 'old.txt').write_text('original')
            database = root / 'market.sqlite3'
            database.write_bytes(b'preserve database')
            commands = root / 'bin'
            commands.mkdir()
            for name in ('systemctl', 'flock'):
                command = commands / name
                command.write_text('#!/bin/sh\nexit 0\n')
                command.chmod(0o755)
            source = root / 'source'
            (source / 'deployment/cloud').mkdir(parents=True)
            (source / 'tests').mkdir()
            (source / 'tests/test_ok.py').write_text(
                'import unittest\nclass TestCandidate(unittest.TestCase):\n'
                '    def test_candidate(self):\n        self.assertTrue(True)\n')
            (source / 'deployment/cloud/healthcheck.py').write_text(
                'import os,sys\nsys.exit(int(os.environ.get("FAIL_HEALTH", "0")))\n')
            archive = root / 'source.tgz'
            with tarfile.open(archive, 'w:gz') as tar:
                for child in source.iterdir():
                    tar.add(child, arcname=child.name)
            env = dict(os.environ, PATH=str(commands) + os.pathsep + os.environ['PATH'],
                       ETF_DEPLOY_STATE=str(root / 'state'), ETF_DEPLOY_LIVE=str(live),
                       ETF_DEPLOY_LOCK=str(root / 'deploy.lock'))

            def deploy(sha, **extra):
                return subprocess.run(['bash', str(ROOT / 'deployment/cloud/deploy.sh'), str(archive), sha],
                                      env=dict(env, **extra), capture_output=True, text=True)

            first = deploy('a' * 40)
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertTrue(live.is_symlink())
            original = live.resolve()
            self.assertEqual(original.stat().st_mode & 0o777, 0o755,
                             '服務帳號需要讀取及進入版本目錄')
            failed = deploy('b' * 40, FAIL_HEALTH='1')
            self.assertNotEqual(failed.returncode, 0)
            self.assertEqual(live.resolve(), original)
            self.assertEqual(database.read_bytes(), b'preserve database')
            retry = deploy('a' * 40)
            self.assertEqual(retry.returncode, 0, retry.stderr)
            with tarfile.open(archive, 'w:gz') as tar:
                link = tarfile.TarInfo('escape')
                link.type = tarfile.SYMTYPE
                link.linkname = '/etc'
                tar.addfile(link)
            rejected = deploy('c' * 40)
            self.assertNotEqual(rejected.returncode, 0)
            self.assertEqual(live.resolve(), original)
