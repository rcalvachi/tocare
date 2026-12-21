# Tocaré

A small Windows tray app that keeps your YubiKey quiet until you need it.

Laptop users often trigger the YubiKey's OTP feature by accident, which types a long string of characters into whatever window has focus. Tocaré lets you switch that off, and other USB features, with a right-click on the tray icon.

## What it does

Right-click the tray icon to:

- Turn Yubico OTP on for 30 seconds, then back off automatically
- Park the key (OTP off) so accidental touches do nothing
- Switch individual USB features on or off: OTP, FIDO2, U2F, PIV, OATH, OpenPGP, YubiHSM Auth

The icon shows the state at a glance: green = OTP off, amber = OTP on, gray = no key found.

FIDO2 passkeys and security-key logins in your browser keep working with OTP off.

## Requirements

- Windows 11, or Linux (see below; Linux support is untested)
- Python 3.10 or newer (only needed to run from source or build a binary)

## Run from source

```
pip install -r requirements.txt
python tocare.py
```

## Build the exe

Double-click `build.bat`. The result is `dist\tocare.exe`.

The exe is unsigned, so Windows SmartScreen or antivirus software may warn about it.

## Linux (experimental)

Tocaré's code is mostly cross-platform, but Linux needs some system setup that pip can't do. This has not been tested on a real Linux machine yet, so please report what you find.

**Debian / Ubuntu packages:**

```
sudo apt install python3-venv python3-gi gir1.2-ayatanaappindicator3-0.1 \
  pcscd libu2f-udev libpcsclite-dev swig zenity
```

- `pcscd` is the smart card service, needed for PIV, OATH and OpenPGP.
- `libu2f-udev` installs the udev rules that let a normal user reach the key. Unplug and replug the key afterwards.
- `python3-gi` and the AppIndicator package provide the tray icon.
- `libpcsclite-dev` and `swig` are needed so pip can build `pyscard`.
- `zenity` (or `kdialog` on KDE) shows the confirmation before FIDO2 is turned off. Without a dialog tool, Tocaré refuses that change.

**GNOME** no longer shows tray icons by default. Install the "AppIndicator and KStatusNotifierItem Support" extension, or the icon won't appear. KDE and XFCE work out of the box.

**Run from source:**

```
python3 -m venv --system-site-packages .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 tocare.py
```

The `--system-site-packages` flag lets the virtual environment see the system PyGObject.

**Experimental binary:** `./build.sh` builds `dist/tocare`. Build on the oldest distribution you want to support, because binaries built on newer systems can fail on older ones. Bundling PyGObject is the fragile part, so running from source is the safer route.

## Safety

Tocaré changes settings on your security key. Use it at your own risk.

- Don't turn off FIDO2 unless you have a backup key or another way into your accounts.
- Tocaré refuses changes that would leave the key impossible to reconfigure, unless you run it as administrator.
- Logs are written to `%LOCALAPPDATA%\tocare\tocare.log` on Windows and `~/.local/state/tocare/tocare.log` on Linux.

## Disclaimer

Tocaré is an independent project. It is not affiliated with, endorsed by, or sponsored by Yubico. YubiKey is a trademark of Yubico AB. It is used here only to describe the hardware this tool works with.

## Credits

Tocaré stands on open-source work by others. Its engine is Yubico's open-source [yubikey-manager](https://github.com/Yubico/yubikey-manager) and [python-fido2](https://github.com/Yubico/python-fido2) libraries, and the tray icon uses [pystray](https://github.com/moses-palmer/pystray) and [Pillow](https://github.com/python-pillow/Pillow). Thank you to their authors. Full license details are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## License

MIT. See [LICENSE](LICENSE).