"""Install Sater on a Xiaomi / Redmi / POCO phone over USB. No root, no extra apps on the phone.

The Themes app keeps each downloaded font as a plain font file. This swaps one free store font for Sater,
then you apply that font as usual. Method: https://github.com/chigarow/ios-emoji-font-hyperos (Method 2)

Run: python install_poco.py
Undo: apply the Default font in the Themes app.
"""
import hashlib
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent
FONT = ROOT / "dist/Sater.ttf"
ADB = os.environ.get("ADB", "adb")
CACHE = "/storage/emulated/0/Android/data/com.android.thememanager/files/MIUI/theme/.data/content/fonts"
ACTIVE = "/data/system/theme/fonts/Roboto-Regular.ttf"


def adb(*args, check=True):
    r = subprocess.run([ADB, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode:
        sys.exit(f"adb {' '.join(args)} failed:\n{(r.stderr or r.stdout).strip()}")
    return r.stdout


def fonts():
    # An empty or missing folder is fine: no store font has been downloaded yet.
    return {l.strip() for l in adb("shell", f"ls {CACHE}", check=False).splitlines() if l.strip().endswith(".mrc")}


def phone_hash(path):
    return adb("shell", f"sha256sum '{path}'", check=False).split(" ")[0].strip()


def main():
    want = hashlib.sha256(FONT.read_bytes()).hexdigest()
    try:
        devices = [l.split("\t") for l in adb("devices").splitlines()[1:] if "\t" in l]
    except FileNotFoundError:
        sys.exit("adb not found. Run: winget install Google.PlatformTools   then open a new terminal.")
    if len(devices) != 1 or devices[0][1].strip() != "device":
        sys.exit(f"Need exactly one phone with USB debugging allowed. adb sees: {devices or 'nothing'}")

    before = fonts()
    print("On the phone: open Themes > Fonts and download any FREE font you have not downloaded before.")
    input("Do not apply it yet. Press Enter when the download is done. ")
    new = fonts() - before
    if len(new) != 1:
        sys.exit(f"Expected one new font on the phone, found {len(new)}. Nothing was changed. Run this again with another font.")
    target = f"{CACHE}/{new.pop()}"

    backup = ROOT / "backup" / target.rsplit("/", 1)[1]
    backup.parent.mkdir(exist_ok=True)
    adb("pull", target, str(backup))
    if hashlib.sha256(backup.read_bytes()).hexdigest() != phone_hash(target):
        sys.exit("The backup does not match the phone's file. Nothing was changed.")

    adb("push", str(FONT), target)
    if phone_hash(target) != want:
        adb("push", str(backup), target)
        sys.exit("The copy did not arrive intact, so the original font was put back.")
    adb("shell", "am force-stop com.android.thememanager")

    print("\nOn the phone: open Themes > My profile > Fonts and apply the font you just downloaded.")
    print("Its name and preview still show the old font. That is expected.")
    input("Press Enter when it is applied. ")
    got = phone_hash(ACTIVE)
    if got == want:
        print("Sater is active. Restart your apps to see it.")
    elif len(got) == 64:
        sys.exit("A different font is active. Themes probably downloaded the original again: run this again and stay offline while applying.")
    else:
        sys.exit("Could not read the active font on this phone. Check by eye: type a listed word in a chat box.")


if __name__ == "__main__":
    main()
