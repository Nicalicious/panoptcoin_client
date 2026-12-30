"""Stable Linux updates. Run as the account that installed the client."""
import fcntl
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cleanup as clean

STATE = Path.home() / '.local/state/panopt-installer'
ROOT = STATE / 'stable'
OPT = Path.home() / '.local/opt'
UNITS = Path.home() / '.config/systemd/user'
APT = 'https://updates.panoptcoin.com/apt/'
GITHUB = 'https://github.com/Nicalicious/panoptcoin_client/releases/download/v'
GITHUB_TAG = 'https://raw.githubusercontent.com/Nicalicious/panoptcoin_client/v'
KEY = 'a59fac354ac43c692c2a761ef0100b59adbb1448adcc5a0fc69cc2fd55bb1dc5'
PEM = 'ca297aed7f4d449b485677a027ed50b4bba57300a5dae1b8bd477608bde0d32d'
CLIENT = 'panopt-native.service'
TIMER = 'panopt-stable.timer'
IMAGE = 'panopt-client-panopt:latest'
VOLUME = 'panopt-client_client'
RECIPE = ('Dockerfile', 'packages.txt', 'compose.yaml', 'verify.sh')
FILES = RECIPE + ('release.pem', 'cleanup.py', 'update.py', 'release-inventory.json')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def cmd(*args, cwd=ROOT, timeout=300):
    return subprocess.check_output(args, cwd=cwd, timeout=timeout, text=True).strip()


def unit(*args):
    return cmd('systemctl', '--user', *args)


def save(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)


def fetch(url, path, limit=131072):
    deadline = time.monotonic() + 900
    resume = False
    for delay in (5, 15, 30, None):
        remaining = int(deadline - time.monotonic())
        require(remaining > 0, 'Update transfer timed out')
        offset = path.stat().st_size if resume else 0
        require(0 <= offset < limit, 'Invalid download offset')
        try:
            cmd('curl', '-q', '-fsSL', '--proto', '=https', '--proto-redir', '=https',
                '--connect-timeout', '15', '--max-time', str(remaining),
                '--max-filesize', str(limit - offset),
                *(['--continue-at', str(offset)] if offset else []),
                '-o', path, url, timeout=remaining + 5)
            break
        except subprocess.CalledProcessError as error:
            if not delay or error.returncode not in (6, 7, 18, 28, 52, 55, 56, 92, 33):
                raise
            resume = (error.returncode != 33 and path.is_file() and not path.is_symlink()
                      and path.stat().st_size < limit)
            time.sleep(delay)
    require(0 < path.stat().st_size <= limit, 'Unexpected download size')


def stable(tmp):
    key = tmp / 'key.gpg'
    fetch(APT + 'panopt-archive-keyring.gpg', key)
    require(clean.file_hash(key) == KEY, 'Archive key mismatch')
    base = APT + 'dists/stable/'
    fetch(base + 'InRelease', tmp / 'InRelease')
    release = cmd('gpgv', '--keyring', key, '--output', '-', tmp / 'InRelease')
    require('\nSuite: stable\n' in release, 'Wrong release channel')
    index = 'main/binary-amd64/Packages'
    match = re.findall(r'^ ([a-f0-9]{64}) (\d+) ' + re.escape(index) + '$', release, re.M)
    require(len(match) == 1, 'Missing signed index')
    path = tmp / 'Packages'
    fetch(base + index, path)
    require(match[0] == (clean.file_hash(path), str(path.stat().st_size)), 'Index mismatch')
    return application_version(path.read_text())


def application_version(text):
    """The Debian revision affects APT only. Native and Docker track the app."""
    def field(name):
        value, = [line.split(':', 1)[1].strip() for line in text.splitlines()
                  if line.lower().startswith(name.lower() + ':')]
        return value

    require('\n\n' not in text.rstrip('\n') and field('Package') == 'panopt-coin'
            and field('Architecture') == 'amd64', 'Unexpected index')
    full = field('Version')
    require(re.fullmatch(r'0(?:\.(?:0|[1-9][0-9]{0,5})){2}-[1-9][0-9]{0,8}', full)
            and field('Filename') == f'pool/main/p/panopt-coin/PanoptCoin-{full}-amd64.deb',
            'Invalid package version or filename')
    version = full.split('-')[0]
    clean.number(version)
    return version


def archive(version):
    return 'panopt-linux-x64-' + version + '.tar.gz'


