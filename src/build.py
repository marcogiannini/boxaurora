#!/usr/bin/env python3
"""Build the BoxAurora themes from the Mint-Y sources.
Usage: build.py MINT-THEMES_DIR OUTPUT_DIR
Requires: sassc, python3-pil, python3-numpy"""
import re, shutil, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image

QUI = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]).resolve() / "src/Mint-Y"
OUT = Path(sys.argv[2]).resolve()
VERDE = np.array([0x35, 0xA8, 0x54], float)
TEMI = {"BoxAurora-Light": ("light", "#7349e7"), "BoxAurora-Dark": ("dark", "#7349e7"),
        "BoxAurora-Mixed": ("light", "#7349e7")}  # light windows, dark panel and menu
leggi = lambda n: (QUI / n).read_text()

def ricolora_png(f, accento):
    im = np.array(Image.open(f).convert("RGBA")).astype(float)
    rgb, new = im[..., :3], np.array([int(accento[i:i+2], 16) for i in (1, 3, 5)], float)
    croma = rgb[..., 1] - np.minimum(rgb[..., 0], rgb[..., 2])
    k = np.clip(croma / (VERDE[1] - VERDE[0]), 0, 1)[..., None]
    im[..., :3] = np.clip(rgb - k * VERDE + k * new, 0, 255)
    Image.fromarray(im.round().astype("uint8")).save(f)

def sass(cartella, principale, dest, accento, palette, marcatore, extra, prologo=""):
    with tempfile.TemporaryDirectory() as t:
        s = Path(t) / "sass"; shutil.copytree(cartella, s)
        c = s / "_colors.scss"; testo = c.read_text()
        assert testo.count(marcatore) == 1, (c, marcatore)
        testo = re.sub("#35a854", accento, testo, flags=re.I).replace(marcatore, leggi(palette) + "\n" + marcatore)
        # sidebar uses the same colour as the main view
        testo = testo.replace("darken($bg_color, 1%);", "$base_color;")
        c.write_text(testo)
        (s / "_boxaurora.scss").write_text(prologo + leggi(extra))
        p = s / principale; p.write_text(p.read_text().rstrip() + "\n@import 'boxaurora';\n")
        subprocess.run(["sassc", str(p), str(dest)], check=True)

