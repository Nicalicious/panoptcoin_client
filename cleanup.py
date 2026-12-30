"""Reclaim verified PANOPT Linux distributions after successful installation."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
RELEASES = json.loads((ROOT / 'release-inventory.json').read_bytes())


def number(version):
    if not re.fullmatch(r'0\.\d+\.\d+', version):
        raise ValueError('invalid version')
    return tuple(map(int, version.split('.')))


def file_hash(path):
    with open(path, 'rb', opener=lambda name, flags: os.open(name, flags | os.O_NOFOLLOW)) as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError('unexpected file')
        digest = hashlib.sha256()
        for block in iter(lambda: stream.read(262144), b''):
            digest.update(block)
        return digest.hexdigest()


def inventory(root):
    if root.resolve(strict=True) != root or not root.is_dir() or os.path.ismount(root):
        raise ValueError('unsafe path')
    entries = {}
    pending = [root]
    paths = []
    while pending:
        for item in pending.pop().iterdir():
            info = item.lstat()
            if (info.st_uid != os.getuid() or info.st_dev != root.stat().st_dev or
                    len(paths) >= 2048 or info.st_size > 256 * 1024**2):
                raise ValueError('unexpected install contents')
            key = item.relative_to(root).as_posix()
            if stat.S_ISDIR(info.st_mode) and not os.path.ismount(item):
                pending.append(item)
                entries[key] = None
            elif stat.S_ISREG(info.st_mode):
                entries[key] = file_hash(item)
            else:
                raise ValueError('unexpected install entry')
            paths.append((item, info))
    digest = hashlib.sha256(json.dumps(entries, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    return digest, paths


def in_use(root):
    for process in Path('/proc').glob('[0-9]*'):
        try:
            if process.stat().st_uid != os.getuid():
                continue
            for handle in ('exe', 'cwd'):
                if Path(os.readlink(process / handle)).is_relative_to(root):
                    return True
            with (process / 'maps').open(errors='replace') as stream:
                if any(str(root) + '/' in line for line in stream):
                    return True
        except (FileNotFoundError, ProcessLookupError):
            continue
        except PermissionError:
            # Other sandboxed processes may hide their maps. Check for PANOPT.
            try:
                if 'panopt' in (process / 'comm').read_text().lower():
                    return True
            except OSError:
                return True
    return False


def verified(root, current, native):
    if root.resolve(strict=True) != root or not root.is_dir():
        return {}
    found = {}
    for version, (archive, tree) in RELEASES.items():
        if number(version) > number(current):
            continue
        path = root / ('panopt-' + version if native else 'panopt-linux-x64-' + version + '.tar.gz')
        try:
            info = path.lstat()
            if info.st_uid != os.getuid():
                continue
            if native:
                if inventory(path)[0] == tree and os.access(path / 'panopt', os.X_OK):
                    found[version] = path
            elif stat.S_ISREG(info.st_mode) and file_hash(path) == archive:
                found[version] = path
        except (ValueError, OSError):
            continue
    return found


def prune(root, current, native):
    found = verified(root, current, native)
    if current not in found:
        return
    for version in sorted(found, key=number, reverse=True)[2:]:
        path = found[version]
        try:
            if native:
                if in_use(path):
                    continue
                digest, paths = inventory(path)
                if digest != RELEASES[version][1] or in_use(path):
                    continue
                for item, info in reversed(paths):
                    if not os.path.samestat(info, item.lstat()) or item.resolve() != item:
                        raise ValueError('changed path')
                    if stat.S_ISDIR(info.st_mode):
                        item.rmdir()
                    else:
                        item.unlink()
                path.rmdir()
            elif file_hash(path) == RELEASES[version][0]:
                path.unlink()
            else:
                continue
            print('Removed previous PANOPT', 'program' if native else 'archive', version)
        except (ValueError, OSError):
            print('Skipped changed or busy PANOPT files', version, file=sys.stderr)


def docker(*args):
    return subprocess.check_output(['docker', *args], text=True, timeout=60).strip()


def image_version(image):
    if not re.fullmatch(r'sha256:[0-9a-f]{64}', image):
        return None
    data, = json.loads(docker('image', 'inspect', image))
    cfg = data['Config']
    labels = cfg.get('Labels') or {}
    if (data['Id'] != image or labels.get('com.docker.compose.project') != 'panopt-client'
            or labels.get('com.docker.compose.service') != 'panopt'
            or cfg.get('Entrypoint') != ['/opt/panopt/panopt'] or cfg.get('User') != '12001:12001'):
        return None
    history = docker('image', 'history', '--no-trunc', '--format', '{{.CreatedBy}}', image)
    matches = set(re.findall(r'tar xzf panopt-linux-x64-(0\.\d+\.\d+)\.tar\.gz -C /opt', history))
    if len(matches) == 1:
        version = matches.pop()
        if version in RELEASES:
            return version, set(data.get('RepoTags') or [])
    return None


def docker_cleanup(current):
    def running():
        cid = docker('compose', '-f', 'compose.yaml', '-p', 'panopt-client', 'ps', '-q', 'panopt')
        if not re.fullmatch('[0-9a-f]{12,64}', cid):
            raise ValueError('no running PANOPT container')
        item, = json.loads(docker('container', 'inspect', cid))
        state = item['State']
        if not state['Running'] or state.get('Restarting') or state.get('Health', {}).get('Status') not in (None, 'healthy'):
            raise ValueError('container not ready')
        return item['Image']

    active = running()
    if (image_version(active) or [None])[0] != current:
        return
    candidates = {}
    ids = docker('image', 'ls', '--no-trunc', '-q', '--filter',
                 'label=com.docker.compose.project=panopt-client').splitlines()
    for image in set(ids) - {active}:
        result = image_version(image)
        if not result:
            continue
        version, tags = result
        tag = 'panopt-client-rollback:' + version
        if number(version) < number(current) and not tags - {tag}:
            candidates[image] = (version, tags)
    if not candidates:
        return
    rollback = max(candidates, key=lambda key: (number(candidates[key][0]), bool(candidates[key][1])))
    version, tags = candidates.pop(rollback)
    if not tags:
        tag = 'panopt-client-rollback:' + version
        if docker('image', 'ls', '-q', tag):
            return
        docker('image', 'tag', rollback, tag)
    for image, (version, tags) in candidates.items():
        if running() != active or image_version(image) != (version, tags):
            continue
        if docker('ps', '-aq', '--filter', 'ancestor=' + image):
            continue
        # Never force removal, touch volumes or prune shared Docker build cache.
        docker('image', 'rm', '--no-prune', image)
        print('Removed previous PANOPT image', version)


if __name__ == '__main__':
    mode, current = sys.argv[1:]
    manifest = (ROOT / 'SHA256SUMS').read_text().split()
    if (current not in RELEASES or manifest != [RELEASES[current][0], 'panopt-linux-x64-' + current + '.tar.gz']
            or mode not in ('native', 'docker')):
        sys.exit('Unknown PANOPT version or mode. Cleanup skipped.')
    try:
        if mode == 'native':
            if os.getuid() == 0:
                sys.exit('Run as the user who installed PANOPT.')
            prune(Path.home() / '.local/opt', current, True)
        else:
            docker_cleanup(current)
        prune(ROOT, current, False)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        sys.exit('PANOPT cleanup incomplete. Preserved unverified files.')
