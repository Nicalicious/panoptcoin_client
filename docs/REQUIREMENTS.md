# Linux compatibility and sizing

| Component | Requirements for 0.3.96 |
|---|---|
| CPU | Linux x86-64. No dedicated GPU required. Minimum and recommended cores, CPU generation and instruction-set coverage beyond the test hosts remain unverified. |
| Docker | Linux with Engine and Compose v2 or later. Prefer a patched Engine 28+ for loopback isolation. Minimum supported Engine version pending. |
| Native | Debian 12 amd64 userspace tested in a clean container. Other releases, bare metal and other distributions pending. |
| Tor | Optional local Tor SOCKS5 service, configured separately. Docker requires a listener on loopback inside the same network namespace. |
| Verification | OpenSSL 3, curl with HTTPS, CA certificates, sha256sum, cmp, flock, mktemp, stat and GNU file utilities. Git for checkout and updates. Python 3 only for optional tests. |
| Archive | 53,433,289 bytes. Allow room for the existing file and a complete replacement. Each preserved rejected file takes additional space. |
| Program | 95,109,109 bytes of uncompressed files in the native archive. System dependencies, build cache and data are additional. |
| Chain | On 0.3.6, about 182 MiB allocated for the node during an incomplete scan near height 7,691. This includes database allocation. Neither full chain size nor growth per block can be inferred from it. |
| Updates | Keep space for old and new program directories, download, extraction, backups and database growth. Docker may keep both images and build layers. Peak space pending measurement. |
| Memory and CPU | Minimum and recommended RAM, idle usage, peak wallet scan usage and mining memory pending controlled measurement. Do not size a machine from screenshot figures. |
| Network | Internet access for package and dependency downloads and outbound peer access for sync. Initial download volume, sync duration and steady bandwidth depend on chain data and connectivity. Benchmarks pending. |

A node validates blocks and needs persistent storage. An open wallet also scans for payments. A mining worker adds RandomX memory and CPU load. Start with one worker thread at a low duty cycle and watch temperatures and memory pressure. More intensive mining requires additional capacity. A fleet manager also handles connections and activity displays. Per-worker overhead and practical fleet limits remain unmeasured.

For VMs, use persistent local storage and avoid CPU or memory overcommit. A NAS needs x86-64 Linux and compatible Compose, storage ownership and security controls. NAS models and VM platforms have not been qualified. ARM64 and Raspberry Pi packages are unavailable.

## Repeatable measurements

On a disposable host, record release, OS family, CPU class, assigned cores, RAM and storage type. Record the starting height, time and disk allocation. Repeat at full sync and after a fixed block interval. Measure idle node, open wallet scan and mining separately with consistent thread counts, CPU limits and duration. Compare several runs and report ranges. Record wall power only with a meter. Do not extrapolate profit. Remove identifiers before sharing results.

## 0.3.96 checks

The native archive, Debian package and Docker build each passed two launches
in isolated Debian containers. An upgrade from signed package 0.3.95-1 to
0.3.96-1 retained the temporary profile and console certificate.

With a previously saved port and no backup permission, a simulated SOCKS5
listener received no connection during 177 seconds of observation. After
explicit permission, the application reached the listener after about 155
seconds and retried about 62 seconds after a refusal. These isolated checks
used loopback. A public Tor connection, independent homes and installation
on Linux Mint still need testing.

## Previous 0.3.95 checks

The native archive, Debian package and Docker build each passed two
launches in isolated Linux containers with temporary profiles. Upgrading
the signed Debian package from 0.3.94-2 to 0.3.95-1 retained the test
profile and console certificate.

With no internet or LAN route, the native app tried the simulated SOCKS5
listener after 147 seconds. It retried 63 seconds after the first request
was refused. These checks used loopback. They did not test a public Tor
circuit or a Linux Mint installation.

## Previous 0.3.94 checks

An isolated Debian test of the bundled application and node covered two
launches, local HTTPS sign-in, the console assets and clean shutdown.
The new profile requested eight internet peers with LAN and public
inbound connections off and upload and download uncapped. The test used
no external network. It does not measure synchronization speed or verify
connectivity between separate homes. Linux Mint installation and upgrades
still need a test on that system.

## Previous 0.3.90 release checks

Two builds produced identical native archives and Debian packages. The native
and Docker checks used isolated storage and no external network. They covered
the 0.3.89 upgrade, HTTPS sign-in, the installed console assets and retained state.
A physical camera and Linux Mint still need device checks.

## Previous 0.3.7 release checks

Isolated x86-64 Debian 12 containers verified the signed archive, the Compose build, the regular-user native installation, local HTTPS, login, the mining difficulty label and help, local node status and logout. The Compose checks also passed after restart. Installer tests covered corrupt or interrupted downloads, signature failure and concurrent installation. These runs had no external network during startup. They do not establish full sync or bare-metal coverage.
