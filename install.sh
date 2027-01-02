#!/usr/bin/env bash
# BoxAurora - theme for Linux Mint Cinnamon. Installs to your home folder only, no sudo needed.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
THEMES="$HOME/.themes"
ICONS="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
STATE="${XDG_CONFIG_HOME:-$HOME/.config}/boxaurora/previous-settings"

usage() { cat <<T
Usage: ./install.sh <command> [colour]

Install everything and switch to a version:
  light    light-docked    light windows and panel
  dark     dark-docked     dark windows and panel
  mixed    mixed-docked    light windows, dark panel and menu
  ("-docked" = panel attached to the screen edge instead of floating)
  Add a colour to change the purple: blue, green or orange. Example: ./install.sh dark-docked blue

Everything in one go:
  full [version] [colour]    a version plus the three options below. Example: ./install.sh full dark-docked blue
                             Asks for your password only if qt5ct and qt6ct have to be installed

Other commands:
  all          install every version without changing your current theme (a colour can be added here too)
  qt           optional: give Qt applications such as VLC the same colours and icons ("qt off" to undo)
  flatpak      optional: let Flatpak applications use the theme ("flatpak off" to undo)
  sharp-notifications        optional Cinnamon extension: notification images at their real size, not stretched
  sharp-notifications off    turn it off and remove it
  cursor off   do not use the Bibata cursor, added only where it is missing ("cursor" to bring it back)
  update       download the latest version and install it, keeping the version in use
  restore      turn off the options and go back to the theme you had before
  uninstall    the same, and remove every BoxAurora file
T
}

EXT="boxaurora-notifications@marcogiannini"
EXTDIR="${XDG_DATA_HOME:-$HOME/.local/share}/cinnamon/extensions"

color() { python3 "$HERE/tools/color.py" "$THEMES" "$ICONS" "$1" "$2"; }   # version, colour
coloured() { local d; for d in "$THEMES"/BoxAurora-*-{Blue,Green,Orange}; do if [ -d "$d" ]; then basename "$d"; fi; done; }
apps() { python3 "$HERE/tools/apps.py" "$@"; }
current() {   # version in use, without "-Docked"
  local t; t="$(gsettings get org.cinnamon.desktop.interface gtk-theme | tr -d "'")"
  case "$t" in BoxAurora-*) echo "$t";; *) echo "Choose a BoxAurora version first, for example: ./install.sh dark" >&2; return 1;; esac
}

keys=("org.cinnamon.theme name" "org.cinnamon.desktop.interface gtk-theme" "org.cinnamon.desktop.interface icon-theme"
      "org.cinnamon.desktop.wm.preferences theme" "org.x.apps.portal color-scheme")
exists() { gsettings writable "$1" "$2" >/dev/null 2>&1; }
apply() { if exists "$1" "$2"; then gsettings set "$1" "$2" "$3"; fi; }

save() {
  if [ -f "$STATE" ]; then return 0; fi
  mkdir -p "$(dirname "$STATE")"
  for k in "${keys[@]}"; do read -r s c <<<"$k"; if exists "$s" "$c"; then echo "$s $c $(gsettings get "$s" "$c")"; fi; done > "$STATE"
}

install_all() {
  local d n from to
  save
  mkdir -p "$THEMES" "$ICONS"
  for d in "$HERE"/themes/*/; do n="$(basename "$d")"; rm -rf "${THEMES:?}/$n"; cp -a "${d%/}" "$THEMES/"; done
  for d in "$HERE"/icons/*/; do n="$(basename "$d")"
    if [ -e "$ICONS/$n" ] && [ ! -f "$ICONS/$n/.boxaurora" ]; then echo "Skipping $ICONS/$n: it already exists and is not part of BoxAurora."; continue; fi
    rm -rf "${ICONS:?}/$n"; cp -a "${d%/}" "$ICONS/"
    while read -r from to; do mkdir -p "$ICONS/$n/$(dirname "$from")"; ln -s "$to" "$ICONS/$n/$from"; done < "$d/links.txt"
  done
  echo "Themes installed in $THEMES, icons in $ICONS"
}

activate() {   # name, colour scheme, desktop suffix
  apply org.cinnamon.desktop.interface gtk-theme "$1"
  apply org.cinnamon.desktop.wm.preferences theme "$1"
  apply org.cinnamon.desktop.interface icon-theme "$1"
  apply org.x.apps.portal color-scheme "$2"
  apply org.cinnamon.theme name "$1$3"
  apps refresh "$1"
  echo "$1$3 is now active. If some icons do not change, log out and back in."
}

restore() {
  if [ ! -f "$STATE" ]; then echo "No previous settings saved."; return 0; fi
  while read -r s c v; do gsettings set "$s" "$c" "$v"; done < "$STATE"
  rm -f "$STATE"; echo "Previous settings restored."
}

