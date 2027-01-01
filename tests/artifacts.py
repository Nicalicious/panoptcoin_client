"""Verify both Linux downloads and the Docker recipe offline. Use Python 3 and OpenSSL 3."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tarfile


ROOT = Path(__file__).resolve().parents[1]
PUBLIC_KEY = 'ca297aed7f4d449b485677a027ed50b4bba57300a5dae1b8bd477608bde0d32d'


def check(condition, message):
    if not condition:
        raise SystemExit('Mismatch: ' + message)


def read(path):
    return (ROOT / path).read_text(encoding='utf-8')


def digest(stream):
    value = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b''):
        value.update(chunk)
    return value.hexdigest()


def signed_file(folder, manifest, pattern):
    subprocess.run(
        ['openssl', 'pkeyutl', '-verify', '-pubin', '-inkey', 'release.pem',
         '-rawin', '-in', manifest, '-sigfile', manifest + '.sig'],
        cwd=ROOT, check=True,
    )
    raw = (ROOT / manifest).read_bytes()
    match = re.fullmatch(r'([a-f0-9]{64})  (' + pattern + r')\n', raw.decode('ascii'))
    check(match, manifest)
    expected, name = match.groups()
    path = folder / name
    check(path.is_file() and not path.is_symlink(), name)
    with path.open('rb') as stream:
        check(digest(stream) == expected, name)
    return path, expected


def inventory(path):
    rows = {}
    with tarfile.open(path, 'r:gz') as archive:
        for member in archive:
            if member.name == 'panopt' and member.isdir():
                continue
            check(member.name.startswith('panopt/'), 'archive root')
            name = member.name[len('panopt/'):]
            check(name not in rows and not set(name.split('/')) & {'', '.', '..'}, name)
            check(member.isfile() or member.isdir(), name)
            if member.isdir():
                rows[name] = None
            else:
                with archive.extractfile(member) as stream:
                    rows[name] = digest(stream)
        for notice in ('Core', 'native-Core', 'native-liblmdb', 'native-rapidjson',
                       'native-randomx', 'liblmdb-copyright', 'sodium', 'epee',
                       'connect.txt', 'pyinstaller/COPYING.txt'):
            check(archive.getmember('panopt/notices/' + notice).size > 0, notice)
    encoded = json.dumps(rows, sort_keys=True, separators=(',', ':')).encode()
    return hashlib.sha256(encoded).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('downloads', type=Path, nargs='?', default=ROOT)
    args = parser.parse_args()
    verifier = read('verify.sh')
    version = re.search(r'^version=([0-9.]+)$', verifier, re.M)[1]
    size = int(re.search(r'^size=([0-9]+)$', verifier, re.M)[1])
    with (ROOT / 'release.pem').open('rb') as key:
        check(digest(key) == PUBLIC_KEY and 'keyhash=' + PUBLIC_KEY in verifier, 'key')
    name = f'panopt-linux-x64-{version}.tar.gz'
    archive, checksum = signed_file(args.downloads, 'SHA256SUMS', re.escape(name))
    deb, deb_hash = signed_file(
        args.downloads, 'APT-SHA256SUMS',
        r'PanoptCoin-' + re.escape(version) + r'-[1-9][0-9]*-amd64\.deb',
    )
    check(archive.stat().st_size == size, 'archive size')
    releases = json.loads(read('release-inventory.json'))
    check(releases[version] == [checksum, inventory(archive)], 'cleanup inventory')
    guide = read('docs/VERIFICATION.md')
    for item in (checksum, deb_hash, name, deb.name, f'{size:,}', f'{deb.stat().st_size:,}'):
        check(item in guide, 'verification guide ' + item)
    for doc in ('README.md', 'CHANGELOG.md', 'docs/GALLERY.md', 'docs/REQUIREMENTS.md',
                'NOTICES.md', 'SECURITY.md'):
        check(version in read(doc), doc)
    check(deb.name in read('README.md'), 'Debian download')
    recipe = read('Dockerfile')
    check('!' + name in read('.dockerignore').splitlines(), 'Docker build context')
    check(f'COPY verify.sh release.pem SHA256SUMS.sig SHA256SUMS {name} /tmp/' in recipe
          and f'sh verify.sh && tar xzf {name} -C /opt' in recipe, 'verified Docker build')
    check('127.0.0.1:38795:38795' in read('compose.yaml'), 'local console')
    print('Verified both signed Linux downloads, inventory, Docker recipe and guides for', version)


if __name__ == '__main__':
    main()
