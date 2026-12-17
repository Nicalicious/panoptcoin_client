# Linux help

**PANOPT maintainers never need wallet passwords, recovery phrases, private keys or wallet files.** Never paste a console code, log bundle or unreviewed screenshot into an issue.

| Symptom | First action |
|---|---|
| Download failed | Check Internet access, CA certificates, system time, free space and write access in the checkout. Retry once. Do not disable TLS. |
| Signature or key mismatch | Stop. Compare the [official values](https://www.panoptcoin.com/downloads#linux-help) and restore the release files from a trusted copy. |
| Checksum failed | Retry with `sh install.sh verify`. A bad cache is replaced only after verification. Inspect preserved .rejected files before deleting them. Report repeated failures privately. |
| Another installation running | Wait for the process to finish. Do not delete locks or volumes. |
| Docker will not start | Check `docker compose -p panopt-client ps -a`, `docker compose version` and available space with `df -h .`. Check for another service using port 38795. |
| Browser cannot connect | Wait for startup. Confirm the port and the [SSH tunnel](docs/OPERATIONS.md#remote-access) if remote. Check the fingerprint on the host before trusting the certificate. |
| Console code rejected | Retrieve the current code privately using the [installation instructions](README.md#docker-recommended). It is separate from the wallet password. |
| Balance looks incomplete | Wait for both sync and scan to finish. Check the selected wallet and Transactions before retrying a payment. |
| Existing native directory | Start the already installed version or inspect the directory privately. Do not overwrite it. See [recovery](docs/OPERATIONS.md#wallet-recovery). |
| No mining | Check sync, payout address, schedule and worker limits. Mining is opt-in. |

The native package targets Debian 12 x64. Docker users should check [requirements](docs/REQUIREMENTS.md). Docker logging is disabled to limit persistent output and disk use. This reduces post-crash evidence. Check status and the app's local support report, then manually summarize the error. Never enable verbose logging on a live wallet for a public report.

[Service status](https://www.panoptcoin.com/status) · [FAQ](https://www.panoptcoin.com/faq) · [Public installation issues](https://github.com/Nicalicious/panoptcoin_client/issues)

For non-sensitive issues include version, OS family, install method, failing step and redacted message. GitHub issues are public and associated with your account. For security concerns use [private reporting](SECURITY.md).
