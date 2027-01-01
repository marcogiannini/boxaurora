#!/usr/bin/env python3
"""Build the BoxAurora icon sets from Papirus: folders, files, devices and actions.
Third-party application icons are left out, so every program shows its own.
Usage: build_icons.py PAPIRUS-ICON-THEME_DIR OUTPUT_DIR"""
import configparser, hashlib, os, re, shutil, sys
from pathlib import Path

SRC, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
SET = {"BoxAurora-Light": ("Papirus-Light", "violet"), "BoxAurora-Dark": ("Papirus-Dark", "violet"), "BoxAurora-Mixed": ("Papirus-Light", "violet")}
# System entries that use Papirus icons: Cinnamon settings, menu categories and Linux Mint tools
SISTEMA = re.compile(r"^(cs-.+|preferences-.+|applications-.+|mint[a-z]+|mintlocale-im|driver-manager|lightdm-settings|alacarte|applets-screenshooter"
                     r"|cinnamon-virtual-keyboard|system-users|system-software-install|software-properties-mint|security-medium|printer"
                     r"|accessories-character-map|accessories-text-editor|onboard|blueman|gufw|nvidia-settings)$")
ALIAS = {"mintsysadm-settings-user": "cs-user", "mintsysadm-users": "cs-user-accounts", "mintlocale": "cs-language", "keyboard": "cs-keyboard",
         "cinnamon-preferences-color": "cs-color", "cinnamon-session-properties": "cs-startup-programs"}
ESCLUSI = {"apps", "categories", "panel"}   # "panel" holds application icons for the system tray
COLORI = sorted((f.stem[5:-5] for f in (SRC / "Papirus/48x48/places").glob("user-*-home.svg")), key=len, reverse=True)
ALTRI = re.compile(r"^(folder|user)-(%s)(-|$)" % "|".join(COLORI))
APP = {f.stem for f in (SRC / "Papirus/48x48/apps").iterdir()} | {"printer"}   # names reserved for applications

