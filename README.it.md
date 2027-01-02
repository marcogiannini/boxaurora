# BoxAurora

[Read in English](README.md)

Un tema viola completo per **Linux Mint 27 / Cinnamon 6.8**: desktop, finestre, applicazioni GTK 2/3/4 e libadwaita, icone.

![BoxAurora Light](screenshots/light.jpg)

BoxAurora trae ispirazione dai mockup **Tokamak** di Niccolò Venerandi, pubblicati in [A proposal for a new KDE styling system](https://thelibre.news/a-proposal-for-a-new-kde-styling-system/). È un adattamento indipendente per Cinnamon, non affiliato a KDE né all'autore dei mockup.

## Versioni

Tutte le versioni hanno lo stesso accento e le stesse cartelle viola. Ognuna esiste con il pannello staccato dai bordi o, nella variante **-Docked**, attaccato al bordo dello schermo.

### BoxAurora-Light

Finestre, pannello e menu chiari.

![BoxAurora Light Docked](screenshots/light-docked.png)

### BoxAurora-Dark

Finestre, pannello e menu scuri.

![BoxAurora Dark](screenshots/dark.jpg)
![BoxAurora Dark Docked](screenshots/dark-docked.png)

### BoxAurora-Mixed

Finestre chiare, pannello e menu scuri.

![BoxAurora Mixed](screenshots/mixed.jpg)
![BoxAurora Mixed Docked](screenshots/mixed-docked.png)

*Le schermate dei colori e delle versioni Docked sono state realizzate su Cinnamon 6.0, le altre su Linux Mint 27 con Cinnamon 6.8.*

## Colori

Il viola è il colore predefinito. Ogni versione è disponibile anche in **blu, verde e arancio**, cartelle comprese: basta aggiungere il colore al comando (`blue`, `green`, `orange`).

    ./install.sh dark-docked blue

![BoxAurora in blu, verde e arancio](screenshots/colours.jpg)

## Installazione

    git clone --depth 1 https://github.com/marcogiannini/boxaurora
    cd boxaurora
    ./install.sh mixed-docked

Versioni disponibili: `light`, `dark`, `mixed`, `light-docked`, `dark-docked`, `mixed-docked`.
Non servono i permessi di amministratore né altri pacchetti.

In alternativa, `./install.sh all` installa tutto e poi scegli da **Impostazioni di sistema > Temi**.
Le varianti `-Docked` compaiono solo nella voce del desktop: per applicazioni e icone usa la versione con lo stesso nome senza `-Docked`.

- `./install.sh update`: scarica e installa la versione più recente (vedi [CHANGELOG](CHANGELOG.md))
- `./install.sh sharp-notifications`: estensione facoltativa di Cinnamon che mostra le immagini delle notifiche alla dimensione reale, senza ingrandirle (aggiungi `off` per toglierla)
- `./install.sh restore`: torna al tema che avevi prima
- `./install.sh uninstall`: ripristina e cancella BoxAurora

Dopo un aggiornamento di BoxAurora, esci e rientra nella sessione: così anche le barre del titolo prendono i nuovi colori.

## Applicazioni Qt e Flatpak

Sono entrambe facoltative e modificano solo la cartella home.

- **Qt** (VLC, qBittorrent e altre): `sudo apt install qt5ct qt6ct`, poi `./install.sh qt`, quindi esci e rientra. Le applicazioni con un tema proprio, come KeePassXC, non cambiano
- **Flatpak**: `./install.sh flatpak`, poi riapri le applicazioni. Dà loro accesso in sola lettura al tema. Lo seguono le applicazioni GTK 3 e libadwaita, non quelle Qt

Si aggiornano da sole quando cambi versione con `install.sh`. Aggiungi `off` a uno dei due comandi per annullarlo.

## Icone

Cartelle, file, dispositivi, impostazioni di Cinnamon e strumenti di Linux Mint derivano da Papirus. **I programmi di terze parti mantengono la propria icona originale**;
se ne manca ancora qualcuna si usa quella di Mint-Y, già presente in Linux Mint.
Le tre cartelle in `icons/` condividono dei file: installale con `install.sh`, non copiandole a mano.

## Sfondi

Se volete degli sfondi carini da abbinare al tema, potete scaricarli dal mio repository [BoxWall](https://github.com/marcogiannini/boxwall). La maggior parte è disponibile sia per desktop sia per smartphone.

## Ricompilare

I colori sono in `src/palette-*.scss`. Servono `sassc`, `python3-pil` e `python3-numpy`.

    git clone --depth 1 https://github.com/linuxmint/mint-themes
    git clone --depth 1 https://github.com/PapirusDevelopmentTeam/papirus-icon-theme
    python3 src/build.py mint-themes themes
    python3 src/build_icons.py papirus-icon-theme icons

## Ringraziamenti

BoxAurora esiste grazie al lavoro di altre persone. Un grazie a:

- **[Niccolò Venerandi](https://thelibre.news/a-proposal-for-a-new-kde-styling-system/)**, autore dei mockup Tokamak che hanno ispirato l'aspetto di questo tema
- **[Clement Lefebvre e il team di Linux Mint](https://github.com/linuxmint/mint-themes)**, autori di Mint-Y, la base dei temi per Cinnamon, GTK e bordi delle finestre
- **[Alexey Varfolomeev e il Papirus Development Team](https://github.com/PapirusDevelopmentTeam/papirus-icon-theme)**, autori del tema di icone Papirus, la base delle icone. L'elenco completo di chi ha contribuito è in [AUTHORS](icons/BoxAurora-Light/AUTHORS)

BoxAurora è realizzato da [Marco Giannini](https://github.com/marcogiannini) di [Marco's Box](https://marcosbox.com).

## Licenza

GPL-3.0, vedi [LICENSE](LICENSE). Mint-Y è GPL-3.0 o successiva e Papirus è GPL-3.0; entrambi sono stati modificati per BoxAurora nel dicembre 2026.
