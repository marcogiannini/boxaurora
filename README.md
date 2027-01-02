# BoxAurora

[Leggi in italiano](README.it.md)

A complete theme in purple, blue, green and orange for **Linux Mint 27 / Cinnamon 6.8**: desktop, windows, GTK 2/3/4 and libadwaita applications, and icons.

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

To get the theme and all the [options](#options) in one go:

    ./install.sh full dark-docked blue

It asks for your password only if `qt5ct` and `qt6ct` have to be installed.

Alternatively, `./install.sh all` installs every version without the options, then you choose from **System Settings > Themes**.
The `-Docked` variants only appear in the desktop entry: for applications and icons, use the version with the same name without `-Docked`.

- `./install.sh update`: download and install the latest version (see [CHANGELOG](CHANGELOG.md))
- `./install.sh restore`: turn off all the options and go back to the theme you had before
- `./install.sh uninstall`: the same, and remove every BoxAurora file

After updating BoxAurora, log out and back in so that window title bars pick up the new colours.

## Options

The theme works without these. They are off by default, write only to your home folder, and can be undone one by one with `off`, or all together with `./install.sh restore`.

### Qt applications

    sudo apt install qt5ct qt6ct
    ./install.sh qt

VLC, qBittorrent and other Qt applications use the same colours and icons. Log out and back in the first time.

- **What it changes:** the qt5ct and qt6ct settings, and one line in `~/.profile`. Your previous qt5ct and qt6ct settings are saved and come back with `./install.sh qt off`
- **Good to know:** applications with their own theme, such as KeePassXC, do not change. KDE and GNOME sessions are not affected

### Flatpak applications

    ./install.sh flatpak

GTK 3 and libadwaita Flatpak applications follow the theme, Qt ones do not. Close and reopen them.

- **What it changes:** gives all your Flatpak applications read-only access to `~/.themes` and `~/.config/gtk-4.0`, and adds a colour file to the latter
- **Good to know:** the colour file is also read by GTK 4 applications that are not Flatpaks

### Notification images

    ./install.sh sharp-notifications

Cinnamon stretches every notification image to the same size. This extension shows them at their real size.

- **What it changes:** adds and enables a Cinnamon extension, which is code running inside the desktop. Tested on Cinnamon 6.0 and 6.8
- **Good to know:** a future Cinnamon update could make it stop working. If notifications misbehave, run `./install.sh sharp-notifications off`

### Changing theme

The options follow you when you switch version with `install.sh`. If you choose another theme from System Settings, they keep the BoxAurora colours: run `./install.sh restore` first.

### If something goes wrong

    cd boxaurora
    ./install.sh restore

Then log out and back in. If the desktop does not start, press `Ctrl+Alt+F3`, log in and turn off the extension with this command, then restart the computer:

    dbus-run-session gsettings set org.cinnamon enabled-extensions "[]"

It turns off all Cinnamon extensions; you can enable the others again from System Settings. The `qt5ct` and `qt6ct` packages are not removed: to do so, run `sudo apt remove qt5ct qt6ct`.

## Icons

Folders, files, devices, Cinnamon settings and Linux Mint tools are based on Papirus. **Third-party applications keep their original icons**;
anything still missing uses the Mint-Y icon that ships with Linux Mint.
The three folders in `icons/` share files: install them with `install.sh` instead of copying them by hand.

## Cursor

BoxAurora goes with the **Bibata** cursor, which Linux Mint already includes: there, your cursor is not touched. On other distributions, if Bibata is missing, `install.sh` downloads it from its [official page](https://github.com/ful1e5/Bibata_Cursor) to `~/.icons` and uses it. `./install.sh cursor off` removes it and brings back the previous one.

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
- **[Abdulkaiz Khatri](https://github.com/ful1e5/Bibata_Cursor)**, author of the Bibata cursor

BoxAurora is made by [Marco Giannini](https://github.com/marcogiannini) of [Marco's Box](https://marcosbox.com).

## License

GPL-3.0, see [LICENSE](LICENSE). Mint-Y is GPL-3.0 or later and Papirus is GPL-3.0; both were modified for BoxAurora in December 2026.
