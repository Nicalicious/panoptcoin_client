# Verify Linux 0.3.32

## Desktop package

Download `APT-SHA256SUMS`, `APT-SHA256SUMS.sig`, `release.pem` and `PanoptCoin-0.3.32-1-amd64.deb` from the [same release](https://github.com/Nicalicious/panoptcoin_client/releases/tag/v0.3.32). Check the public key against the [official website](https://www.panoptcoin.com/downloads#linux-help) first. Both commands must succeed.

```sh
openssl pkeyutl -verify -pubin -inkey release.pem -rawin -in APT-SHA256SUMS -sigfile APT-SHA256SUMS.sig
sha256sum -c APT-SHA256SUMS
```

SHA-256 `93f0440bc48e22bad003a4757969f88ed52c7612f2eddee22bcdafdf3f664653` (54,813,048 bytes).

The separate APT archive signing key has fingerprint `26CFA6C59B212A438F0EA0F9B2513E2AF094C8BF`. Check it with `gpg --show-keys --fingerprint /usr/share/keyrings/panopt-archive-keyring.gpg` after installation.

## Archive

[Release v0.3.32](https://github.com/Nicalicious/panoptcoin_client/releases/tag/v0.3.32) · [Official verification values](https://www.panoptcoin.com/downloads#linux-help)

**panopt-linux-x64-0.3.32.tar.gz** · 49,987,557 bytes

SHA-256

```text
b06fea72844d387663e7bf625c6d4ac22d116007dbfdb85b9a72e3939cfac5d1
```

Raw Ed25519 public key

```text
c129c4f18fb41d380661c14ea9dd8620af8ac15231842312f4ce54f36245652d
```

Verify the key through a separately trusted channel. For example, open the official download page using a saved trusted URL and compare against a previously verified copy. If the checkout itself is compromised, its verifier could also be changed. Review the installation scripts before running them.

To inspect the last 32 bytes of the Ed25519 public key in this checkout, run

```sh
openssl pkey -pubin -in release.pem -outform DER | tail -c 32 | od -An -tx1
```

Ignore spaces and line breaks. Stop on any mismatch. Run `sh install.sh verify` to authenticate the checksum file, download if needed and check the archive without installing. A valid cache is reused. An invalid file is preserved as a hidden .rejected file after a verified replacement is available.

For manual verification download the four release files into a clean directory. Run each command only if the preceding one succeeded.

```sh
openssl pkeyutl -verify -pubin -inkey release.pem -rawin -in SHA256SUMS -sigfile SHA256SUMS.sig
cat SHA256SUMS
sha256sum -c SHA256SUMS
```

Expect a successful signature, one line with the exact hash and filename above and an OK for the archive. A hash detects changed bytes. A valid signature authenticates the manifest to the trusted key. Neither audits the program, signs every repository file or proves the binary can be reproduced. Docker and native use the same archive. Linux uses a detached signature separate from Windows update metadata.

If a key changes unexpectedly, stop. A future rotation needs independently authenticated replacement keys, overlap where safe, withdrawal of affected releases and clear rejection of compromised keys. Emergency revocation and independent recovery channels remain planned. Do not trust a replacement key just because it accompanies a new file.