def peer_command(mode, action):
    if mode == 'docker':
        return ['docker', 'compose', '-f', 'compose.yaml', '-p', 'panopt-client',
                'exec', '-T', 'panopt', '/opt/panopt/panopt', action]
    return [str(ROOT / 'current/panopt'), action]


def internet_peer(mode, tmp, dest, size_digest):
    """The Packages file was authenticated in stable(). Independently check each byte range."""
    try:
        text = (tmp / 'Packages').read_text()
        record, = re.findall(r'^X-Panopt-Linux: ([0-9a-f ]+)$', text, re.M)
        count, digest, *chunks = record.split()
        size = int(count)
        if (digest != size_digest or not 0 < size <= 160 * 1024**2 or
                len(chunks) != (size + 262143) // 262144 or
                not all(re.fullmatch('[0-9a-f]{64}', value) for value in chunks)):
            return False
        data = json.dumps(dict(size=size, sha256=digest, chunks=chunks)).encode() + b'\n'
        with dest.open('wb') as stream:
            subprocess.run(peer_command(mode, '--peer-fetch'), cwd=ROOT, input=data,
                           stdout=stream, stderr=subprocess.DEVNULL, timeout=380, check=True)
        with dest.open('rb') as stream:
            for expected in chunks:
                if hashlib.sha256(stream.read(262144)).hexdigest() != expected:
                    return False
            if stream.read(1) or clean.file_hash(dest) != digest:
                return False
        print('Verified Linux archive from PANOPT peers')
        return True
    except (OSError, ValueError, subprocess.SubprocessError):
        return False


def seed(mode, path, digest):
    """Send only the verified public archive through stdin. No wallet mounts or exposed RPC."""
    if path.is_symlink() or not path.is_file() or clean.file_hash(path) != digest:
        return False
    marker = ROOT / 'seeded'
    if marker.is_file() and marker.read_text() == digest:
        return True
    try:
        with tempfile.TemporaryFile(dir=ROOT) as stream:
            stream.write(json.dumps(dict(size=path.stat().st_size, sha256=digest)).encode() + b'\n')
            with path.open('rb') as source:
                shutil.copyfileobj(source, stream)
            stream.seek(0)
            subprocess.run(peer_command(mode, '--peer-cache'), cwd=ROOT, stdin=stream,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90, check=True)
        save(marker, digest.encode())
        return True
    except (OSError, subprocess.SubprocessError):
        return False


def package(tmp, version, checkout, mode):
    name = archive(version)
    url = GITHUB + version + '/'
    # Retry only transport errors. Fetch both files afresh, never mix proofs.
    def pair(base):
        for item in ('SHA256SUMS', 'SHA256SUMS.sig'):
            fetch(base + item, tmp / item, 512 if item == 'SHA256SUMS' else 64)

    try:
        pair(url)
    except subprocess.CalledProcessError as error:
        if error.returncode not in (6, 7, 18, 22, 28, 33, 52, 55, 56, 92):
            raise
        pair(GITHUB_TAG + version + '/')
    except subprocess.TimeoutExpired:
        pair(GITHUB_TAG + version + '/')
    require(clean.file_hash(ROOT / 'release.pem') == PEM, 'Release key mismatch')
    cmd('openssl', 'pkeyutl', '-verify', '-pubin', '-inkey', ROOT / 'release.pem',
        '-rawin', '-in', tmp / 'SHA256SUMS', '-sigfile', tmp / 'SHA256SUMS.sig')
    proof = (tmp / 'SHA256SUMS').read_bytes()
    digest = proof[:64].decode()
    index = (tmp / 'Packages').read_text()
    if 'X-Panopt-Linux:' in index:
        record, = re.findall(r'^X-Panopt-Linux: (.+)$', index, re.M)
        size, expected, *chunks = record.split()
        require(re.fullmatch('[1-9][0-9]{0,8}', size) and int(size) <= 160 * 1024**2
                and expected == digest and len(chunks) == (int(size) + 262143) // 262144
                and all(re.fullmatch('[0-9a-f]{64}', h) for h in chunks),
                'Signed index differs from archive proof')
    require(re.fullmatch('[a-f0-9]{64}', digest) and proof == f'{digest}  {name}\n'.encode(),
            'Checksum does not match Stable')
    dest = tmp / name
    for source in [ROOT / name, checkout / name]:
        if (source.is_file() and not source.is_symlink() and source.stat().st_nlink == 1
                and clean.file_hash(source) == digest):
            shutil.copyfile(source, dest)
            break
    else:
        if not internet_peer(mode, tmp, dest, digest) and not from_peer(dest, digest):
            fetch(url + name, dest, 160 * 1024**2)
    require(clean.file_hash(dest) == digest, 'Archive mismatch')
    return digest


