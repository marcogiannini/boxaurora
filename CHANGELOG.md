# Changelog

## 1.2.1

- New command `./install.sh full`: a version plus Qt, Flatpak and notification options in one go
- `./install.sh restore` now also turns off every option
- The Qt option no longer affects KDE or GNOME sessions of the same user
- The Flatpak option leaves `gtk.css` alone when it belongs to another theme
- The Bibata cursor is downloaded where it is missing, that is outside Linux Mint
- README: what each option changes and how to undo it

## 1.2

- New colours: blue, green and orange for every version, folders included. Example: `./install.sh dark-docked blue`
- New optional command `./install.sh qt`: Qt applications such as VLC use the same colours and icons
- New optional command `./install.sh flatpak`: Flatpak applications can use the theme

## 1.1

- The active window is now clearly visible in the panel, even for applications with large icons
- The Nemo icon no longer blends into the panel when its window is active
- libadwaita applications use the same plain close button as other windows
- Selected choices in libadwaita preferences use the purple accent
- System icons with a near-white body are easier to see in BoxAurora-Light
- Redesigned notifications: purple background, clearer text, accent-coloured buttons and less empty space
- Optional extension that stops Cinnamon from stretching notification images: `./install.sh sharp-notifications`
- New command `./install.sh update`

## 1.0

- First release
