#!/usr/bin/env python3
"""
Tocaré: YubiKey tray controller app.

Right-click the tray icon to:
  - turn Yubico OTP on for a short window, then back off automatically
  - park the key (OTP off) so accidental touches do nothing
  - switch individual USB features on/off (OTP, FIDO2, PIV, OATH, ...)

Icon colour:  green = OTP off (safe)   amber = OTP on   gray = no key found

Install:  pip install -r requirements.txt
Run:      python tocare.py
Log file: %LOCALAPPDATA%\\tocare\\tocare.log  (or ~/tocare on other systems)
"""
import ctypes
import logging
import os
import sys
import threading
import time
from pathlib import Path

import pystray
from PIL import Image, ImageDraw
from ykman.device import list_all_devices
from yubikit.core import TRANSPORT
from yubikit.core.fido import FidoConnection
from yubikit.core.otp import OtpConnection
from yubikit.core.smartcard import SmartCardConnection
from yubikit.management import CAPABILITY, DeviceConfig, ManagementSession

# ---- Settings you may want to change ---------------------------------------
OTP_WINDOW_SECONDS = 30      # how long "Turn OTP on" stays on before auto-off
PARK_OTP_ON_START = True     # turn OTP off when the app starts
POLL_SECONDS = 5             # how often to check the key's state
SETTLE_SECONDS = 2.0         # the key re-enumerates after every change
# -----------------------------------------------------------------------------

FEATURES = [
    (CAPABILITY.OTP, "Yubico OTP (types text on touch)"),
    (CAPABILITY.FIDO2, "FIDO2 / Passkeys"),
    (CAPABILITY.U2F, "FIDO U2F"),
    (CAPABILITY.PIV, "PIV (smart card)"),
    (CAPABILITY.OATH, "OATH (authenticator codes)"),
    (CAPABILITY.OPENPGP, "OpenPGP"),
    (CAPABILITY.HSMAUTH, "YubiHSM Auth"),
]

# Interfaces this app can use to reconfigure the key without admin rights.
# (On Windows, the FIDO interface needs admin, so we keep one of these on.)
MANAGEABLE = (CAPABILITY.OTP | CAPABILITY.PIV | CAPABILITY.OATH
              | CAPABILITY.OPENPGP | CAPABILITY.HSMAUTH)