for nome, (base, colore) in SET.items():
    tema, dest = SRC / base, OUT / nome
    shutil.rmtree(dest, ignore_errors=True); dest.mkdir(parents=True)
    idx = configparser.RawConfigParser(strict=False); idx.optionxform = str
    idx.read(tema / "index.theme", encoding="utf-8")
    tenute = {"Directories": [], "ScaledDirectories": []}
    for chiave, lista in tenute.items():
        for d in filter(None, (x.strip() for x in idx.get("Icon Theme", chiave, fallback="").split(","))):
            taglia, _, tipo = d.partition("/"); simbolica = "symbolic" in d; ultimo = d.split("/")[-1]
            if d.split("/")[0].split("@")[0] in ("42x42", "84x84"): continue   # only application icons live here
            if not (tema / d).is_dir() or not idx.has_section(d) or (ultimo in ESCLUSI and tipo != "apps"): continue
            # small dark glyphs are unreadable on the dark menu: use coloured folders instead
            if nome.endswith("Mixed") and tipo == "places" and re.match(r"(16|18|22)x", taglia): continue
            if "@" in taglia:
                lk = dest / taglia
                if not lk.is_symlink(): lk.symlink_to(taglia.split("@")[0])
                lista.append(d); continue
            if "symbolic-up-to" in taglia or "symbolic-up-to" in d:
                sopra = Path(d).parent; reale = tema / sopra
                if reale.is_symlink():
                    if not (dest / sopra).is_symlink(): (dest / sopra).symlink_to(os.readlink(reale))
                    lista.append(d); continue
            qui = dest / d; qui.mkdir(parents=True); visti = {}
            nomi = {f.name for f in (tema / d).iterdir()}
            if tipo == "apps":
                scelte = {n: tema / d / n for n in nomi if SISTEMA.match(Path(n).stem)}
                scelte |= {f"{a}.svg": tema / d / f"{b}.svg" for a, b in ALIAS.items() if f"{b}.svg" in nomi}
                scelte["system-file-manager.svg"] = SRC / f"Papirus/{taglia}/places/folder-{colore}.svg"   # Nemo
                for n, f in sorted(scelte.items()):
                    if not f.exists(): continue
                    dati = f.read_bytes()
                    if nome.endswith("Light") and n != "system-file-manager.svg": dati = re.sub(rb"#e4e4e4", b"#aea4cb", dati, flags=re.I)   # near-white bodies vanish on light menus
                    h = hashlib.sha1(dati).digest()
                    if h in visti: (qui / n).symlink_to(visti[h])
                    else: (qui / n).write_bytes(dati); visti[h] = n
                lista.append(d); continue
            for n in sorted(nomi, key=lambda n: (len(n), n)):
                stem = Path(n).stem
                if ALTRI.match(stem): continue
                if ultimo not in ("mimetypes", "emotes") and not simbolica and stem in APP: continue
                f = tema / d / n
                if ultimo == "places" and not simbolica:
                    # links such as "gtk-directory -> folder -> folder-blue": switch to the chosen colour
                    vero = f.resolve().name
                    f = f.resolve().parent / vero.replace("-blue", f"-{colore}", 1) if ALTRI.match(Path(vero).stem) else f
                if not f.exists(): f = tema / d / n
                if not f.exists(): continue
                dati = f.read_bytes(); h = hashlib.sha1(dati).digest()
                if h in visti: (qui / n).symlink_to(visti[h])
                else: (qui / n).write_bytes(dati); visti[h] = n
            lista.append(d)
    righe = ["[Icon Theme]", f"Name={nome}", "Comment=Folders, files and system icons from Papirus, original icons for third-party applications",
             "Inherits=hicolor,Mint-Y,Adwaita", "Example=folder", "FollowsColorScheme=true"]
    righe += [f"{k}={','.join(v)}" for k, v in tenute.items() if v] + [""]
    for d in tenute["Directories"] + tenute["ScaledDirectories"]: righe += [f"[{d}]"] + [f"{k}={v}" for k, v in idx.items(d)] + [""]
    (dest / "index.theme").write_text("\n".join(righe), encoding="utf-8")
    (dest / ".boxaurora").touch()
    for f in ("LICENSE", "AUTHORS"): shutil.copy(SRC / f, dest / f)
    print(nome, sum(1 for p in dest.rglob("*") if p.is_file() and not p.is_symlink()), "files")

# Folders identical to those in BoxAurora-Light become links, to avoid tripling the files
def impronta(c): return [(p.name, os.readlink(p) if p.is_symlink() else p.read_bytes() if p.is_file() else None) for p in sorted(c.iterdir())]
primo = OUT / "BoxAurora-Light"
for nome in list(SET)[1:]:
    for c in sorted((p for p in (OUT / nome).rglob("*") if p.is_dir() and not p.is_symlink()), key=lambda p: -len(p.parts)):
        rel = c.relative_to(OUT / nome); gemella = primo / rel
        if gemella.is_dir() and not gemella.is_symlink() and impronta(c) == impronta(gemella):
            shutil.rmtree(c); c.symlink_to(os.path.relpath(gemella, c.parent))

# Every link points straight to the real file or folder: 7-Zip rejects chained links
for p in sorted(p for n in SET for p in (OUT / n).rglob("*") if p.is_symlink()):
    vero = os.path.relpath(p.resolve(), p.parent.resolve())
    if os.readlink(p) != vero: p.unlink(); p.symlink_to(vero)

# Folder links are not shipped (archive managers reject them): install.sh creates them from this list
for nome in SET:
    voci = [p for p in sorted((OUT / nome).rglob("*")) if p.is_symlink() and p.is_dir()]
    (OUT / nome / "links.txt").write_text("".join(f"{p.relative_to(OUT / nome)} {os.readlink(p)}\n" for p in voci))
    for p in voci: p.unlink()
