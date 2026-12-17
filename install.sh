#!/bin/sh
set -eu
cd "$(dirname "$0")"
openssl pkeyutl -verify -pubin -inkey release.pem -rawin -in SHA256SUMS -sigfile SHA256SUMS.sig
file=panopt-linux-x64-0.3.6.tar.gz
if [ ! -f "$file" ]; then
  tmp=$(mktemp "./$file.XXXXXX")
  trap 'rm -f "$tmp"' EXIT
  curl --proto '=https' --proto-redir '=https' -fLSs "https://github.com/Nicalicious/panoptcoin_client/releases/download/v0.3.6/$file" -o "$tmp"
  mv "$tmp" "$file"
fi
sha256sum -c SHA256SUMS
case "${1:-docker}" in
  docker) docker compose -p panopt-client up --build -d ;;
  native)
    test "$(id -u)" -ne 0
    test "$(uname -m)" = x86_64
    . /etc/os-release
    test "$ID:$VERSION_ID" = debian:12
    umask 077
    target="$HOME/.local/opt/panopt-0.3.6"
    mkdir -p "$HOME/.local/opt"
    mkdir "$target"
    tar --no-same-owner -xzf "$file" -C "$target" --strip-components=1
    echo "Start with $target/panopt"
    ;;
  *) echo 'Choose docker or native' >&2; exit 2 ;;
esac
