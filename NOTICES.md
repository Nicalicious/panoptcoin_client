# Distribution and third-party notices

This repository distributes installation scripts, Docker configuration, documentation, screenshots and release verification files. Application binaries are separate release downloads. No new open-source license is assigned here to project-authored material, application code, logos or screenshots. Owner licensing decisions and a full redistribution and source-obligation review remain outstanding. Public access does not grant a blanket right to redistribute the application or branding.

## Linux 0.3.96 inventory

The native node, wallet and shared libraries include additional notices in
`notices/native-Core`, `notices/native-liblmdb`, `notices/native-rapidjson`,
`notices/native-randomx`, `notices/liblmdb-copyright`, `notices/epee` and
`notices/sodium`. Keep these alongside the application notices.

The Connect helper ships with its dependency notices in `panopt/notices/connect.txt`.

The desktop .deb also includes private Boost 1.74 and ICU 72 libraries from Debian 12. Their notices are included at /usr/share/doc/panopt-coin/copyright. GTK and WebKitGTK are supplied by the system package manager.

Preserve original license texts, attribution, conditions and disclaimers. Paths below are relative to the extracted panopt directory.

- Inherited Monero components carry the three-clause BSD terms in notices/Core. RandomX and LMDB have their own notices in notices/randomx and notices/liblmdb.
- RapidJSON, Easylogging++ and the C++ QR implementation are covered in notices/rapidjson, notices/easylogging and notices/qrcodegen. The Easylogging++ file includes a QR attribution alongside its own MIT header. See the separate MIT text below.
- CPython and Debian dependency records include notices/python3.11, notices/libpython3.11, notices/python3-cffi-backend, notices/python3-cryptography, notices/python3-nacl and notices/python3-pil. Package notices can cover optional components. They are not a complete binary inventory.
- PyInstaller licensing and its bootloader exception are in notices/pyinstaller/COPYING.txt. Python QR terms are in notices/qrcode. QR and jsQR notices are also in _internal/contrib/panopt/console. OpenSSL's legacy provider is included under _internal/ossl-modules. See [Apache 2.0](docs/Apache-2.0.txt) and the distribution's libssl3 copyright record.
- Debian system packages, including Boost, OpenSSL, ZeroMQ, libsodium and unbound, are installed separately. See packages.txt and /usr/share/doc for their individual terms. The Docker image is built locally.

Before broader redistribution, reconcile the full transitive dependency list and any source delivery requirements with the actual binary build, including native linked components. Preserve required third-party notices even when removing personal project metadata.

## Easylogging++ · MIT

Copyright (c) 2012-2018 Zuhd Web Services
Copyright (c) 2012-2018 @abumusamq

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
