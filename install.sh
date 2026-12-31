#!/usr/bin/env bash
# BoxAurora - theme for Linux Mint Cinnamon. Installs to your home folder only, no sudo needed.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
THEMES="$HOME/.themes"
ICONS="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
STATE="${XDG_CONFIG_HOME:-$HOME/.config}/boxaurora/previous-settings"

usage() { cat <<T
Usage: ./install.sh <command>

Install everything and switch to a version:
  light    light-docked    light windows and panel
  dark     dark-docked     dark windows and panel
  mixed    mixed-docked    light windows, dark panel and menu
  ("-docked" = panel attached to the screen edge instead of floating)

Other commands:
  all          install every version without changing your current theme
  restore      go back to the settings you had before
  uninstall    restore and remove BoxAurora
T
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
  echo "$1$3 is now active. If some icons do not change, log out and back in."
}

restore() {
  if [ ! -f "$STATE" ]; then echo "No previous settings saved."; return 0; fi
  while read -r s c v; do gsettings set "$s" "$c" "$v"; done < "$STATE"
  rm -f "$STATE"; echo "Previous settings restored."
}

V="${1:-}"; DOCKED=""
case "$V" in *-docked) DOCKED="-Docked"; V="${V%-docked}";; esac
case "$V" in
  light) install_all; activate BoxAurora-Light prefer-light "$DOCKED";;
  dark) install_all; activate BoxAurora-Dark prefer-dark "$DOCKED";;
  mixed) install_all; activate BoxAurora-Mixed prefer-light "$DOCKED";;
  all) install_all; echo "Choose a version in System Settings > Themes.";;
  restore) restore;;
  uninstall) restore
    for d in "$HERE"/themes/*/; do rm -rf "${THEMES:?}/$(basename "$d")"; done
    for d in "$HERE"/icons/*/; do n="$(basename "$d")"; if [ -f "$ICONS/$n/.boxaurora" ]; then rm -rf "${ICONS:?}/$n"; fi; done
    echo "BoxAurora removed.";;
  *) usage;;
esac
