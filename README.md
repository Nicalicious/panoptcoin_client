<p align="center"><img src="screenshots/mark.png" width="88" alt="PANOPT gold eye"></p>

# PANOPT Coin for Linux

**PNPT · Linux x64 · [0.3.96 release files](https://github.com/Nicalicious/panoptcoin_client/releases/tag/v0.3.96)**

Run a self-hosted cryptocurrency wallet, validate payments on your own blockchain node and optionally mine with your CPU. Your wallet keys stay under your control. No PANOPT account, paid service or dedicated GPU is required.

[Website](https://www.panoptcoin.com/) · [User manual](https://www.panoptcoin.com/manual) · [Install](#linux-desktop) · [Check the download](docs/VERIFICATION.md) · [Official downloads](https://www.panoptcoin.com/downloads#linux-help) · [Support](SUPPORT.md) · [Security](SECURITY.md)

![Basic desktop home with illustrative balances](screenshots/overview.png)

*Illustrative 0.3.83 desktop. All balances, addresses, blocks, worker names and performance figures in this guide are synthetic. Never send funds to an example address or QR code.*

## Network and bandwidth

On a local node, open **Settings → Network → Bandwidth**. Upload and download are independent and default to uncapped on the bundled node. Enter a positive Mbps value to set a limit. The display shows the effective whole KiB/s rate. LAN and forwarded node traffic share the limits. Fleet, RPC, direct downloads and helper overhead are separate.

Expert mode offers 4–16 outbound internet peers, initially eight. With local discovery enabled, up to four LAN connections have separate capacity. Restart the node to apply peer changes. Public listening is optional. The app does not change your firewall. A connected LAN or seed alone cannot verify internet diversity. Overlapping routes may show a verified minimum.

Existing network preferences take priority over these defaults. Peer
settings are independent of **Browser Access**. In Docker the console
does not edit network preferences. Stop the container before editing
`network-settings.json` in the private `/data` volume, then restart it.
The supplied Compose file publishes only the console on host loopback.

### Choose how the node connects

Panopt uses direct connections by default. A direct attempt can reveal your
IP address to a peer. In 0.3.96, an old SOCKS5 port or a previous **Automatic**
setting leaves Tor backup off. An existing **Tor only** choice stays in effect.

- To allow a backup, open **Settings → Network** and select **Allow Tor as a
  backup**. Check the port in **Advanced routing**, save and restart Panopt.
  After two minutes without an internet or LAN peer, the node can retry a
  failed public peer through a local Tor service. A failed backup waits at
  least a minute before retrying. A direct connection retires the backup.
  Clear the checkbox and save to stop an active backup immediately.
- To require Tor, choose **Tor only** in **Advanced routing**, check the port,
  save and restart. Until restart, your existing route stays active. In
  Tor-only mode the node waits if the listener is unavailable. LAN discovery,
  inbound peers, Connect and automatic bootstrap pause. If the node has no
  saved contacts, supply a reachable public peer IP address and port.

Supply your own running Tor service. Its SOCKS5 port is usually 9050 or
9150 with Tor Browser open. A responding port alone cannot confirm a working
Tor circuit. Browser Access, Fleet and HTTPS update checks use separate
connections. Downgrading to 0.3.95 restores its earlier **Automatic** behavior.

For a headless installation, stop Panopt and use the profile owner's account.
Keep existing preferences in `~/.local/share/panopt-client/network-settings.json`
or the Docker volume's `/data/network-settings.json`. To require Tor before
first launch, set `"tor": true` and `"tor_port": 9050` using your actual port.
To allow backup instead, set `"tor": false`, check the port, then run
`./panopt --tor-backup on` from the installation directory. Run
`./panopt --tor-backup off` to revoke permission. The Debian executable is
`/opt/panopt-coin/panopt`. Editing the settings file can require fresh consent.

For Docker, use `docker compose -p panopt-client run --rm --no-deps panopt --tor-backup on`
with the original Compose project and profile volume while the service is
stopped. Use `off` to revoke permission. Restart Panopt after changing these
settings. Docker needs the listener on `127.0.0.1` inside the container's
network namespace. Keep SOCKS and RPC ports private.

## Linux desktop

[Download Panopt Coin 0.3.96 for x86-64 (.deb)](https://github.com/Nicalicious/panoptcoin_client/releases/download/v0.3.96/PanoptCoin-0.3.96-1-amd64.deb)

The package manager shows `0.3.96-1`. The desktop shows `0.3.96`.
Back up your wallet before upgrading.

1. Check the [signed desktop checksum](docs/VERIFICATION.md). Close any existing PANOPT console on this computer.
2. Open the package in your software installer and choose Install.
3. Open **Panopt Coin** from Applications. The desktop window starts a local node and connects to your console. Unlock or create your wallet there.

The original launcher was tested under virtual displays on Debian 12, Debian 13 and Ubuntu 24.04 amd64. Linux Mint has not been tested directly. If your file manager opens an archive viewer, use **Open With** to choose a package installer. A terminal alternative is `sudo apt install ./PanoptCoin-0.3.96-1-amd64.deb`.

New installations include automatic Stable updates from the signed APT repository at https://updates.panoptcoin.com/apt/. If you installed the original 0.3.32 package, close the app and [enable updates once](https://www.panoptcoin.com/linux#automatic-updates).

On systemd desktops the timer checks after startup and about every four hours. For the first upgrade from an older launcher, close Panopt Coin before the timer runs. Future updates can download while the app is open. When idle, the app offers a one-minute restart countdown and a 15-minute postponement. Package holds are respected. To stop the timer, run `sudo systemctl disable --now panopt-coin-update.timer`. Regular system upgrades can still update the app. To hold the version, use `sudo apt-mark hold panopt-coin` and later `sudo apt-mark unhold panopt-coin`.

For remote schedules, open **My Fleet → Fleet permissions** on each miner,
enable remote scheduling and save limits. On the manager or an authorized
member, select the miner and open **Schedule**. Android Fleet Pro users with
adjustment access can choose **Edit mining schedule**. Days and hours follow
the selected miner’s clock. Overnight windows use the day they start.
This permission defaults to off. Saving keeps stopped miners stopped.

For local scripting, open **Expert → Settings → Local scripting · Advanced**. See the [API guide and signed installation example](https://panoptcoin.com/how-to#api). A setup token can redirect future mining rewards. Grant it only when needed, then revoke it. Use a public payout address and compare the pairing code on both devices.

In the installed desktop, open **Settings → Launch preferences**. Select **Start Panopt when I sign in to Linux** to open the app at graphical login. Select **Start mining when Panopt opens** independently, then save. Mining waits for a synchronized node and uses the saved payout, CPU limits and schedule. Both choices start off. Sign-in startup is separate from the headless server service. Use only one launcher per profile.

The desktop app shares the native user data directory at `~/.local/share/panopt-client`. Docker storage is separate. Removing the package preserves your user data. Back up the wallet separately.

<a id="docker-recommended"></a>

## Wallet QR import on Android

Open **Link phone** in your trusted HTTPS console. Choose one wallet and use
a separate backup passphrase. On Android 0.1.90, open **Import wallet** and
scan the encrypted QR sequence. Keep the QR images and passwords private.
Linux needs no new listener or firewall exception for these frames. The
encrypted backup file remains available for larger wallets.

## Web GUI on a desktop

In the local window, open **Settings → Browser Access** and enable access on a trusted LAN.
Select the HTTPS address to open the Web GUI. Compare the SHA-256 fingerprint before signing in.
**Show access code** reveals the current code for 30 seconds. **Reset access code** changes it and
signs out other browsers. Disabling Web GUI keeps the local
window running. The same setting is available to the Windows desktop. The macOS changes await
Apple qualification. If a system service already runs the application, use the existing profile
owner to run `/opt/panopt-coin/panopt --lan-console auto` instead of starting another service.

In **My Fleet**, select an online member's private IP to open its HTTPS login in your browser.
Enable Web GUI on that miner first. Check its address and certificate fingerprint before entering
the miner's own code. Fleet pairing does not sign you in. Offline members have no link.

Native CPU is the percentage of the host used by Panopt and its child processes. RAM is their
resident memory. CPU needs two samples. Fleet shows zero after an observed mining start. Missing
or unverified session data stays unavailable. Node output is processed in memory and never logged.

## Optional HTTPS access on a headless Debian host

Install the signed package, then run `panopt-coin-server enable` as the Linux user who owns the
existing PANOPT profile. Close the desktop window first. The command configures the user service
and prints the detected URL, for example `https://192.168.1.50:38795/`. For boot before login an
administrator can enable lingering for that user with `loginctl enable-linger USER`. Limit inbound
TCP 38795 to trusted networks using the host firewall. There is no per-PC allowlist.

Use `panopt-coin-server status` to check the URL and compare the certificate SHA-256 fingerprint
with the one shown by your browser before entering a code. The certificate is self-signed.
Run `panopt-coin-server --show-access` as the same user to retrieve the initial code. Keep it
private. A password you set in the console replaces the initial code.

Auto mode prefers the default route on a private IPv4 LAN. On a multi-interface server use
`panopt-coin-server enable 192.168.1.50` with the desired local private address. Auto mode follows
address changes and replaces the certificate when the address changes or expiry is within 30 days.
Recheck the fingerprint after replacement. No address means the LAN listener waits. The local
console remains on loopback. `panopt-coin-server disable` stops the service and disables LAN
access without removing the profile. To use LAN with the running native desktop instead, run
`/opt/panopt-coin/panopt --lan-console auto` and use `off` to revert. Default installs stay
local. Docker keeps its container settings. Wallet, daemon and automation interfaces stay local.

## Docker for servers

One container runs the node, wallet service and local HTTPS console. It builds locally from the signed release. No other PANOPT server to set up. Check [hardware and storage](docs/REQUIREMENTS.md) before starting.

Use a trusted Linux x86-64 host with Docker Engine, Compose v2 or newer, Git, curl, CA certificates, OpenSSL 3, util-linux, diffutils and GNU coreutils. Use a current patched Docker release. Prefer Engine 28 or newer for loopback isolation. Run as a user with permission to use Docker.

```sh
git clone https://github.com/Nicalicious/panoptcoin_client.git
cd panoptcoin_client
```

Before running code, check the repository URL and [compare the signing key](docs/VERIFICATION.md) with the official download page. Then run

```sh
sh install.sh docker
docker compose -p panopt-client ps
```

To rebuild a manually managed installation, use the same checkout,
project name and volume. Back up the wallet, close any active wallet
operations, run `git pull --ff-only` and review the changes. Check the
signing key again and rerun `sh install.sh docker`. The build verifies the
native archive before unpacking it. Enrolled installations should use
[automatic updates](#automatic-updates-for-native-and-docker).

Allow about a minute for services to start. In a private terminal on the host, run

```sh
docker compose -p panopt-client exec panopt /opt/panopt/panopt --show-certificate
docker compose -p panopt-client exec panopt /opt/panopt/panopt --show-access
```

Open **https://127.0.0.1:38795** on that computer. Compare the certificate’s SHA-256 fingerprint with the first command before trusting the local certificate. Stop if they differ. Enter the private access code from the second command. [Using a remote host?](docs/OPERATIONS.md#remote-access)

**Never use `docker compose down -v` or prune the data volume. This can permanently destroy wallets.** Keep an independently verified encrypted backup outside the host.

## Native Debian 12

For Debian 12 x86-64 without Docker, use the same clone and key check above. Inspect [packages.txt](packages.txt) first. Install the prerequisites listed above except Docker and Compose, plus tar and gzip.

```sh
sudo apt-get update
xargs sudo apt-get install -y --no-install-recommends < packages.txt
sh install.sh native
~/.local/opt/panopt-0.3.96/panopt
```

Leave it running. In a second terminal, get the fingerprint and code, then follow the same browser steps.

```sh
~/.local/opt/panopt-0.3.96/panopt --show-certificate
~/.local/opt/panopt-0.3.96/panopt --show-access
```

Choose one installation method. They use separate data directories and the same port.

## Update from Settings

In Settings, choose Check for updates, then Update and restart when a new Stable version is available. Debian desktop users may see a system authorization prompt. Native and Docker users need automatic updates enabled. For Docker, repeat enrollment once with the updated checkout to enable the button.

## Automatic updates for native and Docker

From your original checkout, run **one** command as the installing user. Close the manual native console first. Leave the Docker container running.

- Native Debian 12 — `git pull --ff-only && python3 -I -B update.py enroll native`
- Docker Compose — `git pull --ff-only && python3 -I -B update.py enroll docker`

Back up first. Enrollment starts a user service for native installs and checks Stable immediately for both methods. Updates restart the console. See [requirements, rollback and internet peer sharing](docs/OPERATIONS.md#automatic-updates).

## Your first wallet

1. Open **Wallet → Create a wallet**. Choose a unique password and store it separately from your backup. The console code only grants console access.
2. Select **Back up wallet**, choose an encrypted backup, then use **Verify backup**. [Practice recovery](docs/OPERATIONS.md#wallet-recovery) before relying on the wallet.
3. Let the node verify blocks and the wallet scan them. A partial balance can change during synchronization.
4. In **Payments**, enter an address and amount such as **.90** to preview the fee. Select **Max** to send the available balance after fees. Choose Basic or Expert during setup. Follow the quick tour without opening a wallet. Check individual Max transfers in Activity. Canceling Max clears the calculated amount. Fleet membership changes now follow the manager. Removing a miner clears its old phone permissions. A returning miner needs fresh approval. Review the destination, amount and total before confirming. Recover an interrupted Max payment in Activity or tap Max again for the same recipient. Review the original transaction and fee before retrying.

## CPU mining

![Expert mining controls](screenshots/mining.png)

On Home, hover over **Connectivity** or **Network diversity**, focus it with the keyboard or tap it to see what the reading means.

**Network diversity** shows how many public network groups your node can distinguish on outgoing connections. **Limited visibility** means it can verify fewer than two groups. A synced node can still show this label. Different groups can share an operator.

Connect supports return connections between compatible peers behind different routers. Update both sides to 0.3.88 or later to use this path. The tracker introduces peers. Traffic flows directly between them when their routers allow it.

Panopt remembers confirmed public contacts across restarts. If the default
discovery services are unavailable, ask an independent operator for a current
contact file for the matching network. Save it as `peer-contacts.json` in
`~/.local/share/panopt-client` or the Docker `/data` volume. You can also
supply up to eight files named `peer-sources/1.json` through `peer-sources/8.json`.
Replace each file atomically. The running mesh checks for changes about once a
minute. A fresh node needs at least one reachable introduction.

To disable the default introduction and bootstrap services, set
`PANOPT_DISABLE_CONNECT=1` and `PANOPT_DISABLE_BOOTSTRAP=1` before launch.
The node still verifies blocks. These settings leave software update checks
enabled.

Mining is off initially. Once synchronized, select **Mining**, check your payout address, choose a modest thread count and CPU limit, then start. RandomX CPU mining uses electricity and memory. Hash rate measures work. Rewards depend on finding blocks and are never guaranteed.

Open **My Fleet** in Basic or Expert mode. On the computer you want to control, open **Fleet permissions** on a worker or **Member permissions** on the manager. Enable **Allow Fleet members to start, stop and adjust this miner**, set the CPU and thread limits, then select **Save limits**.

Keep the manager online. On another paired computer, open **My Fleet** and use the controls on the miner’s row. Only the manager can request payout changes, and the miner must allow those separately. The standard Docker setup publishes only the local console. It does not configure cross-host Fleet networking.

[See Home, Mining and My Fleet](docs/GALLERY.md) · [Mining guide](https://www.panoptcoin.com/mining) · [Explore blocks](https://www.panoptcoin.com/core)

## Keep your installation safe

- [Start, stop, update and recover](docs/OPERATIONS.md) · [Wallet guide](https://www.panoptcoin.com/wallet-guide)
- [Requirements and measurements](docs/REQUIREMENTS.md) · [Installation help and FAQ](SUPPORT.md)
- [Linux changes](CHANGELOG.md) · [Release notes](https://www.panoptcoin.com/patch-notes) · [Documentation](https://www.panoptcoin.com/documentation)
- [Security and transparency](https://www.panoptcoin.com/transparency) · [Report privately](SECURITY.md) · [Contribute](CONTRIBUTING.md)

## Release scope

This repository contains public Linux installation files, deployment configuration, verification material and documentation. Application source is maintained separately while preparation for a reviewed public source release continues. See [roadmap](ROADMAP.md) and [licensing and notices](NOTICES.md).

This is alpha software. Use disposable test wallets while evaluating it. Independent security review, reproducible builds and wider hardware validation remain open. No guarantee of anonymity, exchange availability or financial return is made.


## Update storage

Use the current checkout and run the installer as your normal user. Python 3.9 or newer enables automatic cleanup after installation. Run `sh install.sh cleanup` to check existing native installations without reinstalling.

The installer checks every listed release in the checkout and ~/.local/opt. It keeps the current release and the newest verified older release for each type of file. It skips newer, busy, modified or unidentified programs. Historical fingerprints cover released Linux x64 archives starting with 0.3.6. Running with an older checkout cannot remove newer versions.

Docker cleanup checks Compose ownership, the running container and the image build history. The previous image gets a panopt-client-rollback tag. Other tags and images referenced by containers are protected. This does not prune shared build cache or volumes. Wallet data, blockchain storage and the peer update cache are outside the cleanup inventory.

## Moving an existing checkout

If Git reports unrelated histories, keep the existing checkout and its data. Clone the current repository into a separate directory. Compare local settings before switching. For Docker, retain the original Compose project name and volume mappings. Never delete a wallet or run `docker compose down -v` to fix a Git update. Installed desktop packages can continue using [normal updates](https://www.panoptcoin.com/linux#manual-updates).