def compose(*args):
    return cmd('docker', 'compose', '-f', 'compose.yaml', '-p', 'panopt-client', *args, timeout=600)


def container():
    cid = compose('ps', '-q', 'panopt')
    require(re.fullmatch('[0-9a-f]{12,64}', cid), 'Start the existing Docker client first')
    item, = json.loads(cmd('docker', 'inspect', cid))
    mounts = [x for x in item['Mounts'] if x['Destination'] == '/data']
    require(len(mounts) == 1 and mounts[0].get('Name') == VOLUME and mounts[0]['RW']
            and item['State']['Running'] and not item['State']['Restarting']
            and item['Config']['Image'].split(':')[0] == IMAGE.split(':')[0],
            'Expected the standard running Compose project and original volume')
    return item


def image_id(tag):
    return cmd('docker', 'image', 'inspect', '--format', '{{.Id}}', tag)


def ready(mode, expected):
    # Require consecutive HTTPS responses and a stable process/container identity.
    last = None
    for _ in range(60):
        time.sleep(2)
        try:
            if mode == 'docker':
                item = container()
                require(item['Image'] == expected, 'Unexpected container image')
                ident = item['State']['StartedAt']
            else:
                pid = unit('show', CLIENT, '-p', 'MainPID', '--value')
                require(pid.isdigit() and int(pid) > 1 and
                        Path('/proc', pid, 'exe').resolve() == OPT / ('panopt-' + expected) / 'panopt',
                        'Unexpected native process')
                ident = pid
            cmd('curl', '-q', '-kfsS', '--noproxy', '*', '--max-time', '3',
                '-o', '/dev/null', 'https://127.0.0.1:38795/')
            if ident == last:
                return
            last = ident
        except (OSError, ValueError, subprocess.SubprocessError):
            last = None
    raise RuntimeError('Console startup failed')


def switch(mode, target):
    if mode == 'native':
        link = ROOT / 'next'
        link.unlink(missing_ok=True)
        link.symlink_to(OPT / ('panopt-' + target))
        os.replace(link, ROOT / 'current')
        unit('restart', CLIENT)
    else:
        cmd('docker', 'volume', 'inspect', VOLUME)
        cmd('docker', 'image', 'tag', target, IMAGE)
        compose('up', '--no-build', '--pull', 'never', '--no-deps', '--force-recreate', '-d', 'panopt')
    ready(mode, target)


def prepare(tmp, mode, v, digest):
    name = archive(v)
    if mode == 'native':
        stage = Path(tempfile.mkdtemp(dir=OPT, prefix='.panopt.'))
        try:
            with tarfile.open(tmp / name) as tar:
                for entry in tar:
                    path = stage / entry.name
                    require(path.resolve().is_relative_to(stage / 'panopt') and
                            not entry.name.startswith('/') and '..' not in Path(entry.name).parts,
                            'Unexpected archive path')
                    if entry.isdir():
                        path.mkdir(parents=True, exist_ok=True)
                    else:
                        require(entry.isfile(), 'Unexpected archive entry')
                        path.parent.mkdir(parents=True, exist_ok=True)
                        with path.open('xb') as stream:
                            shutil.copyfileobj(tar.extractfile(entry), stream)
                        path.chmod(0o700 if entry.mode & 0o111 else 0o600)
            path = stage / 'panopt'
            tree = clean.inventory(path)[0]
            require(os.access(path / 'panopt', os.X_OK), 'Missing program')
            dest = OPT / ('panopt-' + v)
            if dest.exists() or dest.is_symlink():
                require(clean.inventory(dest)[0] == tree and os.access(dest / 'panopt', os.X_OK),
                        'Existing installation changed')
            else:
                path.rename(dest)
        finally:
            shutil.rmtree(stage)
        clean.RELEASES[v] = [digest, tree]
        return v
    for file in ('release.pem', 'packages.txt'):
        shutil.copyfile(ROOT / file, tmp / file)
    recipe = re.sub(r'panopt-linux-x64-[0-9.]+\.tar\.gz', name, (ROOT / 'Dockerfile').read_text())
    (tmp / 'Dockerfile').write_text(recipe)
    verify = re.sub('^version=.*$', 'version=' + v, (ROOT / 'verify.sh').read_text(), flags=re.M)
    (tmp / 'verify.sh').write_text(re.sub('^size=.*$', 'size=' + str((tmp / name).stat().st_size),
                                          verify, flags=re.M))
    cmd('docker', 'build', '--label', 'com.docker.compose.project=panopt-client',
        '--label', 'com.docker.compose.service=panopt', '--iidfile', tmp / 'image.id',
        '.', cwd=tmp, timeout=1200)
    clean.RELEASES[v] = [digest, None]
    image = (tmp / 'image.id').read_text().strip()
    require((clean.image_version(image) or [None])[0] == v, 'Unknown Docker build')
    return image


