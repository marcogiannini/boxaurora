# BoxAurora

[Read in English](README.md)

Un tema completo in viola, blu, verde e arancio per **Linux Mint 27 / Cinnamon 6.8**: desktop, finestre, applicazioni GTK 2/3/4 e libadwaita, icone.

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

Per avere il tema e tutte le [opzioni](#opzioni) in un colpo solo:

    ./install.sh full dark-docked blue

Chiede la password solo se deve installare `qt5ct` e `qt6ct`.

In alternativa, `./install.sh all` installa tutte le versioni senza le opzioni e poi scegli da **Impostazioni di sistema > Temi**.
Le varianti `-Docked` compaiono solo nella voce del desktop: per applicazioni e icone usa la versione con lo stesso nome senza `-Docked`.

- `./install.sh update`: scarica e installa la versione più recente (vedi [CHANGELOG](CHANGELOG.md))
- `./install.sh restore`: disattiva tutte le opzioni e torna al tema che avevi prima
- `./install.sh uninstall`: fa lo stesso e cancella tutti i file di BoxAurora

Dopo un aggiornamento di BoxAurora, esci e rientra nella sessione: così anche le barre del titolo prendono i nuovi colori.

## Opzioni

Il tema funziona anche senza. Sono disattivate, modificano solo la cartella home e si annullano una alla volta con `off`, oppure tutte insieme con `./install.sh restore`.

### Applicazioni Qt

    sudo apt install qt5ct qt6ct
    ./install.sh qt

VLC, qBittorrent e altre applicazioni Qt usano gli stessi colori e le stesse icone. La prima volta esci e rientra nella sessione.

- **Cosa modifica:** le impostazioni di qt5ct e qt6ct e una riga in `~/.profile`. Le impostazioni che avevi in qt5ct e qt6ct vengono salvate e tornano con `./install.sh qt off`
- **Da sapere:** le applicazioni con un tema proprio, come KeePassXC, non cambiano. Le sessioni KDE e GNOME non vengono toccate

### Applicazioni Flatpak

    ./install.sh flatpak

Le applicazioni Flatpak GTK 3 e libadwaita seguono il tema, quelle Qt no. Chiudile e riaprile.

- **Cosa modifica:** dà a tutte le tue applicazioni Flatpak l'accesso in sola lettura a `~/.themes` e `~/.config/gtk-4.0`, e aggiunge in quest'ultima un file con i colori
- **Da sapere:** il file dei colori viene letto anche dalle applicazioni GTK 4 che non sono Flatpak

### Immagini delle notifiche

    ./install.sh sharp-notifications

Cinnamon ingrandisce tutte le immagini delle notifiche alla stessa misura. Questa estensione le mostra alla dimensione reale.

- **Cosa modifica:** aggiunge e attiva un'estensione di Cinnamon, cioè codice che gira dentro il desktop. Provata su Cinnamon 6.0 e 6.8
- **Da sapere:** un futuro aggiornamento di Cinnamon potrebbe impedirle di funzionare. Se le notifiche danno problemi, usa `./install.sh sharp-notifications off`

### Se cambi tema

Le opzioni ti seguono quando cambi versione con `install.sh`. Se scegli un altro tema dalle Impostazioni di sistema, mantengono i colori di BoxAurora: usa prima `./install.sh restore`.

### Se qualcosa va storto

    cd boxaurora
    ./install.sh restore

Poi esci e rientra. Se il desktop non si avvia, premi `Ctrl+Alt+F3`, accedi e disattiva l'estensione con questo comando, poi riavvia il computer:

    dbus-run-session gsettings set org.cinnamon enabled-extensions "[]"

Disattiva tutte le estensioni di Cinnamon: le altre le riattivi dalle Impostazioni di sistema. I pacchetti `qt5ct` e `qt6ct` non vengono rimossi: per farlo, `sudo apt remove qt5ct qt6ct`.

## Icone

Cartelle, file, dispositivi, impostazioni di Cinnamon e strumenti di Linux Mint derivano da Papirus. **I programmi di terze parti mantengono la propria icona originale**;
se ne manca ancora qualcuna si usa quella di Mint-Y, già presente in Linux Mint.
Le tre cartelle in `icons/` condividono dei file: installale con `install.sh`, non copiandole a mano.

## Cursore

BoxAurora si abbina al cursore **Bibata**, già incluso in Linux Mint: lì il tuo cursore non viene toccato. Sulle altre distribuzioni, se Bibata manca, `install.sh` lo scarica dalla [pagina ufficiale](https://github.com/ful1e5/Bibata_Cursor) in `~/.icons` e lo attiva. `./install.sh cursor off` lo toglie e rimette quello di prima.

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
- **[Abdulkaiz Khatri](https://github.com/ful1e5/Bibata_Cursor)**, autore del cursore Bibata

BoxAurora è realizzato da [Marco Giannini](https://github.com/marcogiannini) di [Marco's Box](https://marcosbox.com).

## Licenza

GPL-3.0, vedi [LICENSE](LICENSE). Mint-Y è GPL-3.0 o successiva e Papirus è GPL-3.0; entrambi sono stati modificati per BoxAurora nel dicembre 2026.