log_dir = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "tocare"
log_dir.mkdir(parents=True, exist_ok=True)
logging.basicConfig(filename=log_dir / "tocare.log", level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")

state = {"present": False, "serial": None,
         "enabled": CAPABILITY(0), "supported": CAPABILITY(0)}
window = {"timer": None}
busy = threading.Lock()
stop = threading.Event()


# ---- helpers ----------------------------------------------------------------
def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return hasattr(os, "geteuid") and os.geteuid() == 0


def confirm(text, title="YubiKey"):
    if sys.platform == "win32":
        # MB_YESNO | MB_ICONQUESTION | MB_TOPMOST ; IDYES == 6
        return ctypes.windll.user32.MessageBoxW(0, text, title, 0x24 | 0x1000) == 6
    return True


def notify(icon, msg):
    logging.info(msg)
    try:
        icon.notify(msg, "tocare")
    except Exception:
        pass


def otp_on():
    return bool(state["enabled"] & CAPABILITY.OTP)


def status_text():
    if not state["present"]:
        return "No YubiKey detected"
    return f"YubiKey {state['serial'] or ''}: OTP {'ON' if otp_on() else 'OFF'}".replace("  ", " ")


def resource(name):
    """Find a bundled file, both when run as a script and inside the built exe."""
    base = getattr(sys, "_MEIPASS", Path(__file__).parent)
    return Path(base) / name


def drawn_icon(color):
    """Fallback circle, used only if a PNG file is missing."""
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((4, 4, 60, 60), fill=color)
    d.ellipse((22, 22, 42, 42), outline=(255, 255, 255), width=5)
    return img


def load_icons():
    fallback = {"none": (128, 128, 128), "on": (230, 150, 20), "off": (40, 160, 80)}
    icons = {}
    for key, color in fallback.items():
        try:
            icons[key] = Image.open(resource(f"icon_{key}.png")).convert("RGBA")
        except Exception as e:
            logging.warning("icon_%s.png not loaded (%s); using drawn icon", key, e)
            icons[key] = drawn_icon(color)
    return icons


ICONS = load_icons()


def make_icon():
    if not state["present"]:
        return ICONS["none"]
    return ICONS["on"] if otp_on() else ICONS["off"]


def update_ui(icon):
    try:
        icon.icon = make_icon()
        icon.title = "tocare - " + status_text()
        icon.update_menu()
    except Exception as e:
        logging.warning("UI update failed: %s", e)


# ---- YubiKey access ---------------------------------------------------------
def refresh():
    """Re-read the key's state. Returns (device, info) or None."""
    try:
        devs = list(list_all_devices())
    except Exception as e:
        logging.warning("Device scan failed: %s", e)
        devs = []
    if not devs:
        state.update(present=False, serial=None,
                     enabled=CAPABILITY(0), supported=CAPABILITY(0))
        return None
    # Stay on the same key if it is still plugged in; otherwise take the first.
    pick = next((p for p in devs if state["serial"] and p[1].serial == state["serial"]),
                devs[0])
    _, info = pick
    state.update(
        present=True, serial=info.serial,
        enabled=info.config.enabled_capabilities.get(TRANSPORT.USB, CAPABILITY(0)),
        supported=info.supported_capabilities.get(TRANSPORT.USB, CAPABILITY(0)),
    )
    return pick


def apply_caps(wanted):
    found = refresh()
    if not found:
        raise RuntimeError("No YubiKey detected")
    dev, _ = found
    last = None
    for conn_type in (SmartCardConnection, OtpConnection, FidoConnection):
        try:
            with dev.open_connection(conn_type) as conn:
                ManagementSession(conn).write_device_config(
                    DeviceConfig({TRANSPORT.USB: wanted}, None, None, None),
                    reboot=True,
                )
            time.sleep(SETTLE_SECONDS)
            return
        except Exception as e:
            last = e
    raise RuntimeError(f"Could not change setting: {last}")


def safe_to_apply(icon, wanted):
    """Refuse changes that could leave the key impossible to reconfigure."""
    if is_admin() or (wanted & MANAGEABLE):
        return True
    notify(icon, "Blocked: keep OTP, PIV, OATH or OpenPGP on, or run as "
                 "administrator, so the key can still be reconfigured.")
    return False


# ---- actions (run on worker threads) ----------------------------------------
def do_toggle(icon, cap, label):
    with busy:
        if not refresh():
            notify(icon, "No YubiKey detected")
            update_ui(icon)
            return
        enabled = state["enabled"]
        turning_off = bool(enabled & cap)
        wanted = (enabled & ~cap) if turning_off else (enabled | cap)
        if turning_off and cap in (CAPABILITY.FIDO2, CAPABILITY.U2F):
            if not confirm(f"Turn off {label}?\n\nYou could be locked out of "
                           "accounts that rely on this key if you have no backup."):
                return
        if not safe_to_apply(icon, wanted):
            return
        try:
            apply_caps(wanted)
            notify(icon, f"{label}: {'OFF' if turning_off else 'ON'}")
        except Exception as e:
            notify(icon, str(e))
            logging.exception("toggle failed")
        refresh()
        update_ui(icon)


def end_window(icon, quiet=False):
    """Cancel any timed window and turn OTP off."""
    t = window["timer"]
    window["timer"] = None
    if t:
        t.cancel()
    with busy:
        if not refresh():
            update_ui(icon)
            return
        if otp_on():
            wanted = state["enabled"] & ~CAPABILITY.OTP
            if safe_to_apply(icon, wanted):
                try:
                    apply_caps(wanted)
                    if not quiet:
                        notify(icon, "OTP off")
                except Exception as e:
                    notify(icon, str(e))
                    logging.exception("park failed")
        refresh()
        update_ui(icon)


def start_window(icon):
    with busy:
        if not refresh():
            notify(icon, "No YubiKey detected")
            update_ui(icon)
            return
        if not otp_on():
            try:
                apply_caps(state["enabled"] | CAPABILITY.OTP)
            except Exception as e:
                notify(icon, str(e))
                logging.exception("enable failed")
                return
        t = threading.Timer(OTP_WINDOW_SECONDS, end_window, args=(icon,))
        t.daemon = True
        t.start()
        window["timer"] = t
        notify(icon, f"OTP on for {OTP_WINDOW_SECONDS}s")
        refresh()
        update_ui(icon)


def bg(fn, *args):
    threading.Thread(target=fn, args=args, daemon=True).start()


# ---- menu --------------------------------------------------------------------
def make_toggle(cap, label):
    return lambda icon, item: bg(do_toggle, icon, cap, label)


def make_checked(cap):
    return lambda item: bool(state["enabled"] & cap)


def build_menu():
    items = [pystray.MenuItem(status_text(), None, enabled=False),
             pystray.Menu.SEPARATOR]
    if state["present"]:
        if window["timer"]:
            items.append(pystray.MenuItem("Cancel OTP window (OTP off)",
                                          lambda icon, item: bg(end_window, icon)))
        else:
            items.append(pystray.MenuItem(f"Turn OTP on for {OTP_WINDOW_SECONDS}s",
                                          lambda icon, item: bg(start_window, icon)))
        items.append(pystray.MenuItem("Park key (OTP off)",
                                      lambda icon, item: bg(end_window, icon)))
        items.append(pystray.Menu.SEPARATOR)
        for cap, label in FEATURES:
            if cap & state["supported"]:
                items.append(pystray.MenuItem(label, make_toggle(cap, label),
                                              checked=make_checked(cap)))
        items.append(pystray.Menu.SEPARATOR)
    items.append(pystray.MenuItem("Refresh", lambda icon, item: bg(refresh_and_update, icon)))
    items.append(pystray.MenuItem("Quit", lambda icon, item: quit_app(icon)))
    return items


def refresh_and_update(icon):
    with busy:
        refresh()
        update_ui(icon)


def quit_app(icon):
    stop.set()
    if window["timer"]:
        end_window(icon, quiet=True)
    icon.stop()


def poll(icon):
    while not stop.is_set():
        if busy.acquire(blocking=False):
            try:
                before = (state["present"], state["serial"], int(state["enabled"]))
                refresh()
                if before != (state["present"], state["serial"], int(state["enabled"])):
                    update_ui(icon)
            finally:
                busy.release()
        stop.wait(POLL_SECONDS)


def setup(icon):
    icon.visible = True
    if PARK_OTP_ON_START:
        bg(end_window, icon, True)
    else:
        bg(refresh_and_update, icon)
    threading.Thread(target=poll, args=(icon,), daemon=True).start()


def main():
    refresh()
    icon = pystray.Icon("tocare", make_icon(), "tocare - " + status_text(), pystray.Menu(build_menu))
    icon.run(setup=setup)


if __name__ == "__main__":
    main()