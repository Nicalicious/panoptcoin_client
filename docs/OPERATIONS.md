# Running the Linux console

[Install](../README.md#docker-recommended) · [Troubleshooting](../SUPPORT.md) · [Verify files](VERIFICATION.md)

## Docker lifecycle

From the original checkout, use the same project name every time. Run only the line for the action you need.

```sh
docker compose -p panopt-client ps -a
docker volume inspect panopt-client_client --format '{{.Name}}'
docker compose -p panopt-client stop
docker compose -p panopt-client start
docker compose -p panopt-client restart
```

To remove the container and project network while keeping the named volume, back up first and run `docker compose -p panopt-client down`. Reinstall from the same release with the same project name. Check the wallet list before creating a new wallet. If it looks empty, stop and confirm the volume and Docker context.

**Adding -v to down can erase your wallet, settings and blockchain.** Volume deletion, pruning, disk failure or losing the host can have the same effect. A volume is not a backup. Never share the volume or attach other applications to the project network.

The application runs as UID 12001 with no Linux capabilities and no privilege escalation. The image filesystem is read-only. The private volume at /data holds persistent state. Temporary storage is limited to 96 MiB and cleared on replacement. Compose allows four minutes for graceful shutdown. Avoid forced kills. The base image is pinned by digest. Debian packages come from the configured repositories at build time, so rebuilds can differ. Only explicitly listed release inputs enter the Docker build context.

## Remote access

Loopback always means the computer running the browser. For a headless host, use an authenticated SSH connection you already control. Verify the server host key independently first. Set an SSH host alias named panopt-host in your own configuration. On the browser machine with local port 38795 free, run

```sh
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:38795:127.0.0.1:38795 panopt-host
```

Keep the tunnel running. Get the console certificate fingerprint and access code on the server using the installation instructions. Use https://127.0.0.1:38795 locally and compare the fingerprint. Never disable TLS checks or expose the console or RPC ports on the Internet. If your browser cannot verify or display the certificate, stop and ask for help. See [Docker port publishing](https://docs.docker.com/engine/network/port-publishing/) for the loopback caveat on older engines.

## Wallet recovery

Back up in Wallet before every upgrade. Prefer the encrypted .panoptbackup bundle. Store the file offline and keep the backup password separately. Use Verify backup and test a restore on an isolated installation. Compare the receiving address privately and wait for the scan to finish. Never upload the file to a support channel. A single .keys export has a different scope. Preserve the original files until you have checked the restored wallet and payment history.

If interrupted during a payment, inspect Transactions before retrying. Do not resend just because the browser disconnected. Lock the wallet and console separately when finished. Configure inactivity locking in Maintenance.

## Automatic updates

In Settings, choose Check for updates, then Update and restart when a new Stable version is available. Debian desktop users may see a system authorization prompt. Native and Docker users need automatic updates enabled. For Docker, repeat enrollment once with the updated checkout to enable the button. The Docker request service watches for a local signal inside the standard container. It can only start the existing Stable updater. The Docker socket stays on the host. The updated listener reports the held release and whether the Stable service has stopped. Refresh enrollment and use a client with this support to see rollback details in Settings. A normal check leaves the hold in place. After the restart, sign in again if asked.

Use the [enrollment command](../README.md#automatic-updates-for-native-and-docker) for your installation. Use a trusted checkout with the original installer files, a systemd user session, Python 3.9 or newer, curl, gpgv and OpenSSL 3. Use the default local Docker context and the stock panopt-client project. Customized deployments should keep their existing upgrade procedure. The service checks at enrollment, after user manager startup and approximately every four hours. On always-on servers, use `loginctl enable-linger "$USER"` if permitted so the user manager stays running after logout.

Native enrollment selects the highest recognized unmodified installation in ~/.local/opt and starts panopt-native.service. Use `systemctl --user stop panopt-native.service` or `systemctl --user start panopt-native.service` instead of launching the versioned executable. Docker keeps the original panopt-client_client volume. Updates briefly interrupt the console and mining. A locked wallet may need unlocking again. Back up before enrolling.

- Schedule — `systemctl --user list-timers panopt-stable.timer`
- Check now — `systemctl --user start panopt-stable.service`
- Logs — `journalctl --user -u panopt-stable.service -n 40`
- Pause — `systemctl --user disable --now panopt-stable.timer`
- Resume — `systemctl --user enable --now panopt-stable.timer`

The updater authenticates the Stable version through the signed APT index and verifies the matching signed Linux checksum and archive. It uses a local copy of the installer tools. It never pulls executable scripts during scheduled checks. If a future release changes system requirements or the build recipe, review the release notes and rerun enrollment. Keep the checkout for manual operations.

A failed startup triggers an attempt to restore the previous program or image and holds the failed version. After reviewing the logs and resolving the issue, run `python3 -I -B ~/.local/state/panopt-installer/stable/update.py retry`. Recovery never rewinds wallet or blockchain data. If storage compatibility is uncertain, stop and restore a verified backup separately. Cleanup retains a previous recognized version and skips unknown, modified or busy files. Shared Docker build cache is left alone.

### Internet update sharing

Starting with Linux 0.3.33, enrolled native and Docker clients can share Linux archives over PANOPT Connect. From the original checkout, rerun the enrollment command once to refresh an older updater. The first upgrade from 0.3.32 can still use HTTPS. No manual peer addresses or forwarded console ports are needed. The desktop package uses APT and can prefetch through a running client.

Peers see each other's network addresses. Only public release bytes are shared. The signed Stable index authenticates the chunk hashes. The updater verifies the complete archive and falls back to the regular download if a peer fails. Windows and Linux use the same protocol and request different package hashes.

### Optional LAN sharing

On a trusted LAN only, replace 192.168.1.20 with the enrolled seed computer's LAN address. Run `systemctl --user enable --now panopt-peer@192.168.1.20.service` on that computer after its first successful check. On a second enrolled computer, put the seed address alone on a line in `~/.local/state/panopt-installer/stable/peers`. Up to six addresses are tried. The seed serves the current public archive by SHA-256 over HTTP on TCP 39876. Restrict access to trusted peers. Never forward this port to the internet. Downloads still need the signed online metadata. A missing or invalid peer copy falls back to HTTPS. Stop sharing with `systemctl --user disable --now panopt-peer@192.168.1.20.service`.

## Updating

For manual installations only. Pause scheduled checks and stop the native service before switching methods.

Review [Linux releases](../CHANGELOG.md) first. Stop active mining, verify the backup and keep the old version available. From the original checkout, run `git pull --ff-only`. Review the changes, check the release key again and run `sh install.sh verify`. The installer makes one attempt per invocation. An interrupted download can be retried. After any interruption check the running version before continuing.

**Docker** — Run `sh install.sh docker`. Keep the same project and volume. Verify the certificate, version, address and synchronization. If replacement fails, check container status and free space. Never delete the volume to restart an installation.

**Native** — Press Ctrl+C and wait for shutdown. Install the new dependencies and run `sh install.sh native` as the original user. Launch the new path printed on completion. Existing version directories are protected. Data stays under ~/.local/share/panopt-client. Never run two processes against that directory.

Only revert binaries after confirming storage compatibility. Where compatibility is unknown, preserve the original data and restore a verified backup separately. A version update cannot recover a lost password.
