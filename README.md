# PANOPT Coin for Linux

Run your own node, wallet service and HTTPS console on an x86-64 Linux computer. **Docker Compose is recommended.** The native option targets Debian 12. Both install the same 0.3.6 binaries. This repository contains installation files and screenshots. It does not contain the application source.

## Docker (recommended)

Install Docker Engine with Compose v2 or later, Git, OpenSSL 3, curl and CA certificates. Use a machine you control with a current Docker release. Start from a normal account with Docker access.

```sh
git clone https://github.com/Nicalicious/panoptcoin_client.git
cd panoptcoin_client
sh install.sh docker
docker compose -p panopt-client exec panopt /opt/panopt/panopt --show-certificate
docker compose -p panopt-client exec panopt /opt/panopt/panopt --show-access
```

The installer checks the signed SHA-256 list, downloads the bundle from GitHub and verifies it before building locally. Debian supplies system libraries. The container starts all three services with a persistent volume. No separate node, external wallet, registry account or port forwarding is required. Allow a minute for the first start before requesting the certificate and access code.

Open **https://127.0.0.1:38795** on this machine. Compare the certificate SHA-256 fingerprint in your browser with the terminal output before trusting the locally generated certificate. Stop if they differ. Enter the console code, then choose **Wallet** to create or open a wallet. Your wallet password is separate. Back up the wallet before receiving funds. Allow space and time for the blockchain to synchronize. Mining is optional and starts off.

Keep the console local. Do not publish its port or share passwords, access codes, recovery phrases, wallet files or the data volume. The console is available to the host and the private Compose network. Do not attach other applications to that network.

Stop with `docker compose -p panopt-client stop`, resume with `docker compose -p panopt-client start`. For updates, back up your wallet first, then use `git pull --ff-only` and `sh install.sh docker`. Preserve the project name and volume. **Never run down -v or prune this volume.** For a failed start, check for a port conflict, free disk space and the container status with `docker compose -p panopt-client ps -a`. Docker log recording is disabled.

## Native Debian 12

Install Git, curl and OpenSSL 3. From the cloned repository, inspect packages.txt before installing dependencies.

```sh
sudo apt-get update
xargs sudo apt-get install -y --no-install-recommends < packages.txt
sh install.sh native
~/.local/opt/panopt-0.3.6/panopt
```

Leave the terminal running. From a second terminal use the same executable with `--show-certificate` and `--show-access`. Follow the browser steps above. Press Ctrl+C and wait for shutdown before upgrading. The installer refuses to overwrite an existing version directory. Data stays in `~/.local/share/panopt-client`. Native and Docker installations use separate storage and share the same port. Choose one.

## Verify the download

Check the SHA-256 value against the [official download page](https://www.panoptcoin.com/downloads#linux-help). The raw Ed25519 public key is `c129c4f18fb41d380661c14ea9dd8620af8ac15231842312f4ce54f36245652d`. Check it against an independently trusted copy before running the installer. For manual verification download the archive from Releases into the repository folder and run

```sh
openssl pkey -pubin -in release.pem -outform DER | tail -c 32 | od -An -tx1
openssl pkeyutl -verify -pubin -inkey release.pem -rawin -in SHA256SUMS -sigfile SHA256SUMS.sig
sha256sum -c SHA256SUMS
```

Stop if any verification fails. Third-party notices are included under panopt/notices in the archive.

## Console layout

![Wallet](screenshots/wallet.png)

![Send and receive](screenshots/payments.png)

![Maintenance](screenshots/maintenance.png)
