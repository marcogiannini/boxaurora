#!/usr/bin/env python3
"""Install the Bibata cursor when the system does not have it (Linux Mint already does).
Usage: cursor.py auto|on|off|restore"""
import hashlib, io, os, shutil, subprocess, sys, tarfile, urllib.request
from pathlib import Path

NAME = "Bibata-Modern-Classic"
URL = f"https://github.com/ful1e5/Bibata_Cursor/releases/download/v2.0.7/{NAME}.tar.xz"
SHA256 = "7d3495864e5bbef02f5e77de760b2905903b63c71495a78ef6306d19a3b556d8"
HOME = Path.home()
OURS = HOME / ".icons" / NAME      # the only place in the home folder that every libXcursor version reads
DATA = Path(os.environ.get("XDG_DATA_HOME") or HOME / ".local/share")
STATE = Path(os.environ.get("XDG_CONFIG_HOME") or HOME / ".config") / "boxaurora/cursor"   # previous cursor, or "off"
KEY = ["org.cinnamon.desktop.interface", "cursor-theme"]


def installed():
    return any((d / NAME / "cursors").is_dir() for d in (HOME / ".icons", DATA / "icons", Path("/usr/share/icons"), Path("/usr/local/share/icons")))


def on():
    if installed(): return
    print(f"The {NAME} cursor is missing: downloading it (2 MB) from its official page.")
    try:
        with urllib.request.urlopen(URL, timeout=30) as r: data = r.read(20_000_000)
        if hashlib.sha256(data).hexdigest() != SHA256: raise ValueError("the downloaded file is not the expected one")
        OURS.parent.mkdir(parents=True, exist_ok=True)
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:xz") as t: t.extractall(OURS.parent, **({"filter": "data"} if hasattr(tarfile, "data_filter") else {}))
        (OURS / ".boxaurora").touch()
        old = subprocess.run(["gsettings", "get", *KEY], capture_output=True, text=True, check=True).stdout
        STATE.parent.mkdir(parents=True, exist_ok=True); STATE.write_text(old)
        subprocess.run(["gsettings", "set", *KEY, NAME], check=True)
    except Exception as e:
        print(f"Cursor skipped ({e}). Everything else works without it.")


def off():
    old = STATE.read_text().strip() if STATE.exists() else ""
    if old and old != "off":
        now = subprocess.run(["gsettings", "get", *KEY], capture_output=True, text=True).stdout.strip().strip("'")
        if now == NAME: subprocess.run(["gsettings", "set", *KEY, old])   # a cursor chosen later is left alone
    STATE.unlink(missing_ok=True)
    if (OURS / ".boxaurora").exists(): shutil.rmtree(OURS); print("Bibata cursor removed.")


what = sys.argv[1]
if what == "auto":
    if not STATE.exists(): on()
elif what == "on":
    if STATE.exists() and STATE.read_text() == "off": STATE.unlink()
    on(); print("Bibata cursor: available")
elif what == "off":
    off(); STATE.parent.mkdir(parents=True, exist_ok=True); STATE.write_text("off"); print("Bibata cursor: off")
else: off()