def rollback(mode):
    pending = ROOT / 'pending.json'
    if pending.exists():
        old, failed = json.loads(pending.read_bytes())
        switch(mode, old)
        save(ROOT / 'blocked', failed.encode())
        pending.unlink()
        raise RuntimeError('Restored previous version. Run retry after reviewing the failed update.')


def update(mode):
    os.chdir(ROOT)
    rollback(mode)
    checkout = Path((ROOT / 'checkout').read_text())
    with tempfile.TemporaryDirectory(dir=ROOT, prefix='stage-') as stage:
        tmp = Path(stage)
        v = stable(tmp)
        if mode == 'native':
            target = (ROOT / 'current').resolve(strict=True)
            old = target.name.removeprefix('panopt-')
            require(target == OPT / ('panopt-' + old) and old in clean.RELEASES, 'Unknown native install')
            if unit('show', CLIENT, '-p', 'ActiveState', '--value') != 'active':
                print('Native service stopped. Deferring update.')
                return
            current = old
        else:
            item = container()
            old = item['Image']
            current, _ = clean.image_version(old)
            require(old == image_id(IMAGE), 'Unexpected Docker tag')
            config = compose('config', '--hash', 'panopt').split()[-1]
            require(config == item['Config']['Labels']['com.docker.compose.config-hash'],
                    'Compose settings changed. Check your configuration before updating.')
        if clean.number(v) < clean.number(current):
            print('Keeping newer installed version', current)
            return
        if (ROOT / 'blocked').exists() and (ROOT / 'blocked').read_text() == v:
            raise RuntimeError('Failed release held for review')
        cached = ROOT / archive(v)
        if (v == current and (ROOT / 'share').is_symlink()
                and (ROOT / 'share').resolve() == cached and cached.is_file()
                and clean.file_hash(cached) == clean.RELEASES[v][0]):
            if 'X-Panopt-Linux: ' in (tmp / 'Packages').read_text():
                seed(mode, cached, clean.RELEASES[v][0])
            print('Already on Stable', v)
            return
        digest = package(tmp, v, checkout, mode)
        if current != v:
            new = prepare(tmp, mode, v, digest)
            if mode == 'docker':
                require(container()['Image'] == old and image_id(IMAGE) == old, 'Container changed')
            else:
                require(clean.inventory(target)[0] == clean.RELEASES[old][1], 'Modified rollback tree')
                require(not clean.in_use(OPT / ('panopt-' + v)), 'New client already in use')
            save(ROOT / 'release-inventory.json', json.dumps(clean.RELEASES).encode())
            save(ROOT / 'pending.json', json.dumps([old, v]).encode())
            try:
                switch(mode, new)
            except BaseException:
                rollback(mode)
                raise
            (ROOT / 'pending.json').unlink()
        else:
            ready(mode, old)
        os.replace(tmp / archive(v), ROOT / archive(v))
        link = ROOT / 'share-new'
        link.unlink(missing_ok=True)
        link.symlink_to(archive(v))
        os.replace(link, ROOT / 'share')
        if 'X-Panopt-Linux: ' in (tmp / 'Packages').read_text():
            seed(mode, ROOT / archive(v), digest)
        print('Verified Stable', v)
        if mode == 'docker':
            clean.docker_cleanup(v)
        else:
            clean.prune(OPT, v, True)
        # Rollback uses the installed tree or Docker image. Seed only the active archive.
        for version, path in clean.verified(ROOT, v, False).items():
            if version != v and clean.file_hash(path) == clean.RELEASES[version][0]:
                path.unlink()
        if checkout.is_dir() and checkout != ROOT:
            # Only exact known downloads from the original checkout are eligible.
            # The checkout can predate this release and lack the latest archive.
            if checkout.resolve() == checkout:
                for version, path in clean.verified(checkout, v, False).items():
                    if version != v and clean.file_hash(path) == clean.RELEASES[version][0]:
                        path.unlink()


