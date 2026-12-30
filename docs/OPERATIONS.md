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

## Updating

Review [Linux releases](../CHANGELOG.md) first. Stop active mining, verify the backup and keep the old version available. From the original checkout, run `git pull --ff-only`. Review the changes, check the release key again and run `sh install.sh verify`. The installer makes one attempt per invocation. An interrupted download can be retried. After any interruption check the running version before continuing.

**Docker** — Run `sh install.sh docker`. Keep the same project and volume. Verify the certificate, version, address and synchronization. If replacement fails, check container status and free space. Never delete the volume to restart an installation.

**Native** — Press Ctrl+C and wait for shutdown. Install the new dependencies and run `sh install.sh native` as the original user. Launch the new path printed on completion. Existing version directories are protected. Data stays under ~/.local/share/panopt-client. Never run two processes against that directory.

Only revert binaries after confirming storage compatibility. Where compatibility is unknown, preserve the original data and restore a verified backup separately. A version update cannot recover a lost password.
