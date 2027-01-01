# Linux compatibility and sizing

| Component | Requirements for 0.3.94 |
|---|---|
| CPU | Linux x86-64. No dedicated GPU required. Minimum and recommended cores, CPU generation and instruction-set coverage beyond the test hosts remain unverified. |
| Docker | Linux with Engine and Compose v2 or later. Prefer a patched Engine 28+ for loopback isolation. Minimum supported Engine version pending. |
| Native | Debian 12 amd64 userspace tested in a clean container. Other releases, bare metal and other distributions pending. |
| Verification | OpenSSL 3, curl with HTTPS, CA certificates, sha256sum, cmp, flock, mktemp, stat and GNU file utilities. Git for checkout and updates. Python 3 only for optional tests. |
| Archive | 53,414,514 bytes. Allow room for the existing file and a complete replacement. Each preserved rejected file takes additional space. |
| Program | 95,084,137 bytes of uncompressed files in the native archive. System dependencies, build cache and data are additional. |
| Chain | On 0.3.6, about 182 MiB allocated for the node during an incomplete scan near height 7,691. This includes database allocation. Neither full chain size nor growth per block can be inferred from it. |
| Updates | Keep space for old and new program directories, download, extraction, backups and database growth. Docker may keep both images and build layers. Peak space pending measurement. |
| Memory and CPU | Minimum and recommended RAM, idle usage, peak wallet scan usage and mining memory pending controlled measurement. Do not size a machine from screenshot figures. |
| Network | Internet access for package and dependency downloads and outbound peer access for sync. Initial download volume, sync duration and steady bandwidth depend on chain data and connectivity. Benchmarks pending. |

A node validates blocks and needs persistent storage. An open wallet also scans for payments. A mining worker adds RandomX memory and CPU load. Start with one worker thread at a low duty cycle and watch temperatures and memory pressure. More intensive mining requires additional capacity. A fleet manager also handles connections and activity displays. Per-worker overhead and practical fleet limits remain unmeasured.

For VMs, use persistent local storage and avoid CPU or memory overcommit. A NAS needs x86-64 Linux and compatible Compose, storage ownership and security controls. NAS models and VM platforms have not been qualified. ARM64 and Raspberry Pi packages are unavailable.

## Repeatable measurements

On a disposable host, record release, OS family, CPU class, assigned cores, RAM and storage type. Record the starting height, time and disk allocation. Repeat at full sync and after a fixed block interval. Measure idle node, open wallet scan and mining separately with consistent thread counts, CPU limits and duration. Compare several runs and report ranges. Record wall power only with a meter. Do not extrapolate profit. Remove identifiers before sharing results.

## 0.3.94 checks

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
