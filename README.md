# tocare

A small Windows tray app that keeps your YubiKey quiet until you need it.

Laptop users often trigger the YubiKey's OTP feature by accident, which types a long string of characters into whatever window has focus. tocare lets you switch that off, and other USB features, with a right-click on the tray icon.

## What it does

Right-click the tray icon to:

- Turn Yubico OTP on for 30 seconds, then back off automatically
- Park the key (OTP off) so accidental touches do nothing
- Switch individual USB features on or off: OTP, FIDO2, U2F, PIV, OATH, OpenPGP, YubiHSM Auth

The icon shows the state at a glance: green = OTP off, amber = OTP on, gray = no key found.

FIDO2 passkeys and security-key logins in your browser keep working with OTP off.

## Requirements

- Windows 11
- Python 3.10 or newer (only needed to run from source or build the exe)

## Run from source

```
pip install -r requirements.txt
python tocare.py
```

## Build the exe

Double-click `build.bat`. The result is `dist\tocare.exe`.

The exe is unsigned, so Windows SmartScreen or antivirus software may warn about it.

## Safety

tocare changes settings on your security key. Use it at your own risk.

- Don't turn off FIDO2 unless you have a backup key or another way into your accounts.
- tocare refuses changes that would leave the key impossible to reconfigure, unless you run it as administrator.
- Logs are written to `%LOCALAPPDATA%\tocare\tocare.log`.

## Disclaimer

tocare is an independent project. It is not affiliated with, endorsed by, or sponsored by Yubico. YubiKey is a trademark of Yubico AB. It is used here only to describe the hardware this tool works with.

## License

MIT. See [LICENSE](LICENSE).