extension() {   # on | off
  local list new
  list="$(gsettings get org.cinnamon enabled-extensions)"
  new="$(python3 -c 'import ast, sys
v = [x for x in ast.literal_eval(sys.argv[1].replace("@as ", "")) if x != sys.argv[2]]
print(v + [sys.argv[2]] if sys.argv[3] == "on" else v)' "$list" "$EXT" "$1")"
  [ "$1" = off ] || gsettings set org.cinnamon enabled-extensions "$(python3 -c 'import ast, sys
print([x for x in ast.literal_eval(sys.argv[1].replace("@as ", "")) if x != sys.argv[2]])' "$list" "$EXT")"
  if [ "$1" = on ]; then mkdir -p "$EXTDIR"; rm -rf "${EXTDIR:?}/$EXT"; cp -r "$HERE/extension/$EXT" "$EXTDIR/"; fi
  gsettings set org.cinnamon enabled-extensions "$new"
  if [ "$1" = off ]; then rm -rf "${EXTDIR:?}/$EXT"; echo "Sharp notification images: off"; else echo "Sharp notification images: on"; fi
}

reload() {   # make Cinnamon read the new files of the theme in use
  local now; now="$(gsettings get org.cinnamon.theme name 2>/dev/null | tr -d "'")"
  case "$now" in BoxAurora-*) gsettings set org.cinnamon.theme name cinnamon; sleep 1; gsettings set org.cinnamon.theme name "$now";; esac
}

update() {
  if [ ! -d "$HERE/.git" ] || ! command -v git >/dev/null; then
    echo "Automatic updates need a copy made with git clone. Download the latest version from https://github.com/marcogiannini/boxaurora"; exit 1
  fi
  git -C "$HERE" pull --ff-only
  exec "$HERE/install.sh" --after-update
}

version() {   # Light|Dark|Mixed, colour scheme
  install_all
  if [ -n "$C" ]; then color "BoxAurora-$1" "$C"; fi
  activate "BoxAurora-$1${C:+-$C}" "$2" "$DOCKED"
  python3 "$HERE/tools/cursor.py" auto
}

full() {   # version, colour
  local v="${1:-dark}"
  case "$v" in light|dark|mixed|light-docked|dark-docked|mixed-docked) ;; *) echo "Unknown version: $v"; exit 1;; esac
  if ! command -v qt5ct >/dev/null || ! command -v qt6ct >/dev/null; then
    echo "Installing qt5ct and qt6ct, needed by Qt applications."
    sudo apt-get install -y qt5ct qt6ct || echo "Not installed: going on without them."
  fi
  "$HERE/install.sh" "$v" "${2:-}"
  "$HERE/install.sh" qt || echo "Qt applications skipped."
  "$HERE/install.sh" flatpak || echo "Flatpak applications skipped."
  "$HERE/install.sh" sharp-notifications || echo "Notification images skipped."
  echo; echo "All done. Log out and back in. To undo everything: ./install.sh restore"
}

options_off() { apps qt off; apps flatpak off; if [ -d "$EXTDIR/$EXT" ]; then extension off; fi; python3 "$HERE/tools/cursor.py" restore; }

V="${1:-}"; DOCKED=""; C=""
case "$V" in light*|dark*|mixed*|all)
  case "${2:-}" in ""|purple) ;; blue) C=Blue;; green) C=Green;; orange) C=Orange;; *) echo "Unknown colour: $2 (purple, blue, green, orange)"; exit 1;; esac;;
esac
case "$V" in *-docked) DOCKED="-Docked"; V="${V%-docked}";; esac
case "$V" in
  light) version Light prefer-light;;
  dark) version Dark prefer-dark;;
  mixed) version Mixed prefer-light;;
  full) full "${2:-}" "${3:-}";;
  all) install_all; if [ -n "$C" ]; then for d in Light Dark Mixed; do color "BoxAurora-$d" "$C"; done; fi; echo "Choose a version in System Settings > Themes.";;
  sharp-notifications) if [ "${2:-}" = off ]; then extension off; else extension on; fi;;
  qt|flatpak) if [ "${2:-}" = off ]; then apps "$V" off; else t="$(current)"; apps "$V" on "$t"; fi;;
  cursor) python3 "$HERE/tools/cursor.py" "$([ "${2:-}" = off ] && echo off || echo on)";;
  update) update;;
  --after-update) install_all; for d in $(coloured); do color "${d%-*}" "${d##*-}"; done
    reload; if t="$(current 2>/dev/null)"; then apps refresh "$t"; fi 
    if [ -d "$EXTDIR/$EXT" ]; then extension on; fi
    echo "BoxAurora $(cat "$HERE/VERSION") installed. Log out and back in to refresh title bars and open applications.";;
  restore) options_off; restore;;
  uninstall) options_off; restore
    for d in $(coloured); do rm -rf "${THEMES:?}/$d" "${THEMES:?}/$d-Docked"; if [ -f "$ICONS/$d/.boxaurora" ]; then rm -rf "${ICONS:?}/$d"; fi; done
    for d in "$HERE"/themes/*/; do rm -rf "${THEMES:?}/$(basename "$d")"; done
    for d in "$HERE"/icons/*/; do n="$(basename "$d")"; if [ -f "$ICONS/$n/.boxaurora" ]; then rm -rf "${ICONS:?}/$n"; fi; done
    echo "BoxAurora removed.";;
  *) usage;;
esac
