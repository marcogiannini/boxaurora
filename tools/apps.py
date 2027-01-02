#!/usr/bin/env python3
"""Make Qt and Flatpak applications follow the active BoxAurora version.
Usage: apps.py qt|flatpak on|off [THEME]      apps.py refresh THEME
Writes to the home folder only and puts back what it found when turned off."""
import os, re, shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
from color import HUES, text, turner

HOME = Path.home()
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME") or HOME / ".config")
DATA = Path(os.environ.get("XDG_DATA_HOME") or HOME / ".local/share")
STATE = CONFIG / "boxaurora"
PROFILE = HOME / ".profile"
# KDE and GNOME sessions of the same user keep their own Qt settings
ENVLINE = 'case "${XDG_CURRENT_DESKTOP:-}" in *KDE*|*GNOME*) ;; *) export QT_QPA_PLATFORMTHEME=qt5ct ;; esac  # added by BoxAurora'
OVERRIDES, GRANTS = DATA / "flatpak/overrides/global", ["~/.themes:ro", "xdg-config/gtk-4.0:ro"]
GTK4, IMPORT = CONFIG / "gtk-4.0", '@import url("boxaurora.css"); /* added by BoxAurora */'

LIGHT = dict(window="#f1eff9", view="#f7f6fc", alt="#f3f1fa", header="#ddd8ec", backdrop="#e3dfef", fg="#26232e", button="#fbfafe", border="#cdc9db",
             mid="#b3adc4", dim="#958fa6", accent="#7349e7", link="#7349e7", visited="#5d3bb8", tip="#3a3548", card="#fcfbfe", popover="#f7f6fc", bright="#ffffff", shadow="#a9a3bb")
DARK = dict(window="#221d2b", view="#1c1823", alt="#25202e", header="#211934", backdrop="#1f192d", fg="#eceaf2", button="#2e283a", border="#3c3646",
            mid="#484056", dim="#7d768d", accent="#7349e7", link="#a48bf5", visited="#c6b8f6", tip="#2a2436", card="rgba(255,255,255,.06)", popover="#26212f", bright="#4a4258", shadow="#120f18")


def palette(theme):
    colour = next((c for c in HUES if theme.endswith("-" + c)), None)
    p = DARK if "-Dark" in theme else LIGHT
    return {k: text(v, turner(HUES[colour])) for k, v in p.items()} if colour else dict(p)


# ---- Qt: qt5ct and qt6ct with the Fusion style and BoxAurora colours ----
def qt_on(theme):
    missing = [n for n in ("qt5ct", "qt6ct") if not shutil.which(n)]
    if len(missing) == 2: sys.exit("Qt applications need two small packages first. Run this, then try again:\n  sudo apt install qt5ct qt6ct")
    if missing: print(f"{missing[0]} is not installed: Qt {missing[0][2]} applications will not change. To add it: sudo apt install {missing[0]}")
    p = palette(theme)
    def row(fg):   # order of QPalette::ColorRole
        c = [fg, p["button"], p["bright"], p["border"], p["shadow"], p["mid"], fg, "#ffffff", fg, p["view"], p["window"], p["shadow"],
             p["accent"], "#ffffff", p["link"], p["visited"], p["alt"], p["view"], p["tip"], "#f4f2f8"]
        return ", ".join("#ff" + x[1:] for x in c) + ", #80" + fg[1:]
    try: font = subprocess.run(["gsettings", "get", "org.cinnamon.desktop.interface", "font-name"], capture_output=True, text=True).stdout.strip().strip("'")
    except OSError: font = ""
    m = re.fullmatch(r"(.+?) ([\d.]+)", font); font = f'"{m[1]},{m[2]},-1,5,50,0,0,0,0,0"' if m and "," not in m[1] else None
    for n in ("qt5ct", "qt6ct"):
        d = CONFIG / n; conf = d / f"{n}.conf"; old = STATE / f"{n}.conf.before"
        (d / "colors").mkdir(parents=True, exist_ok=True); STATE.mkdir(parents=True, exist_ok=True)
        if not (STATE / "qt").exists() and conf.exists(): shutil.copy(conf, old)
        scheme = d / "colors/BoxAurora.conf"
        scheme.write_text(f"[ColorScheme]\nactive_colors={row(p['fg'])}\ndisabled_colors={row(p['dim'])}\ninactive_colors={row(p['fg'])}\n")
        conf.write_text(f"[Appearance]\ncolor_scheme_path={scheme}\ncustom_palette=true\nicon_theme={theme}\nstandard_dialogs=gtk3\nstyle=Fusion\n"
                        + (f"\n[Fonts]\ngeneral={font}\n" if font else ""))
    (STATE / "qt").touch()
    lines = profile_without()
    PROFILE.write_text(lines + ("" if not lines or lines.endswith("\n") else "\n") + ENVLINE + "\n")


