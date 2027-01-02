# Linux changes

## 0.3.96

The running node now checks up to eight independent contact files for
changes. It keeps confirmed public contacts for the next launch. A fresh
node still needs an introduction to a reachable peer.

Tor backup now requires permission. Select **Allow Tor as a backup** in
**Settings → Network** to enable it. A previously saved port alone leaves
backup off. An existing **Tor only** choice stays in effect. See
[routing options](README.md#choose-how-the-node-connects) for headless
and Docker instructions.

The Debian package is 0.3.96-1. The native archive and Docker recipe use
the same application files.

## 0.3.95

The node can now use a local Tor service as a backup when both internet
and LAN peers are unavailable. Choose **Tor only** in **Advanced routing**
to require the proxy for peer connections from startup. Save the setting
and restart Panopt. See [routing options](README.md#choose-how-the-node-connects)
for the required listener and Docker setup.

The Linux application reports 0.3.95. The Debian package is 0.3.95-1.
The native archive and Docker recipe use the same application files.

## 0.3.94

The Linux desktop package, native archive and Docker build use the same node
and wallet runtime. On a fresh profile the node targets eight internet peers
and leaves both bandwidth limits off. Turning on LAN discovery adds up to
four separate local connections. Existing network preferences take priority.

The Debian package revision is `0.3.94-2`. The application displays `0.3.94`.
Use the matching signed downloads for this version. Keep an encrypted wallet
backup before updating.

## 0.3.90

The local node can keep LAN peers connected during internet recovery. Upload and download limits apply independently. Network status now accounts for verified public peers and expired observations.

## 0.3.89

Paired miners can adjust, start and stop their own miner or select several allowed hosts together. The Debian launcher remembers whether mining was running across subsequent updates and waits for sync. An older launcher may require one manual start during this upgrade. Connect adds return connections for compatible peers behind separate routers.

## 0.3.87

Linux remembers public peers across restarts and can accept two incoming Connect sessions through its local listener. The wallet and node control ports remain private.

## 0.3.86

Sync missing contacts in either direction, show a saved contact as a QR code and search Fleet members by name or version. The console shows how many distinct public network groups your outgoing connections reach. Debian updates now check the installed version.

## 0.3.83

Keep Linux in sync with the corrected Windows release. Encrypted QR import
continues to use the existing HTTPS console on Linux.

## 0.3.82

The HTTPS console can show an encrypted wallet QR sequence for Android 0.1.90. Use Link phone and scan all frames without opening another port. Existing wallet files and Fleet pairings are preserved.

## 0.3.80

Set a paired miner’s hours in My Fleet after enabling remote scheduling on that computer. Each miner uses its own local clock. Automation can distinguish scheduled waits, manual pauses and cached node status.

## 0.3.79

Local scripting adds a Python guide in Expert Settings. New opt-in permissions let a script set a public mining payout, thread limits and schedule or join a worker to a Fleet. Pairing still requires independent manager approval. Existing tokens keep their original permissions.

## 0.3.78

The installed Debian desktop can start at sign-in and wait for node sync before mining. Both settings are optional. My Fleet groups Rename with Copy and Change payout. Remove is red and still asks for confirmation.

## 0.3.77

Settings now groups the HTTPS link, Show access code and Reset access code under Browser Access. Select the address to open the Web GUI in your browser.

## 0.3.76

Enable Web GUI in Settings for direct HTTPS access and access-code controls on your local network. Select a miner IP in My Fleet to open its Web GUI. Native Linux now reports CPU, RAM and verified mining sessions in Fleet.

## 0.3.74

Desktop notifications now include local or UTC timestamps and category filters in a bounded history. On Linux you can enable direct HTTPS access on your LAN.

## 0.3.73

Payment recovery now shows pending receipts after you unlock your wallet. This fixes an incorrect storage error that could hide receipts even when the encrypted record was intact. In My Fleet, managers can now find + Add miner directly to the left of Disconnect.

## 0.3.72

My Fleet can pair again on Debian 12. The console keeps the saved CPU limit visible if storage is full. The Debian updater can pass verified peer download progress to APT for HTTPS recovery.

## 0.3.71

Panopt now separates earnings from blocks mined on this computer from rewards paid to the wallet. Update recovery uses the same peer ordering across clients.

## 0.3.70

My Fleet distinguishes each miner’s session totals from wallet payouts. Update recovery can resume verified downloads from another available peer. Debian checks for active work again before restarting and drops stale restart requests.

## 0.3.69

Saved contacts show the current and proposed addresses before a change. Removal identifies the contact, and the picker keeps keyboard focus while you browse. Debian can try another running client if the first peer copy fails verification.

## 0.3.68

Payment history keeps your place if a search fails and ignores late results after a wallet switch. Desktop waits for Fleet changes and pairing to finish before a manual update.

## 0.3.67

Panopt checks for unfinished edits before a manual Linux update and recovers if the package service returns an incomplete status. Device security uses a collapsible control like Fleet permissions. Payment and backup dialogs keep keyboard focus during recovery.

## 0.3.66

My Fleet rechecks miner details before applying changes. Keyboard focus is preserved during retries, notification saves and chart updates.

## 0.3.65

Open My Fleet below Mining in Basic or Expert. Hosted access still requires permission.

## 0.3.64

Notifications stay closed until you select the bell. My Fleet shows an update only when the miner confirms an available Stable release.

## 0.3.63

FAQ & help is available in both Basic and Expert modes. The guided tour points directly to the FAQ button.

## 0.3.62

Wallets warn before repeating an uncertain payment. Fleet rechecks changes before sending them. Pairing works better with large text and a keyboard. Update recovery shows the retained version.

## 0.3.59

Max clears when you change the recipient. Payment approval waits for reconnection. My Fleet refreshes network addresses and checks miner selections during refresh.

## 0.3.58

Payments keep valid fee previews during ordinary refreshes. Fleet reports stay available during local node delays. The updater checks again when peers reconnect.

## 0.3.57

Payments keeps the amount and review controls in place during balance updates. The multiple transaction option now aligns with its label. Fleet permissions use in-app confirmations.

## 0.3.56

Fleet membership changes now follow the manager. Removing a miner clears its old phone permissions. A returning miner needs fresh approval.

## 0.3.55

Choose Basic or Expert during setup. Follow the quick tour without opening a wallet. Check individual Max transfers in Activity. Canceling Max clears the calculated amount.

## 0.3.53

Recover an interrupted Max payment in Activity or tap Max again for the same recipient. Review the original transaction and fee before retrying.

## 0.3.52

Enter fractional PNPT amounts, preview the network fee and use Max to send your available balance after fees. Review the recipient and total before confirming.

## 0.3.51

Start, stop or adjust permitted miners directly in My Fleet. Each computer chooses whether to accept commands and enforces its own limits.

## 0.3.50

Allow other Fleet computers to start, stop or adjust mining within limits you set. Payout permissions stay separate.

## 0.3.49

Review repeat payments before sending. See Fleet reports and storage usage. Mining limits are optional.

## 0.3.48

The notification bell shows unread alerts. Open it to review recent activity. Existing wallets, Fleet pairings and settings are preserved.

## 0.3.47

Linux can reconnect to known public peers independently of the usual connection service. It keeps a private cache and can use an optional operator contact file. The network view separates confirmed routes from unknown ones.

## 0.3.46

Updates can discover peers after startup and switch sources without discarding verified progress. HTTPS fallback stays available. Existing wallets, Fleet pairings and settings are preserved.

## 0.3.45

Shorter prompts make it easier to find the next step in the wallet and update settings. This release keeps your existing wallet, Fleet pairings and update preferences.

## 0.3.44

The updater can use an existing local peer as well as internet peers. Only a connection already established by your node can supply the update. Package signatures, chunk checks and the final download check still apply.

## 0.3.43

Peer downloads rotate between available sources. When a peer goes offline or provides a damaged block of the update, another available connection can take its place. The updater still verifies each chunk and the complete package. Signed HTTPS downloads remain available.

## 0.3.42

Settings retries temporary connection failures and offers **Retry update** after a failed check. APT retries downloads three times. New native and Docker enrollments can resume an interrupted HTTPS transfer. Existing enrollments continue to receive signed releases. Run the enrollment command again to refresh the separate updater.

## 0.3.41

Open **Expert → My Fleet** to see the local network address of each connected miner when available. The dashboard refreshes the address when a host reconnects. Worker permissions and payout settings are unchanged.

## 0.3.39

Home now shows compact **Connectivity** and **Network diversity** readings. Hover, focus with the keyboard or tap a reading to see its explanation. The change leaves peer selection and wallet storage unchanged.

## 0.3.38

Linux can now try two direct Connect paths alongside native peers. **Network diversity** shows how many public network groups your node can distinguish. **Limited visibility** can appear while connected and synced. It does not prove an outage or an attack.

## 0.3.37

Open **Mining** for this computer. In Expert mode, select **My Fleet** directly in the sidebar. The new fleet icon makes the two views easier to tell apart. On a paired worker, expand **Manager permissions** to review CPU and thread limits and control payout access.

## 0.3.36

Open **Expert** and choose **My Fleet** on a paired worker to see the connected fleet, hash rate and session rewards. Update the manager and workers to 0.3.36 for this read-only view. Existing remote controls still require permission on each worker.

## 0.3.34

In Settings, choose Check for updates, then Update and restart when a new Stable version is available. Debian desktop users may see a system authorization prompt. Native and Docker users need automatic updates enabled. For Docker, repeat enrollment once with the updated checkout to enable the button.

## 0.3.33

Linux 0.3.33 adds internet peer sharing for signed updates through PANOPT Connect. Enrolled native and Docker installations can fall back to HTTPS. Refresh older enrollment once for peer support. Debian desktops update through signed APT.

## 0.3.32

Native and Docker users can now enroll in automatic Stable updates with rollback and optional LAN archive sharing.

Package revision 0.3.32-1 adds automatic Stable updates through signed APT metadata.

Add the desktop .deb with a menu launcher, a private local console window and separate signed checksums.

Refresh the signed Linux runtime and desktop assets. The installer recognizes 0.3.31 as a rollback version.

## 0.3.31

Resume mining rewards from the last verified block in the encrypted wallet. The installer now recognizes all ten published archives for cleanup and retains one rollback.

## 0.3.30

Improves payment receipts and pending status checks. Linux still uses manual installation and keeps previous version directories. Automatic updater cleanup applies to Windows.

## 0.3.28

Improves contrast in the fleet and activity views, puts App updates first in Settings and enables market prices by default unless previously turned off.

## 0.3.27 - December 21, 2026

Review a payment with the saved recipient name and address. After sending to a new address, choose Add contact to open the editor with the address filled in. The wallet also checks for accidental self-payments.

## 0.3.23 - December 19, 2026

Copy a payment link from Receive or paste one into Send. Check the recipient and amount before confirming. The address and optional amount are in the URL fragment, which browsers omit from the HTTP request. Anyone with the link can read them.

## 0.3.22 - December 19, 2026

Use Settings to remember a phone on your local network and choose its fleet permissions. The manager reports daily estimates and can authorize payout address changes on compatible workers. Existing links need a new pairing to grant new permissions. Back up before upgrading.

## 0.3.18 - December 18, 2026

Unlocking a saved wallet shows its last available balance while the wallet checks for newer blocks. Sending still requires a current wallet. No changes to the native node, wallet RPC or consensus. Back up before upgrading.

## 0.3.13 - December 18, 2026

The console now uses local time by default with a UTC option. It keeps mining totals visible during refreshes, simplifies payment review and preserves fleet CPU choices. Back up your wallet before upgrading.

## 0.3.7 · December 17, 2026

Mining now shows network difficulty next to the latest block and connected peers. Hover over the value or focus it with the keyboard for an explanation. A dash means the current value is unavailable or the node is still catching up. The same signed archive works for Docker Compose and native Debian 12 x64 installations. The native node, wallet and network rules are unchanged.

[Update instructions](docs/OPERATIONS.md) · [Verify the release](docs/VERIFICATION.md)

## 0.3.6 · December 17, 2026

First public Linux x64 distribution with Docker Compose and native Debian 12 installation, local HTTPS console, node, wallet and optional CPU mining. The application includes simplified payment recovery navigation, Maintenance updates and a support report.

### Installation files · December 17, 2026

The updated checkout authenticates the exact release, checks cached downloads, preserves rejected files, verifies temporary downloads before publication and guards against overlapping installs. Native extraction uses staging. Docker also authenticates the manifest during the build.

The signed application archive is unchanged. Existing 0.3.6 installations need no binary replacement for this installer fix. Pull the updated checkout before the next installation. Release-tag source snapshots retain the original installer. No change to wallet format or consensus. Other architectures and automated Linux upgrades remain outside this release.
