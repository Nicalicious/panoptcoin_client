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


def fetch(url):
    with urlopen(url,timeout=45) as response:
        require(response.url.startswith('https://'), 'HTTPS')
        return response.read()


def read(path):
    return (root/path).read_text(encoding='utf-8')


subprocess.run(['sh','verify.sh'],cwd=root,check=True)
version = re.search(r'^version=([0-9.]+)$',read('verify.sh'),re.M)[1]
filename = f'panopt-linux-x64-{version}.tar.gz'
digest, name = read('SHA256SUMS').split()
require(name == filename, 'filename')
import sys
sys.path.insert(0, str(root))
import cleanup
record = cleanup.RELEASES.get(version)
require(record and record[0] == digest, 'release cleanup inventory')
with tarfile.open(root / filename) as archive:
    rows = {m.name[7:]: hashlib.sha256(archive.extractfile(m).read()).hexdigest() if m.isfile() else None
            for m in archive if m.name != 'panopt'}
    actual = hashlib.sha256(json.dumps(rows, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    require(record[1] == actual, 'installed tree fingerprint')
repo = 'Nicalicious/panoptcoin_client'
release = json.loads(fetch('https://api.github.com/repos/'+repo+'/releases/latest'))
require(release['tag_name'] == 'v'+version, 'tag')
assets = {a['name']:a for a in release['assets']}
for n in ('SHA256SUMS','SHA256SUMS.sig','release.pem',filename):
    a = assets[n]
    expected = f'https://github.com/{repo}/releases/download/v{version}/{n}'
    require(a['browser_download_url']==expected and a['size']==(root/n).stat().st_size,n)
    require(a['digest']=='sha256:'+hashlib.sha256((root/n).read_bytes()).hexdigest(),n)
    if n!=filename:
        require(fetch(expected)==(root/n).read_bytes(),n)
for path in ('README.md','CHANGELOG.md','docs/GALLERY.md','docs/VERIFICATION.md','SECURITY.md','NOTICES.md'):
    require(version in read(path),path)
for path in ('Dockerfile','.dockerignore'):
    require(filename in read(path),path)
require('sh verify.sh' in read('Dockerfile'),'build verification')
key = subprocess.check_output(['openssl','pkey','-pubin','-in','release.pem','-outform','DER'],cwd=root)[-32:].hex()
site = fetch('https://www.panoptcoin.com/downloads').decode()
for value in (digest,key):
    require(value in site and value in read('docs/VERIFICATION.md'), 'published trust material')
for page in (site,fetch('https://updates.panoptcoin.com/').decode()):
    card = page.split('id="linux"',1)[1].split('</article>',1)[0]
    require(version in card and repo in card, 'Linux card')
with tarfile.open(root/filename) as package:
    for name in ('Core','randomx','liblmdb','rapidjson','qrcode','pyinstaller/COPYING.txt'):
        require(package.getmember('panopt/notices/'+name).size>0,name)
print('Public Linux release, checkout, signing key and download pages agree:',version)