def profile_without():
    s = PROFILE.read_text() if PROFILE.exists() else ""
    return "".join(l for l in s.splitlines(True) if "QT_QPA_PLATFORMTHEME" not in l or "# added by BoxAurora" not in l)


def qt_off():
    if not (STATE / "qt").exists(): return
    for n in ("qt5ct", "qt6ct"):
        conf = CONFIG / n / f"{n}.conf"; old = STATE / f"{n}.conf.before"
        (CONFIG / n / "colors/BoxAurora.conf").unlink(missing_ok=True)
        if old.exists(): shutil.move(old, conf)
        else: conf.unlink(missing_ok=True)
    if PROFILE.exists(): PROFILE.write_text(profile_without())
    (STATE / "qt").unlink()


# ---- Flatpak: read access to the theme (GTK 3) and to a colour file (libadwaita) ----
def grants(add, remove):
    s = OVERRIDES.read_text() if OVERRIDES.exists() else ""
    m = re.search(r"^filesystems=(.*)$", s, re.M)
    now = [x for x in m[1].split(";") if x] if m else []
    new = [x for x in now if x not in remove]; added = [x for x in add if x not in new]; new += added
    line = f"filesystems={';'.join(new)};" if new else ""
    if m: s = s[:m.start()] + line + s[m.end() + (0 if line else 1):]
    elif line and re.search(r"^\[Context\]$", s, re.M): s = re.sub(r"^\[Context\]$", lambda _: "[Context]\n" + line, s, count=1, flags=re.M)
    elif line: s = f"[Context]\n{line}\n" + ("\n" + s if s else "")
    if s.strip() in ("", "[Context]"): OVERRIDES.unlink(missing_ok=True)
    else: OVERRIDES.parent.mkdir(parents=True, exist_ok=True); OVERRIDES.write_text(s)
    return added


def flatpak_on(theme):
    if not shutil.which("flatpak"): sys.exit("Flatpak is not installed: nothing to do.")
    p = palette(theme)
    css = {"accent_bg": "accent", "accent": "link", "window_bg": "window", "window_fg": "fg", "view_bg": "view", "view_fg": "fg", "headerbar_bg": "header",
           "headerbar_fg": "fg", "headerbar_backdrop": "backdrop", "sidebar_bg": "view", "sidebar_fg": "fg", "sidebar_backdrop": "view",
           "secondary_sidebar_bg": "alt", "secondary_sidebar_fg": "fg", "secondary_sidebar_backdrop": "alt", "card_bg": "card", "card_fg": "fg",
           "dialog_bg": "popover", "dialog_fg": "fg", "popover_bg": "popover", "popover_fg": "fg"}
    GTK4.mkdir(parents=True, exist_ok=True); STATE.mkdir(parents=True, exist_ok=True)
    (GTK4 / "boxaurora.css").write_text(f"/* {theme}: colours for libadwaita applications. Written by BoxAurora */\n@define-color accent_fg_color #ffffff;\n"
                                        + "".join(f"@define-color {k}_color {p[v]};\n" for k, v in css.items()))
    main = GTK4 / "gtk.css"
    if main.is_symlink(): print(f"{main} belongs to another theme and was left alone: libadwaita Flatpak applications will not change.")
    else:
        s = main.read_text() if main.exists() else ""
        if IMPORT not in s: main.write_text(IMPORT + "\n" + s)
    if not (STATE / "flatpak").exists(): (STATE / "flatpak").write_text("\n".join(grants(GRANTS, [])))


def flatpak_off():
    mark = STATE / "flatpak"
    if not mark.exists(): return
    grants([], mark.read_text().split("\n")); mark.unlink()
    (GTK4 / "boxaurora.css").unlink(missing_ok=True); main = GTK4 / "gtk.css"
    if main.exists() and not main.is_symlink():
        s = main.read_text().replace(IMPORT + "\n", "")
        main.write_text(s) if s.strip() else main.unlink()


if __name__ == "__main__":
    what, *rest = sys.argv[1:]
    if what == "refresh":
        if (STATE / "qt").exists() and (shutil.which("qt5ct") or shutil.which("qt6ct")): qt_on(rest[0])
        if (STATE / "flatpak").exists() and shutil.which("flatpak"): flatpak_on(rest[0])
    else:
        on, off = {"qt": (qt_on, qt_off), "flatpak": (flatpak_on, flatpak_off)}[what]
        if rest[0] == "off":
            if not (STATE / what).exists(): sys.exit(0)
            off()
        else: on(rest[1])
        again = "Log out and back in to see the change." if what == "qt" else "Close and reopen Flatpak applications to see the change."
        print(f"{'Qt' if what == 'qt' else 'Flatpak'} applications: {rest[0]}. {again}")
