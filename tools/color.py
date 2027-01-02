#!/usr/bin/env python3
"""Make another colour of an installed BoxAurora version.
Usage: color.py THEMES_DIR ICONS_DIR BoxAurora-Dark Blue
Creates BoxAurora-Dark-Blue (and BoxAurora-Dark-Blue-Docked) next to the purple originals.

Only purple hues are turned; lightness stays the same (OKLCH), so text is as readable as in the original."""
import math, re, shutil, sys
from pathlib import Path

HUES = {"Blue": 260, "Green": 152, "Orange": 50}
FOLDERS = {"Green": .07, "Orange": .17}   # folders are a little lighter: dark orange looks brown
PURPLE, SPAN = 289, 24          # hue of #7349e7 and how far its shades go


def to_oklch(r, g, b):
    r, g, b = (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in (r / 255, g / 255, b / 255))
    l = (.4122214708 * r + .5363325363 * g + .0514459929 * b) ** (1 / 3)
    m = (.2119034982 * r + .6806995451 * g + .1073969566 * b) ** (1 / 3)
    s = (.0883024619 * r + .2817188376 * g + .6299787005 * b) ** (1 / 3)
    a = 1.9779984951 * l - 2.428592205 * m + .4505937099 * s
    bb = .0259040371 * l + .7827717662 * m - .808675766 * s
    return .2104542553 * l + .793617785 * m - .0040720468 * s, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def to_rgb(L, C, h):
    while True:
        a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
        l, m, s = ((L + x * a + y * b) ** 3 for x, y in ((.3963377774, .2158037573), (-.1055613458, -.0638541728), (-.0894841775, -1.291485548)))
        out = (4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s,
               -.0041960863 * l - .7034186147 * m + 1.707614701 * s)
        if C < .001 or all(-.0005 <= c <= 1.0005 for c in out): break
        C *= .98                # outside sRGB: less saturated, same lightness
    return tuple(round(255 * min(1, max(0, 12.92 * c if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055))) for c in out)


def turner(hue, lift=0):
    memo = {}
    def turn(rgb):
        if rgb not in memo:
            L, C, h = to_oklch(*rgb)
            memo[rgb] = to_rgb(L + lift, C, (hue + h - PURPLE) % 360) if C > .003 and abs(h - PURPLE) <= SPAN else rgb
        return memo[rgb]
    return turn


def text(s, turn):
    def hexa(m):
        h = m[1]; full = h if len(h) == 6 else "".join(c * 2 for c in h)
        old = tuple(int(full[i:i + 2], 16) for i in (0, 2, 4)); new = turn(old)
        return m[0] if new == old else "#%02x%02x%02x" % new
    s = re.sub(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9a-zA-Z_-])", hexa, s)
    return re.sub(r"(rgba?\(\s*)(\d+)(\s*,\s*)(\d+)(\s*,\s*)(\d+)(?=\s*[,)])",
                  lambda m: "%s%d%s%d%s%d" % (lambda n: (m[1], n[0], m[3], n[1], m[5], n[2]))(turn((int(m[2]), int(m[4]), int(m[6])))), s)


def png(f, turn):
    from PIL import Image
    im = Image.open(f).convert("RGBA")
    old = im.tobytes()
    new = b"".join(bytes(turn(tuple(old[i:i + 3]))) + old[i + 3:i + 4] if old[i + 3] else old[i:i + 4] for i in range(0, len(old), 4))
    if new != old: Image.frombytes("RGBA", im.size, new).save(f)


def theme(src, dst, turn):
    shutil.rmtree(dst, ignore_errors=True); shutil.copytree(src, dst)
    for f in dst.rglob("*"):
        if not f.is_file(): continue
        if f.suffix == ".png":
            png(f, turn)
        elif f.suffix in (".css", ".svg", ".xml", ".rc", ".theme") or f.name == "gtkrc":
            s = f.read_text(encoding="utf-8"); n = text(s, turn)
            if f.name in ("index.theme", "metacity-theme-3.xml"): n = n.replace(src.name, dst.name)
            if n != s: f.write_text(n, encoding="utf-8")


def icons(src, dst, turn):
    """Folders only: everything else is inherited from the purple set."""
    shutil.rmtree(dst, ignore_errors=True)
    index = (src / "index.theme").read_text(encoding="utf-8"); sections = re.split(r"\n(?=\[)", index); keep = []
    for sec in sections[1:]:
        d = sec[1:sec.index("]")]
        apps = d.endswith("/apps")
        if "symbolic" in d or not (d.endswith("/places") or apps) or not (src / d).is_dir(): continue
        names = [src / d / "system-file-manager.svg"] if apps else sorted((src / d).iterdir())
        if "@" in d:            # same files as the normal size
            (dst / d.split("/")[0]).is_symlink() or (dst / d.split("/")[0]).symlink_to(d.split("@")[0]); keep.append((d, sec)); continue
        (dst / d).mkdir(parents=True)
        for f in names:
            if f.is_symlink(): (dst / d / f.name).symlink_to(f.readlink())
            elif f.exists(): (dst / d / f.name).write_text(text(f.read_text(encoding="utf-8"), turn), encoding="utf-8")
        keep.append((d, sec))
    plain = [d for d, _ in keep if "@" not in d]; scaled = [d for d, _ in keep if "@" in d]
    head = ["[Icon Theme]", f"Name={dst.name}", "Comment=BoxAurora with folders in another colour", f"Inherits={src.name},hicolor,Mint-Y,Adwaita",
            "Example=folder", "FollowsColorScheme=true", "Directories=" + ",".join(plain)]
    if scaled: head.append("ScaledDirectories=" + ",".join(scaled))
    (dst / "index.theme").write_text("\n".join(head) + "\n\n" + "\n\n".join(s.strip() for _, s in keep) + "\n", encoding="utf-8")
    for f in ("LICENSE", "AUTHORS"): shutil.copy(src / f, dst / f)
    (dst / ".boxaurora").touch()


if __name__ == "__main__":
    themes, icondir, base, colour = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4]
    turn = turner(HUES[colour])
    theme(themes / base, themes / f"{base}-{colour}", turn)
    theme(themes / f"{base}-Docked", themes / f"{base}-{colour}-Docked", turn)
    icons(icondir / base, icondir / f"{base}-{colour}", turner(HUES[colour], FOLDERS.get(colour, 0)))
