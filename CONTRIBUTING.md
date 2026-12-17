# Contributing

Documentation, translation, installer recovery cases and compatibility reports are welcome. Describe the distribution version and test environment, keep changes focused and include expected and observed results. Use disposable data. Maintainers review privacy, accuracy, installation safety and compatibility before merging.

Screenshots must use the actual current interface with synthetic data, clear captions and no identifying metadata. Never include real addresses, credentials, host details or personal information. See [gallery](docs/GALLERY.md). For security issues use [private reporting](SECURITY.md).

The Linux distribution is maintained in this repository. Application source is maintained separately while review and sanitization continue. Do not submit copies of private source, credentials or release binaries.

## Release review

Update the version, byte count, manifest, signature, Docker inputs, README, hardware notes and gallery together. Keep the signing key pinned. Review links and notices. Run `sh install.sh verify`, `python3 tests/recovery.py` and `python3 tests/release.py` from a clean checkout with Python 3.11 and OpenSSL 3. The release check compares the published release with this checkout and website. Do not replace signed assets for installer-only changes.
