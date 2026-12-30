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
                self.assertEqual(args[args.index('--continue-at') + 1], '3')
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

    def test_revision(self):
        def index(version):
            return ('Package: panopt-coin\nArchitecture: amd64\nVersion: ' + version
                    + '\nFilename: pool/main/p/panopt-coin/PanoptCoin-' + version + '-amd64.deb\n')

        for rev in ['1', '2', '10']:
            self.assertEqual(u.application_version(index('0.3.62-' + rev)), '0.3.62')
        for rev in ['0', '02', '-1', '2a', '1000000000']:
            with self.assertRaises(ValueError):
                u.application_version(index('0.3.62-' + rev))
        valid = index('0.3.62-2')
        for bad in [
            valid + 'version: 0.3.62-2\n',
            valid.replace('2-amd64', '1-amd64'),
            valid.replace('amd64', 'arm64'),
            valid + '\n' + valid,
        ]:
            with self.assertRaises(ValueError):
                u.application_version(bad)

    def test_signed_outage(self):
        stage = self.root / 'stage'
        stage.mkdir()
        version = '0.3.62'
        name = u.archive(version)
        key = self.root / 'private'
        pem = self.root / 'release.pem'
        command = u.cmd

        def invoke(*args):
            return command(*args, cwd=self.root)

        invoke('openssl', 'genpkey', '-algorithm', 'ED25519', '-out', key)
        invoke('openssl', 'pkey', '-in', key, '-pubout', '-out', pem)
        (self.root / name).write_bytes(b'archive')
        digest = u.clean.file_hash(self.root / name)
        index = stage / 'Packages'
        index.write_text(f'X-Panopt-Linux: 7 {digest} {digest}\n')
        proof = self.root / 'SHA256SUMS'
        signature = self.root / 'SHA256SUMS.sig'
        proof.write_bytes(f'{digest}  {name}\n'.encode())

        def sign():
            invoke('openssl', 'pkeyutl', '-sign', '-inkey', key, '-rawin',
                   '-in', proof, '-out', signature)

        sign()
        calls = []

        # Fail the signature request so the fallback has to fetch both files again.
        def fetch(url, path, limit):
            calls.append(url)
            if url.startswith(u.GITHUB):
                if url.endswith('.sig'):
                    raise u.subprocess.CalledProcessError(22, 'curl')
                path.write_bytes(b'partial')
            else:
                path.write_bytes((self.root / path.name).read_bytes())

        with patch.object(u, 'cmd', invoke), patch.object(u, 'PEM', u.clean.file_hash(pem)), \
                patch.object(u, 'fetch', fetch):
            for mode in ('native', 'docker'):
                calls.clear()
                self.assertEqual(u.package(stage, version, self.root, mode), digest)
                self.assertEqual(calls, [
                    base + version + '/' + item
                    for base in (u.GITHUB, u.GITHUB_TAG)
                    for item in ('SHA256SUMS', 'SHA256SUMS.sig')
                ])

            index.write_text(f'X-Panopt-Linux: 7 {"a"*64} {digest}\n')
            with self.assertRaisesRegex(ValueError, 'differs'):
                u.package(stage, version, self.root, 'native')
            index.write_text(f'X-Panopt-Linux: 7 {digest} {digest}\n')
            proof.write_bytes(f'{digest}  wrong.tar.gz\n'.encode())
            sign()
            with self.assertRaisesRegex(ValueError, 'Checksum'):
                u.package(stage, version, self.root, 'native')
            signature.write_bytes(bytes(64))
            with self.assertRaises(u.subprocess.CalledProcessError):
                u.package(stage, version, self.root, 'native')
            with patch.object(u, 'fetch', side_effect=u.subprocess.CalledProcessError(7, 'curl')) as failed:
                with self.assertRaises(u.subprocess.CalledProcessError):
                    u.package(stage, version, self.root, 'docker')
                self.assertEqual(failed.call_count, 2)

    def test_bad_index(self):
        def fetch(url, path):
            path.write_bytes(b'altered')

        with patch.object(u, 'fetch', fetch), patch.object(u, 'cmd', return_value=(
                'Origin: Panopt\nSuite: stable\nSHA256:\n ' + 'a' * 64 + ' 7 main/binary-amd64/Packages\n')), \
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
            self.assertFalse(u.from_peer(dest, 'a' * 64))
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
            self.assertFalse(u.internet_peer('docker', self.root, path, '0' * 64))
            self.assertEqual(run.call_count, 1)
            index.write_text(index.read_text().replace(hashes[1], '0' * 64))
            self.assertFalse(u.internet_peer('docker', self.root, path, digest))

    def test_docker_status(self):
        marker = self.root / 'blocked'
        with patch.object(u, 'unit', return_value='activating') as service:
            for value in (b'0.3.35\n', b'0.3.035', b'1' * 21, b'private', b'\xff'):
                marker.write_bytes(value)
                self.assertEqual(u.docker_status(), 'running:')
            marker.write_bytes(b'0.3.35')
            self.assertEqual(u.docker_status(), 'running:0.3.35')
            for service.return_value in ('failed', 'inactive'):
                self.assertEqual(u.docker_status(), 'stopped:0.3.35')

    def test_docker_snapshot(self):
        request = self.root / '.update-request'
        with patch.object(sys, 'argv', ['listener', 'stopped:0.3.35']), patch('time.sleep'), \
                patch('pathlib.Path', return_value=self.root):
            with self.assertRaises(SystemExit) as idle:
                exec(u.DOCKER_LISTENER, {})
            self.assertEqual(idle.exception.code, 3)
            self.assertEqual((self.root / '.updater-state').read_bytes(), b'stopped:0.3.35')
            self.assertTrue((self.root / '.updater-ready').exists())
            request.write_bytes(b'update')
            with self.assertRaises(SystemExit) as action:
                exec(u.DOCKER_LISTENER, {})
            self.assertEqual(action.exception.code, 0)
            self.assertFalse(request.exists())

    def test_docker_listener(self):
        (self.root / 'mode').write_text('docker')
        with patch.object(u, 'HERE', self.root), patch.object(u, 'cmd', return_value='default'), \
                patch.object(u, 'container', return_value={'Id': 'fixture'}), \
                patch.object(u, 'unit', return_value='activating') as service, \
                patch.object(u.subprocess, 'run') as execute:
            execute.side_effect = [u.subprocess.CompletedProcess([], n) for n in (3, 0)]
            u.watch_docker()
            self.assertEqual(execute.call_count, 2)
            self.assertEqual(execute.call_args.args[0][-1], 'running:')
            service.assert_called_with('start', '--no-block', 'panopt-stable.service')
            self.assertEqual(sum(c.args[0] == 'start' for c in service.call_args_list), 1)

    def test_wrong_volume(self):
        item = {'Mounts': [{'Destination': '/data', 'Name': 'another', 'RW': True}]}
        with patch.object(u, 'compose', return_value='a' * 64), \
                patch.object(u, 'cmd', return_value=json.dumps([item])):
            with self.assertRaisesRegex(ValueError, 'original volume'):
                u.container()


if __name__ == '__main__':
    unittest.main()