for nome, (var, acc) in TEMI.items():
    d = OUT / nome
    shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    scuro = var == "dark"
    # GTK 3 e 4
    for v in ("3", "4"):
        g = d / f"gtk-{v}.0"; g.mkdir()
        shutil.copytree(SRC / f"gtk-{v}.0/assets", g / "assets")
        for fdest, f in (("gtk.css", "gtk-dark.scss" if scuro else "gtk.scss"), ("gtk-dark.css", "gtk-dark.scss")):
            a = acc
            sass(SRC / f"gtk-{v}.0/sass", f, g / fdest, a, "palette-gtk.scss", "// FG colors", f"extra-gtk{v}.scss")
        for p in (g / "assets").rglob("*.png"): ricolora_png(p, acc)
    # GTK 2
    shutil.copytree(SRC / ("gtk-2.0/assets-dark" if scuro else "gtk-2.0/assets"), d / "gtk-2.0/assets")
    for p in (d / "gtk-2.0/assets").rglob("*.png"): ricolora_png(p, acc)
    for f in ("apps.rc", "main.rc", "panel.rc"): shutil.copy(SRC / "gtk-2.0" / f, d / "gtk-2.0")
    suf = "-dark" if scuro else ""
    shutil.copy(SRC / f"gtk-2.0/menubar-toolbar{suf}.rc", d / "gtk-2.0/menubar-toolbar.rc")
    rc = (SRC / f"gtk-2.0/gtkrc{suf}").read_text()
    col = dict(base_color="#1c1823", bg_color="#221d2b", fg_color="#eceaf2", text_color="#eceaf2", menu_bg="#221d2b", notebook_bg="#1c1823") if scuro else \
          dict(base_color="#f7f6fc", bg_color="#f1eff9", fg_color="#26232e", text_color="#26232e", menu_bg="#f7f6fc", notebook_bg="#f7f6fc")
    col.update(selected_bg_color=acc, tooltip_bg_color=acc)
    for k, x in col.items(): rc = re.sub(rf'(["n]){k}:#\w{{6}}', rf"\g<1>{k}:{x}", rc)
    (d / "gtk-2.0/gtkrc").write_text(rc)
    # Window borders
    m = d / "metacity-1"; shutil.copytree(SRC / "metacity-1", m)
    x = (m / "metacity-theme-3.xml").read_text()
    x = x.replace("<name>Mint-Y</name>", f"<name>{nome}</name>").replace("#35a854", acc)
    x = re.sub(r'(<draw_ops name="close_(?:focused|unfocused)">\s*)<image filename="button-bg\.svg"[^>]*/>\s*', r"\1", x)
    for stato in ("focused", "unfocused"):
        x = re.sub(rf'(<draw_ops name="close_{stato}">\s*<image filename="close-icon\.svg" colorize=")C_icon_close_bg', rf"\1C_icon_bg_{stato}", x)
    x = x.replace('"shade/gtk:custom(selected_bg_color,%s)/1.14"' % acc, '"#e5484d"').replace('"shade/gtk:custom(selected_bg_color,%s)/0.8"' % acc, '"#c4353a"')
    x = x.replace('rounded_top_left="8" rounded_top_right="8"', 'rounded_top_left="10" rounded_top_right="10"')
    (m / "metacity-theme-3.xml").write_text(x)
    tratto = '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16"><path d="%s" fill="none" stroke="#808080" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/></svg>\n'
    for f, p in {"min": "M3.5 6 8 10.5 12.5 6", "max": "M3.5 10 8 5.5 12.5 10", "restore": "M8 3.5 12.5 8 8 12.5 3.5 8Z", "close": "M4 4 12 12M12 4 4 12"}.items():
        (m / f"{f}-icon.svg").write_text(tratto % p)
    # libadwaita / libadapta
    for lib in SRC.glob("lib*-1.*"):
        shutil.copytree(lib, d / lib.name)
        base = leggi("extra-libadwaita.css"); chiaro, dark = base.split("@media (prefers-color-scheme: dark) {")
        dark = dark.rstrip().rstrip("}")
        if (d / lib.name / "gtk.css").exists(): agg = {"gtk.css": base}
        else: agg = {"defaults-light.css": chiaro, "defaults-dark.css": dark + "\n@define-color accent_fg_color #ffffff;\n"}
        for f in (d / lib.name).glob("*.css"):
            if "button.close" in f.read_text():
                with open(f, "a") as h: h.write(leggi("extra-libadwaita-buttons.css"))
        for f, t in agg.items():
            q = d / lib.name / f
            q.write_text(re.sub("#35a854", acc, q.read_text(), flags=re.I))
            with open(d / lib.name / f, "a") as h: h.write(t)
    # Cinnamon
    c = d / "cinnamon"; c.mkdir()
    misto = nome.endswith("-Mixed")
    if misto: var, scuro = "dark", True
    shutil.copytree(SRC / "cinnamon/common-assets", c / "common-assets")
    shutil.copytree(SRC / f"cinnamon/{var}-assets", c / f"{var}-assets")
    for s in c.rglob("*.svg"): s.write_text(re.sub("#35a854", acc, s.read_text(), flags=re.I))
    for lato, (x0, y0, w, h) in dict(bottom=(6, 2, 388, 396), top=(6, 2, 388, 396), left=(2, 6, 396, 388), right=(2, 6, 396, 388)).items():
        vert = lato in ("left", "right")
        c1, c2, op, bordo = ("#39272c", "#281c36", .94, "#ffffff") if scuro else ("#f3e5e1", "#e3dcf9", .95, "#26232e")
        if vert: c1, c2 = c2, c1
        (c / f"{var}-assets/panel").mkdir(exist_ok=True)
        (c / f"{var}-assets/panel/ba-{lato}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400"><defs><linearGradient id="g" x1="0" y1="0" x2="{int(not vert)}" y2="{int(vert)}">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs>'
            f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="9" fill="url(#g)" fill-opacity="{op}" stroke="{bordo}" stroke-opacity=".14"/></svg>')
    hov, hop = ("#8660f5", .32) if scuro else ("#7349e7", .17)
    for n, r in dict(active=f'<rect x="0" y="5" width="60" height="50" rx="7" fill="{acc}"/>',
                     hover=f'<rect x="0" y="5" width="60" height="50" rx="7" fill="{hov}" fill-opacity="{hop}"/>').items():
        (c / f"{var}-assets/panel/ba-tile-{n}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="60" height="60">{r}</svg>')
    # Two versions: floating panel and, separately, panel attached to the edge ("-Docked", desktop theme only)
    fisso = OUT / f"{nome}-Docked"; shutil.rmtree(fisso, ignore_errors=True)
    (c / f"{var}-assets/panel/ba-open.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40"><rect x="13" y="36.6" width="14" height="2.4" rx="1.2" fill="{"#a48bf5" if scuro else acc}"/></svg>')
    shutil.copytree(c, fisso / "cinnamon")
    for cart, stac in ((c, "true"), (fisso / "cinnamon", "false")):
        # Active window: tile almost as tall as the panel plus a line below the icon, so large icons never hide it
        tile, line = ("#b9a8f7", "#7349e7") if scuro else ("#c6b8f6", "#7349e7")
        y, h, ly, lh = (3.5, 53, 55.2, 2.6) if stac == "true" else (1, 58, 56.5, 3)
        (cart / f"{var}-assets/panel/ba-tile-window.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" width="60" height="60"><rect x="0" y="{y}" width="60" height="{h}" rx="6" fill="{tile}"/>'
            f'<rect x="5" y="{ly}" width="50" height="{lh}" rx="1.3" fill="{line}"/></svg>')
        sass(SRC / "cinnamon/sass", "cinnamon-dark.scss" if scuro else "cinnamon.scss", cart / "cinnamon.css", acc, "palette-cinnamon.scss", "// General", "extra-cinnamon.scss", f"$ba_floating: {stac};\n")
        mini = QUI / f"thumbnails/{cart.parent.name}.png"
        if mini.exists(): shutil.copy(mini, cart / "thumbnail.png")
    (d / "index.theme").write_text(f"[Desktop Entry]\nType=X-GNOME-Metatheme\nName={nome}\nComment=Cinnamon theme based on Mint-Y\nEncoding=UTF-8\n\n[X-GNOME-Metatheme]\nGtkTheme={nome}\nMetacityTheme={nome}\nIconTheme={nome}\nCursorTheme=Bibata-Modern-Classic\nButtonLayout=:minimize,maximize,close\n")
    resti = [str(p.relative_to(d)) for p in d.rglob("*") if p.is_file() and p.suffix != ".png" and b"35a854" in p.read_bytes().lower()]
    print(nome, "ok; leftover green:", resti)