DOCKER_LISTENER = """
import os, sys, tempfile, time
from pathlib import Path
home = Path('/data')
request = home / '.update-request'
with tempfile.NamedTemporaryFile(dir=home, delete=False) as marker:
    marker.write(sys.argv[1].encode('ascii'))
os.replace(marker.name, home / '.updater-state')
for _ in range(6):
    (home / '.updater-ready').touch()
    if request.is_file():
        age = time.time() - request.lstat().st_mtime
        request.unlink()
        if 0 <= age <= 60:
            raise SystemExit(0)
    time.sleep(4)
raise SystemExit(3)
"""


def docker_status():
    # Only a canonical release number and coarse service state enter the volume.
    blocked = ROOT / 'blocked'
    held = ''
    if blocked.is_file() and not blocked.is_symlink() and blocked.stat().st_size <= 20:
        raw = blocked.read_bytes()
        if re.fullmatch(rb'(?:0|[1-9]\d{0,5})(?:\.(?:0|[1-9]\d{0,5})){2}', raw):
            held = raw.decode('ascii')
    state = unit('show', 'panopt-stable.service', '-p', 'ActiveState', '--value')
    return ('stopped' if state in ('failed', 'inactive') else 'running') + ':' + held


def watch_docker():
    """Only a fixed Stable check may cross to the host."""
    require(HERE == ROOT and (ROOT / 'mode').read_text() == 'docker', 'Enroll Docker first')
    require(not os.getenv('DOCKER_HOST') and cmd('docker', 'context', 'show') == 'default', 'Docker context changed')
    client = container()
    while True:
        # Refresh even without a request. Rollback can finish after the console returns.
        result = subprocess.run(['docker', 'exec', client['Id'], '/usr/bin/python3', '-I', '-B',
                                 '-c', DOCKER_LISTENER, docker_status()], cwd=ROOT)
        if result.returncode == 3:
            continue
        result.check_returncode()
        unit('start', '--no-block', 'panopt-stable.service')
        return


def enroll(mode):
    require(mode in ('native', 'docker'), 'Choose native or docker')
    require(HERE != ROOT, 'Enroll from the original checkout')
    require(os.getuid() != 0 or mode == 'docker', 'Use your regular account')
    for tool in ('openssl', 'gpgv', 'curl', 'systemctl'):
        require(shutil.which(tool), 'Missing ' + tool)
    require(sys.version_info >= (3, 9) and Path('/usr/bin/python3').is_file(), 'Use system Python 3.9 or newer')
    require(clean.file_hash(HERE / 'release.pem') == PEM, 'Release key mismatch')
    unit('show-environment')
    if (ROOT / 'mode').exists():
        require((ROOT / 'mode').read_text() == mode, 'Already enrolled with another method')
    if mode == 'native':
        installs = clean.verified(OPT, max(clean.RELEASES, key=clean.number), True)
        require(installs, 'No matching native installation found')
        latest = installs[max(installs, key=clean.number)]
        if not (ROOT / 'current').is_symlink():
            require(not any(clean.in_use(x) for x in installs.values()), 'Close PANOPT before enrolling')
            (ROOT / 'current').symlink_to(latest)
    else:
        require(cmd('docker', 'context', 'show') == 'default' and not os.getenv('DOCKER_HOST'),
                'Use the local default Docker context')
        save(ROOT / 'compose.yaml', (HERE / 'compose.yaml').read_bytes())
        require(clean.image_version(container()['Image']), 'Unknown client image')
    prior = ROOT / 'release-inventory.json'
    if prior.exists():
        clean.RELEASES.update(json.loads(prior.read_bytes()))
    for name in FILES:
        if name != prior.name:
            save(ROOT / name, (HERE / name).read_bytes())
    save(prior, json.dumps(clean.RELEASES).encode())
    save(ROOT / 'checkout', str(HERE).encode())
    save(ROOT / 'mode', mode.encode())
    UNITS.mkdir(parents=True, exist_ok=True)
    def install(name, content):
        path = UNITS / name
        heading = '# Managed by PANOPT Stable\n'
        require(not path.is_symlink() and (not path.exists() or path.read_text().startswith(heading)),
                'Unit name already in use')
        save(path, (heading + content).encode())
    start = '%h/.local/state/panopt-installer/stable/'
    install('panopt-peer@.service', f"""[Unit]
Description=Share verified Panopt Coin archive on %I
[Service]
ExecStart=/usr/bin/python3 -I -B "{start}update.py" share %I
Restart=on-failure
RestartSec=60
NoNewPrivileges=yes
UMask=0077
[Install]
WantedBy=default.target
""")
    if mode == 'native':
        install(CLIENT, f"""[Unit]
Description=Panopt Coin native console
[Service]
ExecStart="{start}current/panopt"
KillSignal=SIGINT
KillMode=mixed
TimeoutStopSec=240
UMask=0077
[Install]
WantedBy=default.target
""")
    if mode == 'docker':
        install('panopt-update-request.service', f"""[Unit]
Description=Receive Panopt Coin update requests
[Service]
ExecStart=/usr/bin/python3 -I -B "{start}update.py" watch-docker
Restart=always
RestartSec=15
NoNewPrivileges=yes
UMask=0077
[Install]
WantedBy=default.target
""")
    install('panopt-stable.service', f"""[Unit]
Description=Update Panopt Coin from Stable
[Service]
Type=oneshot
ExecStart=/usr/bin/python3 -I -B "{start}update.py" check
TimeoutStartSec=90min
UMask=0077
""")
    install(TIMER, """[Unit]
Description=Check Panopt Coin Stable
[Timer]
OnStartupSec=5min
OnUnitInactiveSec=4h
RandomizedDelaySec=15min
Unit=panopt-stable.service
[Install]
WantedBy=timers.target
""")
    unit('daemon-reload')
    if mode == 'native':
        unit('enable', '--now', CLIENT)
    else:
        unit('enable', 'panopt-update-request.service')
        unit('restart', 'panopt-update-request.service')
    unit('enable', '--now', TIMER)
    unit('start', '--no-block', 'panopt-stable.service')
    print('Enabled Stable checks. Check progress with systemctl --user status panopt-stable.service')


