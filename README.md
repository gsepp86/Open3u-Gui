# Open3u-Gui

Un'interfaccia grafica (GUI) leggera, moderna e open-source ispirata alla semplicità di
3uTools, testata su Linux Mint e MX Linux e disponibile anche per macOS e Windows.

**Open3u-Gui** agisce esclusivamente come *wrapper grafico* attorno agli strumenti ufficiali
da riga di comando della suite `libimobiledevice` (`idevicerestore`, `ideviceinfo`,
`irecovery`). Non include binari proprietari o precompilati: il motore sottostante si
aggiorna in modo indipendente tramite il gestore pacchetti del sistema (es. Homebrew / `apt`).

![icona](assets/icon-256.png)

---

## Funzionalità principali

* **Controllo automatico dell'ambiente:** verifica all'avvio che `idevicerestore`,
  `ideviceinfo`, `irecovery` siano nel `PATH` e che il demone `usbmuxd` sia attivo
  (`systemctl is-active usbmuxd`, processo `usbmuxd`, oppure *Apple Mobile Device Service*
  su Windows). Il pulsante **Apri Open3u** si abilita solo con i requisiti obbligatori
  soddisfatti, e accanto a ogni voce mancante compare il comando di installazione.
* **Dashboard dispositivo:** lettura rapida di nome, modello, versione iOS, build, numero di
  serie, modello, UDID, IMEI e modalità attuale (Normale, Recovery, DFU); in Recovery/DFU
  i dati arrivano da `irecovery -q` (ECID, iBoot).
* **Upgrade (Salva Dati):** `idevicerestore --latest` — aggiorna iOS mantenendo i dati
  utente (ripristino di tipo *update*), utile anche per uscire da bootloop da memoria piena.
* **Flash Pulito (Cancella Tutto):** `idevicerestore --erase --latest` con conferma
  obbligatoria prima dell'avvio.
* **Flash da Firmware Locale:** selezione di un file `.ipsw` dal computer, controllo che sia
  un archivio valido e ripristino con `idevicerestore /percorso/file.ipsw`, con opzione
  `--erase` per la cancellazione dei dati.
* **Utility Recovery:** uscita rapida dalla Recovery/DFU (`irecovery -n`).
* **Log e barra di avanzamento:** l'output del comando arriva in tempo reale nella console
  (pseudo terminale, così i tool non bufferizzano) e la barra di progresso diventa
  determinata quando compare una percentuale (`[ 42% ]`, `progress 42`, `step 3/40`),
  restando animata negli altri casi. Il pulsante **Interrompi** termina il processo.

---

## Requisiti di sistema (dipendenze esterne)

L'applicazione richiede che gli strumenti di base siano già installati nel `PATH` di sistema.

### 1. Base USB (Linux Mint / MX Linux / Debian / Ubuntu)

```bash
sudo apt update && sudo apt install -y usbmuxd libimobiledevice-utils python3-tk
```

### 2. Motore di flashing aggiornato

```bash
brew install idevicerestore libirecovery        # macOS / Linux con Homebrew
```

Su Debian/Ubuntu `idevicerestore` spesso non è pacchettizzato: va compilato da
<https://github.com/libimobiledevice/idevicerestore> (dipendenze: `libimobiledevice-dev`,
`libusbmuxd-dev`, `libplist-dev`, `libirecovery-dev`, `libssl-dev`, `libzip-dev`,
`libcurl4-openssl-dev`).

Su Windows servono una build Windows di libimobiledevice (cartella aggiunta al `PATH`) e
iTunes o Apple Devices installati, che forniscono il servizio usbmuxd.

---

## Comandi eseguiti

| Azione | Comando |
| --- | --- |
| Info dispositivo | `ideviceinfo` (fallback `irecovery -q` in Recovery/DFU) |
| Upgrade (salva dati) | `idevicerestore --latest -y [-P]` |
| Flash pulito | `idevicerestore --latest --erase -y [-P]` |
| Flash da IPSW | `idevicerestore <file.ipsw> -y [--erase] [-P]` |
| Esci da Recovery | `irecovery -n` |

`-P` (`--plain-progress`) viene aggiunto solo se la versione installata di
`idevicerestore` lo supporta; `-y` evita le domande interattive, che bloccherebbero la GUI
(le conferme distruttive sono gestite da finestre di dialogo dell'applicazione).

---

## Installazione e avvio

Dalla pagina **Releases**:

* Linux — `sudo dpkg -i open3u_1.0.0_amd64.deb` oppure archivio portabile (`./Open3u`).
* macOS — scompattare `Open3u-1.0.0-macos-*.zip` e spostare `Open3u.app` in Applicazioni
  (build non firmata: al primo avvio *tasto destro → Apri*).
* Windows — scompattare lo zip ed eseguire `Open3u.exe`.

Da sorgente:

```bash
git clone https://github.com/gsepp86/Open3u-Gui
cd Open3u-Gui
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python main.py
```

---

## Architettura del progetto

* **Linguaggio:** Python 3.10+
* **Framework GUI:** `customtkinter` (tema chiaro stile iOS, schede e pulsanti arrotondati).
* **Gestione processi:** `subprocess` con pseudo terminale + `threading` per eseguire i
  comandi CLI senza bloccare l'interfaccia, con streaming riga per riga e parsing delle
  percentuali.

```text
Open3u-Gui/
├── main.py                  # Punto di ingresso dell'applicazione
├── open3u/
│   ├── app.py               # Finestra: verifica ambiente, dashboard, azioni, console
│   ├── operations.py        # Costruzione delle righe di comando
│   ├── runner.py            # Esecuzione streaming + parsing del progresso
│   ├── tools.py             # Ricerca dei binari nel PATH e stato di usbmuxd
│   ├── device.py            # Parsing di ideviceinfo / irecovery, nomi commerciali
│   ├── ipsw.py              # Validazione dei firmware .ipsw locali
│   └── theme.py             # Palette, font, icona
├── assets/                  # Icona (png / ico / icns) e artwork sorgente
├── packaging/               # Desktop entry e build Linux (.tar.gz + .deb)
├── scripts/make_icons.py    # Genera il set di icone dall'artwork
├── open3u.spec              # Definizione di build PyInstaller
├── requirements.txt
└── .github/workflows/release.yml
```

---

## Build e release

```bash
pip install -r requirements.txt pyinstaller

packaging/build_linux.sh                      # Linux: dist/Open3u, tar.gz, .deb
pyinstaller --noconfirm --clean open3u.spec   # macOS: dist/Open3u.app · Windows: dist/Open3u.exe
```

PyInstaller non fa cross-compilazione: ogni pacchetto va costruito sul proprio sistema. Il
workflow `release` esegue la build su Ubuntu, macOS (arm64 e Intel) e Windows a ogni tag
`v*` e allega gli artefatti alla Release:

```bash
git tag v1.0.0 && git push origin v1.0.0
```

---

## Disclaimer

Questo progetto è un'interfaccia grafica open-source indipendente e non è affiliato con
Apple Inc. o 3uTools. L'utente è responsabile dei propri dati: si consiglia sempre di
effettuare un backup prima di eseguire operazioni di flashing.

> **Attenzione:** il flash cancella i dati e, se interrotto, può rendere il dispositivo
> inutilizzabile. `--latest` scarica l'ultimo firmware firmato e non conserva il baseband
> dei dispositivi con unlock. Usare a proprio rischio.
