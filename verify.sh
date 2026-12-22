#!/bin/sh
# Run from the release directory. Used by both the installer and Docker build.
set -eu
version=0.3.30
archive=panopt-linux-x64-$version.tar.gz
size=49984519
keyhash=ca297aed7f4d449b485677a027ed50b4bba57300a5dae1b8bd477608bde0d32d
fail() { echo "PANOPT: $*" >&2; exit 1; }
digest() { sha256sum < "$1" 2>/dev/null || fail 'Cannot read release file.'; }
authenticate() {
  for item in release.pem SHA256SUMS SHA256SUMS.sig; do
    [ -f "$item" ] && [ ! -L "$item" ] || fail 'Missing release file or unsafe link. Restore the release files.'
  done
  [ "$(digest release.pem)" = "$keyhash  -" ] || fail 'Unexpected release key. Stop and check the official downloads page.'
  openssl pkeyutl -verify -pubin -inkey release.pem -rawin -in SHA256SUMS -sigfile SHA256SUMS.sig >/dev/null 2>&1 ||
    fail 'Signature verification failed. Check OpenSSL 3 and restore the signed release files.'
  read -r expected rest < SHA256SUMS || fail 'Incomplete manifest.'
  case "$expected" in *[!a-f0-9]*|'') fail 'Invalid checksum format.';; esac
  [ "${#expected}" = 64 ] && printf '%s  %s\n' "$expected" "$archive" | cmp -s - SHA256SUMS ||
    fail 'Wrong Linux release or archive name.'
}
valid() {
  [ -f "$1" ] && [ ! -L "$1" ] && [ "$(stat -c %s "$1")" = "$size" ] &&
    [ "$(digest "$1")" = "$expected  -" ]
}
if [ "${0##*/}" = verify.sh ]; then
  authenticate
  valid "$archive" || fail 'Archive verification failed.'
  echo "Verified Linux $version."
fi
