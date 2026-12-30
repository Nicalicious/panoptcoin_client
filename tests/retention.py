"""Run with python3 -B tests/retention.py. Only temporary files and a Docker double."""
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cleanup as c

with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp).resolve()
    catalog = {}
    for i in range(1, 13):
        v = '0.3.' + str(i)
        program = base / ('panopt-' + v)
        program.mkdir()
        exe = program / 'panopt'
        exe.write_bytes(v.encode())
        exe.chmod(0o700)
        archive = base / ('panopt-linux-x64-' + v + '.tar.gz')
        archive.write_bytes(v.encode())
        catalog[v] = [c.file_hash(archive), c.inventory(program)[0]]

    # Give each reason to keep a release its own version number.
    (base / 'panopt-0.3.2/private').write_bytes(b'fixture')
    (base / 'panopt-0.3.3/panopt').write_bytes(b'changed')
    (base / 'panopt-0.3.4/link').symlink_to(exe)
    (base / 'panopt-linux-x64-0.3.5.tar.gz').write_bytes(b'unknown')
    share = base / 'Update Share'
    share.mkdir()
    (share / 'latest.json').write_bytes(b'protected')

    with patch.object(c, 'RELEASES', catalog), \
            patch.object(c, 'in_use', lambda path: path.name == 'panopt-0.3.6'):
        # A second pass must leave the same rollback and protected files in place.
        for _ in range(2):
            c.prune(base, '0.3.11', True)
            c.prune(base, '0.3.11', False)

    assert {p.name for p in base.glob('panopt-0*')} == {
        'panopt-0.3.' + str(i) for i in [2, 3, 4, 6, 10, 11, 12]
    }
    assert {p.name for p in base.glob('*.tar.gz')} == {
        'panopt-linux-x64-0.3.' + str(i) + '.tar.gz' for i in [5, 10, 11, 12]
    }
    assert (share / 'latest.json').read_bytes() == b'protected'

# The last image is running. Two older images are in use or tagged by the user.
ids = ['sha256:' + str(i) * 64 for i in range(1, 8)]
versions = ['0.3.6', '0.3.7', '0.3.13', '0.3.18', '0.3.22', '0.3.28', '0.3.30']
removed = []
tagged = []


def docker(*args):
    if args[0] == 'compose':
        return 'a' * 64
    if args[:2] == ('container', 'inspect'):
        return json.dumps([dict(Image=ids[-1], State=dict(Running=True))])
    if args[:2] == ('image', 'ls'):
        return '\n'.join(ids) if '--filter' in args else ''
    if args[:2] == ('image', 'inspect'):
        image = args[2]
        labels = {
            'com.docker.compose.project': 'panopt-client',
            'com.docker.compose.service': 'panopt',
        }
        cfg = dict(Labels=labels, User='12001:12001', Entrypoint=['/opt/panopt/panopt'])
        return json.dumps([dict(
            Id=image,
            Config=cfg,
            RepoTags=['personal:copy'] if image == ids[2] else [],
        )])
    if args[:2] == ('image', 'history'):
        return 'tar xzf panopt-linux-x64-' + versions[ids.index(args[-1])] + '.tar.gz -C /opt'
    if args[0] == 'ps':
        return 'busy' if ids[1] in args[-1] else ''
    if args[:2] == ('image', 'tag'):
        tagged.append(args[2:])
        return ''
    if args[:3] == ('image', 'rm', '--no-prune'):
        removed.append(args[-1])
        return ''
    raise AssertionError(args)


with patch.object(c, 'docker', docker):
    c.docker_cleanup('0.3.30')
assert tagged == [(ids[5], 'panopt-client-rollback:0.3.28')]
assert set(removed) == {ids[0], ids[3], ids[4]}
print('Native, Docker, archives, wallet marker, P2P isolation and rollback passed')
