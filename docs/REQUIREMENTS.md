# Linux compatibility and sizing

| Component | Evidence for 0.3.39 |
|---|---|
| CPU | Linux x86-64. No dedicated GPU required. Minimum and recommended cores, CPU generation and instruction-set coverage beyond the test hosts remain unverified. |
| Docker | Linux with Engine and Compose v2 or later. Tested Engine 28.5.1 with Compose 2.40.1. Prefer a patched Engine 28+ for loopback isolation. Minimum supported Engine version pending. |
| Native | Debian 12 amd64 userspace tested in a clean container. Other releases, bare metal and other distributions pending. |
| Verification | OpenSSL 3, curl with HTTPS, CA certificates, sha256sum, cmp, flock, mktemp, stat and GNU file utilities. Git for checkout and updates. Python 3 only for optional tests. |
| Archive | 57,062,067 bytes. Allow room for the existing file and a complete replacement. Each preserved rejected file takes additional space. |
| Program | About 88 MiB installed in the test environment. System dependencies, build cache and data are additional. |
| Chain | On 0.3.6, about 182 MiB allocated for the node during an incomplete scan near height 7,691. This includes database allocation. Neither full chain size nor growth per block can be inferred from it. |
| Updates | Keep space for old and new program directories, download, extraction, backups and database growth. Docker may keep both images and build layers. Peak space pending measurement. |
| Memory and CPU | Minimum and recommended RAM, idle usage, peak wallet scan usage and mining memory pending controlled measurement. Do not size a machine from screenshot figures. |
| Network | Internet access for package and dependency downloads and outbound peer access for sync. Initial download volume, sync duration and steady bandwidth depend on chain data and connectivity. Benchmarks pending. |

A node validates blocks and needs persistent storage. An open wallet also scans for payments. A mining worker adds RandomX memory and CPU load. Start with one worker thread at a low duty cycle and watch temperatures and memory pressure. More intensive mining requires additional capacity. A fleet manager also handles connections and activity displays. Per-worker overhead and practical fleet limits remain unmeasured.

For VMs, use persistent local storage and avoid CPU or memory overcommit. A NAS needs x86-64 Linux and compatible Compose, storage ownership and security controls. NAS models and VM platforms have not been qualified. ARM64 and Raspberry Pi packages are unavailable.

## Repeatable measurements

On a disposable host, record release, OS family, CPU class, assigned cores, RAM and storage type. Record the starting height, time and disk allocation. Repeat at full sync and after a fixed block interval. Measure idle node, open wallet scan and mining separately with consistent thread counts, CPU limits and duration. Compare several runs and report ranges. Record wall power only with a meter. Do not extrapolate profit. Remove identifiers before sharing results.

## 0.3.39 release checks

Verified the signed archive and Compose build. Isolated Docker and regular-user native launches passed TLS, sign-in, local node connection and sign-out with networking disabled. Repeated the Docker checks after restart. The installer passed recovery, tamper and locking tests. A Debian 12 virtual display test covered installation and startup. A local APT fixture tested the automatic upgrade. An isolated upgrade from 0.3.38-1 used a signed APT repository and the installed key. Native and Docker upgrades from 0.3.38 also preserved the local TLS certificate and a user data marker. The direct helper started two loopback listeners in an isolated container. Separate tests matched both sockets to their owning processes and rejected stale, ambiguous and mismatched reports. Full synchronization and bare-metal testing remain separate.

## Previous 0.3.7 release checks

Isolated x86-64 Debian 12 containers verified the signed archive, the Compose build, the regular-user native installation, local HTTPS, login, the mining difficulty label and help, local node status and logout. The Compose checks also passed after restart. Installer tests covered corrupt or interrupted downloads, signature failure and concurrent installation. These runs had no external network during startup. They do not establish full sync or bare-metal coverage.