def private(value):
    addr = ipaddress.IPv4Address(value)
    require(any(addr in ipaddress.ip_network(net) for net in
                ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16', '127.0.0.0/8')), 'Use a LAN address')
    return str(addr)


def from_peer(dest, digest):
    peers = ROOT / 'peers'
    if peers.is_file():
        for peer in peers.read_text().splitlines()[:6]:
            try:
                host = private(peer.strip())
                cmd('curl', '-q', '--noproxy', '*', '-fsS', '--max-time', '45',
                    '--connect-timeout', '3', '--max-filesize', str(160 * 1024**2),
                    '-o', dest, f'http://{host}:39876/{digest}')
                if clean.file_hash(dest) == digest:
                    return True
            except (ValueError, OSError, subprocess.SubprocessError):
                pass
    return False


def share(address):
    from http.server import BaseHTTPRequestHandler, HTTPServer

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            try:
                private(self.client_address[0])
                path = (ROOT / 'share').resolve(strict=True)
                require(path.parent == ROOT and re.fullmatch(r'panopt-linux-x64-[0-9.]+\.tar\.gz', path.name)
                        and re.fullmatch('/[0-9a-f]{64}', self.path) and self.path == '/' + clean.file_hash(path),
                        'No matching archive')
                with path.open('rb') as stream:
                    self.send_response(200)
                    self.send_header('Content-Length', str(path.stat().st_size))
                    self.end_headers()
                    shutil.copyfileobj(stream, self.wfile)
            except (OSError, ValueError):
                self.send_error(404)

    class Server(HTTPServer):
        def get_request(self):
            sock, addr = super().get_request()
            sock.settimeout(10)
            return sock, addr
    Server((private(address), 39876), Handler).serve_forever()


def main(args):
    os.umask(0o077)
    if args == ['watch-docker']:
        return watch_docker()
    if len(args) == 2 and args[0] == 'share':
        return share(args[1])
    ROOT.mkdir(parents=True, exist_ok=True)
    require(ROOT.resolve() == ROOT and ROOT.stat().st_uid == os.getuid(), 'Unsafe state path')
    lock = os.open(STATE, os.O_RDONLY)
    fcntl.flock(lock, fcntl.LOCK_EX)
    if len(args) == 2 and args[0] == 'enroll':
        return enroll(args[1])
    require(args in (['check'], ['retry']) and HERE == ROOT, 'Use update.py enroll native or enroll docker')
    if args == ['retry']:
        (ROOT / 'blocked').unlink(missing_ok=True)
    mode = (ROOT / 'mode').read_text()
    require(mode in ('docker', 'native'), 'Unknown installation mode')
    if mode == 'docker':
        require(cmd('docker', 'context', 'show') == 'default' and not os.getenv('DOCKER_HOST'),
                'Docker context changed')
    update(mode)


if __name__ == '__main__':
    main(sys.argv[1:])
