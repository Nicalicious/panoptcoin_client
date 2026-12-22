# Verify Linux 0.3.30

[Release v0.3.30](https://github.com/Nicalicious/panoptcoin_client/releases/tag/v0.3.30) · [Official verification values](https://www.panoptcoin.com/downloads#linux-help)

**panopt-linux-x64-0.3.30.tar.gz** · 49,984,519 bytes

SHA-256

```text
e22bce178c3f81ab575d013bca2f6c542f390a9d5f055f78752b10eb62b09018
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
