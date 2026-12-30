"""Check the public release against the checkout. Requires no credentials."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tarfile
from urllib.request import urlopen

root = Path(__file__).resolve().parents[1]


def require(ok, label):
    if not ok:
        raise SystemExit('Mismatch: ' + label)


def fetch(url, *, direct=False):
    with urlopen(url, timeout=45) as response:
        require(response.url.startswith('https://'), 'HTTPS')
        if direct:
            require(response.url == url, 'unexpected redirect from ' + url)
        return response.read()


def read(path):
    return (root / path).read_text(encoding='utf-8')


subprocess.run(['sh', 'verify.sh'], cwd=root, check=True)
version = re.search(r'^version=([0-9.]+)$', read('verify.sh'), re.M)[1]
filename = f'panopt-linux-x64-{version}.tar.gz'
digest, name = read('SHA256SUMS').split()
require(name == filename, 'filename')

import sys
sys.path.insert(0, str(root))
import cleanup

record = cleanup.RELEASES.get(version)
require(record and record[0] == digest, 'release cleanup inventory')
with tarfile.open(root / filename) as archive:
    # Match cleanup.inventory's relative paths and directory markers.
    # Members in the archive have an extra "panopt/" prefix.
    rows = {
        m.name[7:]: hashlib.sha256(archive.extractfile(m).read()).hexdigest() if m.isfile() else None
        for m in archive if m.name != 'panopt'
    }
    actual = hashlib.sha256(
        json.dumps(rows, sort_keys=True, separators=(',', ':')).encode()
    ).hexdigest()
    require(record[1] == actual, 'installed tree fingerprint')

repo = 'Nicalicious/panoptcoin_client'
release = json.loads(fetch('https://api.github.com/repos/' + repo + '/releases/latest'))
require(release['tag_name'] == 'v' + version, 'tag')
assets = {a['name']: a for a in release['assets']}
for n in ('SHA256SUMS', 'SHA256SUMS.sig', 'release.pem', filename):
    a = assets[n]
    expected = f'https://github.com/{repo}/releases/download/v{version}/{n}'
    require(a['browser_download_url'] == expected and a['size'] == (root / n).stat().st_size, n)
    require(a['digest'] == 'sha256:' + hashlib.sha256((root / n).read_bytes()).hexdigest(), n)
    if n != filename:
        require(fetch(expected) == (root / n).read_bytes(), n)

for path in ('README.md', 'CHANGELOG.md', 'docs/GALLERY.md', 'docs/VERIFICATION.md',
             'SECURITY.md', 'NOTICES.md'):
    require(version in read(path), path)
for path in ('Dockerfile', '.dockerignore'):
    require(filename in read(path), path)
require('sh verify.sh' in read('Dockerfile'), 'build verification')

key = subprocess.check_output(
    ['openssl', 'pkey', '-pubin', '-in', 'release.pem', '-outform', 'DER'], cwd=root
)[-32:].hex()
downloads = 'https://www.panoptcoin.com/downloads'
site = fetch(downloads, direct=True).decode()
for value in (digest, key):
    require(value in site and value in read('docs/VERIFICATION.md'), 'published trust material')


def linux_card(page, label, installer):
    match = re.search(r'<article id="linux">(.*?)</article>', page, re.S)
    require(match, label + ' Linux card')
    card = match[1]
    require('Version ' + version + '</p>' in card.split('<details>', 1)[0],
            label + ' Linux client version')
    primary = re.findall(r'<a class="client-button" href="([^"]+)"', card)
    require(primary == [installer], label + ' Linux installer link')
    return card


setup_path = '/downloads/websetup/linux-amd64/'
installer = 'PanoptCoin-WebSetup-amd64.deb'
updates = fetch('https://updates.panoptcoin.com/', direct=True).decode()
handoff = linux_card(updates, 'Updates', downloads + '#linux')
require(f'href="{downloads}#linux-help"' in handoff, 'Linux verification link')
card = linux_card(site, 'Downloads', setup_path + installer)
for item in ('websetup.json', 'SHA256SUMS.txt', 'SHA256SUMS.txt.threshold.json'):
    require(f'href="{setup_path}{item}"' in card, item)

setup_url = 'https://www.panoptcoin.com' + setup_path
manifest = json.loads(fetch(setup_url + 'websetup.json', direct=True))
require(manifest['target'] == 'linux-amd64' and manifest['channel'] == 'stable',
        'Linux installer channel')
payload = manifest['payload']
subprocess.run(['openssl', 'pkeyutl', '-verify', '-pubin', '-inkey', 'release.pem',
                '-rawin', '-in', 'APT-SHA256SUMS', '-sigfile', 'APT-SHA256SUMS.sig'],
               cwd=root, check=True)
deb_digest, deb = read('APT-SHA256SUMS').split()
require(re.fullmatch(r'PanoptCoin-' + re.escape(version) + r'-[1-9][0-9]*-amd64[.]deb', deb)
        and payload['sha256'] == deb_digest, 'signed Linux installer payload')
require(payload['version'] == version and payload['filename'] == deb and
        'sha256:' + payload['sha256'] == assets[deb]['digest'] and
        payload['bytes'] == assets[deb]['size'], 'Linux installer payload')
setup = manifest['installer']
require(setup['filename'] == installer and
        'Version ' + setup['version'] + ' ' in card.partition('<details>')[2],
        'Linux installer version')
data = fetch(setup_url + installer, direct=True)
require(len(data) == setup['bytes'] and hashlib.sha256(data).hexdigest() == setup['sha256']
        and setup['sha256'] in card, 'Linux installer bytes')

help_section = site.partition('id="linux-help"')[2].partition('</details>')[0]
require(f'href="https://github.com/{repo}/releases/tag/v{version}"' in help_section,
        'Linux release link')

with tarfile.open(root / filename) as package:
    for name in ('Core', 'randomx', 'liblmdb', 'rapidjson', 'qrcode', 'pyinstaller/COPYING.txt'):
        require(package.getmember('panopt/notices/' + name).size > 0, name)
print('Public Linux release, checkout, signing key and download pages agree:', version)
