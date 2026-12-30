"""Offline Linux updater checks. No Docker daemon, wallet or systemd needed."""
from pathlib import Path
import json
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import update as u


class Stable(unittest.TestCase):
    def test_interruption_resume_and_range_refusal(self):
        dest = self.root / 'file'
        calls = []
        def fetch(*args, **kwargs):
            calls.append(args)
            if len(calls) == 1:
                dest.write_bytes(b'abc')
                raise u.subprocess.CalledProcessError(18, args)
            if len(calls) == 2:
                self.assertEqual(args[args.index('--continue-at')+1], '3')
                raise u.subprocess.CalledProcessError(33, args)
            self.assertNotIn('--continue-at', args)
            dest.write_bytes(b'abcdef')
        with patch.object(u, 'cmd', fetch), patch.object(u.time, 'sleep') as wait:
            u.fetch('https://example.invalid', dest, 10)
        self.assertEqual([x.args[0] for x in wait.call_args_list], [5, 15])
        self.assertEqual(dest.read_bytes(), b'abcdef')

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        scope = patch.object(u, 'ROOT', self.root)
        scope.start()
        self.addCleanup(scope.stop)

    def test_bad_index(self):
        def fetch(url, path):
            path.write_bytes(b'altered')
        with patch.object(u, 'fetch', fetch), patch.object(u, 'cmd', return_value=(
                'Origin: Panopt\nSuite: stable\nSHA256:\n ' + 'a'*64 + ' 7 main/binary-amd64/Packages\n')), \
                patch.object(u, 'KEY', u.hashlib.sha256(b'altered').hexdigest()):
            with self.assertRaisesRegex(ValueError, 'Index mismatch'):
                u.stable(self.root)

    def test_failed_recovery_retries(self):
        journal = self.root / 'pending.json'
        journal.write_text(json.dumps(['0.3.28', '0.3.32']))
        with patch.object(u, 'switch', side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                u.rollback('native')
        self.assertTrue(journal.exists())
        with patch.object(u, 'switch') as swap:
            with self.assertRaisesRegex(RuntimeError, 'Restored'):
                u.rollback('native')
            swap.assert_called_once_with('native', '0.3.28')
        self.assertFalse(journal.exists())
        self.assertEqual((self.root / 'blocked').read_text(), '0.3.32')

    def test_peer_content_and_scope(self):
        (self.root / 'peers').write_text('8.8.8.8\n127.0.0.1\n')
        dest = self.root / 'package'
        def download(*args):
            dest.write_bytes(b'archive')
        with patch.object(u, 'cmd', side_effect=download) as curl:
            self.assertFalse(u.from_peer(dest, 'a'*64))
            self.assertEqual(curl.call_count, 1)
            self.assertTrue(u.from_peer(dest, u.clean.file_hash(dest)))

    def test_internet_chunks(self):
        raw = b'a' * 262144 + b'tail'
        digest = u.hashlib.sha256(raw).hexdigest()
        hashes = [u.hashlib.sha256(block).hexdigest() for block in (raw[:-4], raw[-4:])]
        path = self.root / 'archive'
        index = self.root / 'Packages'
        index.write_text(f'X-Panopt-Linux: {len(raw)} {digest} ' + ' '.join(hashes))
        def respond(*args, **kwargs):
            kwargs['stdout'].write(raw)
        with patch.object(u.subprocess, 'run', side_effect=respond) as run:
            self.assertTrue(u.internet_peer('native', self.root, path, digest))
            self.assertFalse(u.internet_peer('docker', self.root, path, '0'*64))
            self.assertEqual(run.call_count, 1)
            index.write_text(index.read_text().replace(hashes[1], '0'*64))
            self.assertFalse(u.internet_peer('docker', self.root, path, digest))

    def test_wrong_volume(self):
        item = {'Mounts': [{'Destination': '/data', 'Name': 'another', 'RW': True}]}
        with patch.object(u, 'compose', return_value='a'*64), patch.object(u, 'cmd', return_value=json.dumps([item])):
            with self.assertRaisesRegex(ValueError, 'original volume'):
                u.container()


if __name__ == '__main__':
    unittest.main()
