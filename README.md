# BoxAurora

[Leggi in italiano](README.it.md)

A complete purple theme for **Linux Mint 27 / Cinnamon 6.8**: desktop, windows, GTK 2/3/4 and libadwaita applications, and icons.

![BoxAurora Light](screenshots/light.jpg)

BoxAurora draws its inspiration from the **Tokamak** mockups by Niccolò Venerandi, published in [A proposal for a new KDE styling system](https://thelibre.news/a-proposal-for-a-new-kde-styling-system/). It is an independent adaptation for Cinnamon, not affiliated with KDE or with the author of the mockups.

## Versions

All versions share the same purple accent and purple folders. Each one comes with a floating panel or, in the **-Docked** variant, with the panel attached to the screen edge.

### BoxAurora-Light

Light windows, panel and menu.

![BoxAurora Light Docked](screenshots/light-docked.png)

### BoxAurora-Dark

Dark windows, panel and menu.

![BoxAurora Dark](screenshots/dark.jpg)
![BoxAurora Dark Docked](screenshots/dark-docked.png)

### BoxAurora-Mixed

Light windows, dark panel and menu.

![BoxAurora Mixed](screenshots/mixed.jpg)
![BoxAurora Mixed Docked](screenshots/mixed-docked.png)

*The Docked and colour screenshots were taken on Cinnamon 6.0, the others on Linux Mint 27 with Cinnamon 6.8.*

## Colours

Purple is the default. Every version also comes in **blue, green and orange**, folders included: add the colour to the command.

    ./install.sh dark-docked blue

![BoxAurora in blue, green and orange](screenshots/colours.jpg)

## Installation

    git clone --depth 1 https://github.com/marcogiannini/boxaurora
    cd boxaurora
    ./install.sh mixed-docked

Available versions: `light`, `dark`, `mixed`, `light-docked`, `dark-docked`, `mixed-docked`.
No administrator rights or extra packages are needed.

Alternatively, `./install.sh all` installs everything, then you choose from **System Settings > Themes**.
The `-Docked` variants only appear in the desktop entry: for applications and icons, use the version with the same name without `-Docked`.

- `./install.sh update`: download and install the latest version (see [CHANGELOG](CHANGELOG.md))
- `./install.sh sharp-notifications`: optional Cinnamon extension that shows notification images at their real size instead of stretching them (add `off` to remove it)
- `./install.sh restore`: go back to the theme you had before
- `./install.sh uninstall`: restore and remove BoxAurora

After updating BoxAurora, log out and back in so that window title bars pick up the new colours.

## Qt and Flatpak applications

Both are optional and written only to your home folder.

- **Qt** (VLC, qBittorrent and others): `sudo apt install qt5ct qt6ct`, then `./install.sh qt`, then log out and back in. Applications with their own theme, such as KeePassXC, are not affected
- **Flatpak**: `./install.sh flatpak`, then reopen the applications. It gives them read-only access to the theme. GTK 3 and libadwaita applications follow it, Qt ones do not

They follow you when you switch version with `install.sh`. Add `off` to either command to undo it.

## Icons

Folders, files, devices, Cinnamon settings and Linux Mint tools are based on Papirus. **Third-party applications keep their original icons**;
anything still missing uses the Mint-Y icon that ships with Linux Mint.
The three folders in `icons/` share files: install them with `install.sh` instead of copying them by hand.

## Wallpapers

Looking for some nice wallpapers to go with the theme? You can download them from my [BoxWall](https://github.com/marcogiannini/boxwall) repository. Most of them come in both desktop and smartphone formats.

## Building from source

Colours are in `src/palette-*.scss`. You need `sassc`, `python3-pil` and `python3-numpy`.

    git clone --depth 1 https://github.com/linuxmint/mint-themes
    git clone --depth 1 https://github.com/PapirusDevelopmentTeam/papirus-icon-theme
    python3 src/build.py mint-themes themes
    python3 src/build_icons.py papirus-icon-theme icons

## Credits

BoxAurora exists thanks to the work of others. Many thanks to:

- **[Niccolò Venerandi](https://thelibre.news/a-proposal-for-a-new-kde-styling-system/)**, author of the Tokamak mockups that inspired the look of this theme
- **[Clement Lefebvre and the Linux Mint team](https://github.com/linuxmint/mint-themes)**, authors of Mint-Y, the base for the Cinnamon, GTK and window border themes
- **[Alexey Varfolomeev and the Papirus Development Team](https://github.com/PapirusDevelopmentTeam/papirus-icon-theme)**, authors of the Papirus icon theme, the base for the icons. The full list of contributors is in [AUTHORS](icons/BoxAurora-Light/AUTHORS)

BoxAurora is made by [Marco Giannini](https://github.com/marcogiannini) of [Marco's Box](https://marcosbox.com).

## License

GPL-3.0, see [LICENSE](LICENSE). Mint-Y is GPL-3.0 or later and Papirus is GPL-3.0; both were modified for BoxAurora in December 2026.
