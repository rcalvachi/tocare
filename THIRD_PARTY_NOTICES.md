# Third-party notices

Tocaré's own code is released under the MIT license (see [LICENSE](LICENSE)).

Tocaré is built on open-source software from other authors. The Windows executable (`tocare.exe`) bundles these components. Their license texts are in the [`licenses/`](licenses/) folder and must stay with any copy of the executable you distribute.

Tocaré is an independent project. It is not affiliated with, endorsed by, or sponsored by Yubico. YubiKey is a trademark of Yubico AB.

## Components

| Component | License | Used for | Source |
|---|---|---|---|
| yubikey-manager (Copyright 2015 Yubico AB) | BSD-2-Clause | Reading and changing YubiKey settings | https://github.com/Yubico/yubikey-manager |
| python-fido2 (Copyright 2018 Yubico AB) | BSD-2-Clause, Apache-2.0 or MPL-2.0 | FIDO2 device access | https://github.com/Yubico/python-fido2 |
| pystray | LGPL-3.0 | Tray icon and menu | https://github.com/moses-palmer/pystray |
| pyscard | LGPL-2.1 or later | Smart card (PC/SC) access | https://github.com/LudovicRousseau/pyscard |
| python-pskc | LGPL-2.1 or later | Dependency of yubikey-manager | https://github.com/arthurdejong/python-pskc |
| Pillow | MIT-CMU (HPND) | Loading and drawing icons | https://github.com/python-pillow/Pillow |
| cryptography | Apache-2.0 or BSD-3-Clause | Dependency of yubikey-manager | https://github.com/pyca/cryptography |
| click | BSD-3-Clause | Dependency of yubikey-manager | https://github.com/pallets/click |
| keyring | MIT | Dependency of yubikey-manager | https://github.com/jaraco/keyring |
| pywin32 (Windows only) | Python Software Foundation license | Dependency of yubikey-manager | https://github.com/mhammond/pywin32 |
| Python runtime | Python Software Foundation license | Bundled into the executable | https://www.python.org |
| PyInstaller | GPL-2.0 or later, with an exception that allows distributing programs built with it under any license | Builds the executable | https://pyinstaller.org |

## LGPL components (pystray, pyscard, python-pskc)

These libraries are licensed under the GNU Lesser General Public License. Tocaré uses them unmodified.

- The full source code of each library is available at the links above.
- You may replace any of these libraries with your own modified version and rebuild the executable. Edit `requirements.txt` to point to your version, then run `build.bat` (Windows) or `build.sh` (Linux). The full Tocaré source is in this repository.
- The license texts are in `licenses/pystray/` (LGPL-3.0) and in `licenses/pyscard/` and `licenses/python-pskc/` (LGPL-2.1).

## BSD-licensed components

Redistributions in binary form must reproduce the copyright notice and license conditions of yubikey-manager, python-fido2 and click. Those notices are in `licenses/yubikey-manager/`, `licenses/fido2/` and `licenses/click/`.

## Where each license file is

```
licenses/
  click/            BSD-3-Clause
  cryptography/     Apache-2.0 and BSD-3-Clause
  fido2/            BSD-2-Clause, Apache-2.0, MPL-2.0
  keyring/          MIT
  pillow/           MIT-CMU (HPND)
  pyinstaller/      GPL-2.0 with the PyInstaller exception
  pyscard/          LGPL-2.1
  pystray/          LGPL-3.0 (and GPL-3.0, which it refers to)
  python-pskc/      LGPL-2.1
  yubikey-manager/  BSD-2-Clause
  python/           PSF license (copy from your Python install)
  pywin32/          PSF license (copy from the pywin32 package)
```

This file is provided for information and is not legal advice. The license texts in `licenses/` are authoritative.