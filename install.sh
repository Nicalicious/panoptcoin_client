#!/bin/sh
set -eu
cd "$(dirname "$0")"
. ./verify.sh
mode=${1:-docker}
case "$mode" in docker|native|verify|cleanup) ;; *) fail 'Use docker, native, cleanup or verify.';; esac
[ "$#" -le 1 ] || fail 'Choose one installation method.'
for dep in openssl sha256sum cmp stat flock mktemp mv uname; do
  command -v "$dep" >/dev/null || fail "Install $dep first."
done
[ "$(uname -s)" = Linux ] && [ "$(uname -m)" = x86_64 ] || fail 'Requires Linux x86-64.'
# Lock the checkout without creating, following or truncating a lock file.
exec 9< .
flock -n 9 || fail 'Another installation is running. Wait for it to finish.'
if [ "$mode" != verify ]; then
  # Also serialize different checkouts operated by the same local user.
  mkdir -p "$HOME/.local/state/panopt-installer" 2>/dev/null || fail 'Check home directory permissions.'
  exec 8< "$HOME/.local/state/panopt-installer"
  flock -n 8 || fail 'Another installation is running for this user.'
fi
tmp= stage=
cleanup() {
  if [ -n "$tmp" ]; then rm -f -- "$tmp"; fi
  if [ -n "$stage" ]; then rm -rf -- "$stage"; fi
}
trap cleanup EXIT
trap 'exit 130' INT HUP TERM
echo "Checking PANOPT $version release signature..."
authenticate
if [ "$mode" = cleanup ]; then
  # Existing native installs can reclaim old copies without reinstalling.
  exec python3 -I -B cleanup.py native "$version"
fi
case "$mode" in
  native)
    [ "$(id -u)" != 0 ] || fail 'Run native installation as a regular user.'
    [ -r /etc/os-release ] || fail 'Use Debian 12 or Docker.'
    . /etc/os-release
    [ "$ID:${VERSION_ID:-}" = debian:12 ] || fail 'Native installation requires Debian 12. Try Docker.'
    command -v tar >/dev/null || fail 'Install tar first.'
    target="$HOME/.local/opt/panopt-$version"
    [ ! -e "$target" ] && [ ! -L "$target" ] || fail 'Version already installed. Existing installation left intact.'
    ;;
  docker)
    docker compose version >/dev/null 2>&1 || fail 'Install Docker with Compose v2 or later.'
    docker compose -f compose.yaml -p panopt-client config -q 2>/dev/null || fail 'Check the Compose configuration.'
    ;;
esac
[ ! -L "$archive" ] || fail 'Remove the archive symlink from this checkout first.'
if valid "$archive"; then
  echo 'Reusing verified archive.'
else
  if [ -e "$archive" ]; then
    [ -f "$archive" ] && [ -r "$archive" ] || fail 'Move the unrelated or unreadable archive entry aside first.'
    echo 'Cached archive failed verification. Fetching a replacement and preserving the old file.'
  fi
  command -v curl >/dev/null || fail 'Install curl to download the archive.'
  tmp=$(mktemp "./.panopt-download.XXXXXXXX") || fail 'Check free space and checkout permissions.'
  echo "Downloading Linux $version over HTTPS..."
  curl -q --proto '=https' --proto-redir '=https' -fsL --connect-timeout 20 --max-time 900 --max-filesize "$size" \
    "https://github.com/Nicalicious/panoptcoin_client/releases/download/v$version/$archive" -o "$tmp" ||
    fail 'Download failed. Check connectivity, free space and permissions, then try again.'
  valid "$tmp" || fail 'Download did not match the signed release. Retry later or report a repeated mismatch.'
  if [ -e "$archive" ]; then
    backup="$tmp.rejected"
    ln -T -- "$archive" "$backup" 2>/dev/null || fail 'Cannot preserve the previous file. Move it aside and retry.'
    echo "Previous file retained as $backup. Inspect before deleting."
  fi
  mv -Tf -- "$tmp" "$archive" 2>/dev/null || fail 'Cannot publish the verified archive. Check directory permissions.'
  tmp=
fi
valid "$archive" || fail 'Archive changed before installation.'
case "$mode" in
  verify) echo "Verified Linux $version." ;;
  docker)
    echo 'Starting the local Docker services...'
    docker compose -f compose.yaml -p panopt-client up --build -d || fail 'Check Docker access, disk space and console port. Keep the volume and retry.'
    echo 'Allow startup to finish, then follow the console access instructions in README.md.'
    ;;
  native)
    umask 077
    mkdir -p "$HOME/.local/opt" 2>/dev/null || fail 'Check permissions in your home directory.'
    stage=$(mktemp -d "$HOME/.local/opt/.panopt.XXXXXXXX") || fail 'Cannot create installation staging directory.'
    tar --no-same-owner -xzf "$archive" -C "$stage" --strip-components=1 2>/dev/null &&
      [ -x "$stage/panopt" ] || fail 'Extraction failed. Check available storage and permissions.'
    mv -Tn -- "$stage" "$target" 2>/dev/null && [ ! -d "$stage" ] || fail 'Installation target unavailable. Existing files retained.'
    stage=
    echo "Start with ~/.local/opt/panopt-$version/panopt"
    ;;
esac
# Still under both installer locks. Never sweep on failed or verify-only runs.
if [ "$mode" != verify ]; then
  python3 -I -B cleanup.py "$mode" "$version" ||
    echo 'Installation succeeded. Previous versions retained where cleanup was unavailable.' >&2
fi
