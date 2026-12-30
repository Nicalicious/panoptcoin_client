"""Run python3 tests/recovery.py on Linux x64 with a verified archive in the checkout.
Only temporary copies are changed. No Docker operations or network access.
"""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
name = (root / 'SHA256SUMS').read_text().split()[1]
source = root / name
if not source.is_file():
    raise SystemExit('Run sh install.sh verify first')


def check(success, mode='good', **env):
    result = subprocess.run(
        ['sh', 'install.sh', 'verify'],
        cwd=d,
        timeout=15,
        env=dict(os.environ, PATH=str(d) + ':/usr/bin:/bin', SOURCE=str(source), MODE=mode, **env),
        capture_output=True,
    )
    if (result.returncode == 0) != success:
        raise AssertionError((mode, result.stderr.decode()[:100]))
    assert not [p for p in d.glob('.panopt-download.*') if not p.name.endswith('.rejected')]


with tempfile.TemporaryDirectory() as tmp:
    d = Path(tmp)
    for item in ('install.sh', 'verify.sh', 'release.pem', 'SHA256SUMS', 'SHA256SUMS.sig'):
        shutil.copy(root / item, d)

    # The stub copies the verified local archive, even for a successful download.
    fake = d / 'curl'
    fake.write_text("""#!/bin/sh
echo called >> calls
for out do :; done
echo partial > "$out"
case "$MODE" in
  network) exit 7 ;;
  disk) exit 23 ;;
  cancel) kill -TERM "$PPID"; exit 1 ;;
  short) exit 0 ;;
  corrupt) cp "$SOURCE" "$out"; printf x | dd of="$out" conv=notrunc 2>/dev/null ;;
  *) cp "$SOURCE" "$out" ;;
esac
""")
    fake.chmod(0o700)

    target = d / name
    for error in ('network', 'disk', 'cancel', 'short', 'corrupt'):
        check(False, error)
        assert not target.exists()

    # Once verified, the cached archive should work without another curl call.
    check(True)
    assert target.exists()
    calls = (d / 'calls').read_bytes()
    check(True, 'network')
    assert calls == (d / 'calls').read_bytes()

    # Keep the original bytes until a verified replacement is available.
    target.write_bytes(b'unrecognized')
    check(False, 'network')
    assert target.read_bytes() == b'unrecognized'
    check(True)
    assert [x.read_bytes() for x in d.glob('*.rejected')] == [b'unrecognized']

    for file in ('SHA256SUMS', 'SHA256SUMS.sig', 'release.pem'):
        (d / file).write_bytes(b'invalid')
        check(False)
        shutil.copy(root / file, d)

    sentinel = d / 'untouched'
    target.rename(sentinel)
    target.symlink_to(sentinel)
    check(False)
    assert target.is_symlink() and sentinel.stat().st_size == source.stat().st_size
    target.unlink()

    import fcntl
    fd = os.open(d, os.O_RDONLY)
    fcntl.flock(fd, fcntl.LOCK_EX)
    check(False)
    os.close(fd)

    for cmd in ('uname', 'openssl', 'mv', 'mktemp'):
        stub = d / cmd
        stub.write_text('#!/bin/sh\nexit 1\n')
        stub.chmod(0o700)
        check(False)
        stub.unlink()
        assert not target.exists()
    check(True)
    print('Recovery, reuse, cancellation, failure injection, locking and tamper checks passed')
