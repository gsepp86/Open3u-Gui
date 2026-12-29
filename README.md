# Open3u-Gui

🇬🇧 [English version](README.en.md)

## Anteprima


#### Se vuoi sostenere il mio lavoro, premi il pulsante qui sotto per donare una somma a tua scelta. 
#### Ti ringrazio se lo farai! 😉

<a href="https://paypal.me/PeppeCP"><img src="https://img.shields.io/badge/Donate-PayPal-blue.svg?logo=paypal&style=for-the-badge" alt="Donate via PayPal" width="220"></a>


![Interfaccia di Open3u](docs/screenshots/interfaccia.png)

Un'interfaccia grafica (GUI) leggera, moderna e open-source ispirata alla semplicità di
3uTools, testata su Linux Mint e MX Linux e disponibile anche per macOS e Windows.

**Open3u-Gui** agisce esclusivamente come *wrapper grafico* attorno agli strumenti ufficiali
da riga di comando della suite `libimobiledevice` (`idevicerestore`, `ideviceinfo`,
`irecovery`). Non include binari proprietari o precompilati: il motore sottostante si
aggiorna in modo indipendente tramite il gestore pacchetti del sistema (es. Homebrew / `apt`).

![icona](assets/icon-256.png)

---

## Funzionalità principali

* **Schermata di verifica iniziale:** all'avvio vengono controllati `idevicerestore`,
  `ideviceinfo`, `irecovery` e il demone `usbmuxd` (`systemctl is-active usbmuxd`, processo
  `usbmuxd`, oppure servizio *Apple Mobile Device* su Windows), mostrando per ognuno
  percorso, versione e, se manca, il comando di installazione per il sistema in uso.
  `idevicerestore` e `usbmuxd` sono obbligatori, `ideviceinfo` e `irecovery` sono
  facoltativi (senza di loro si perde solo la lettura info / l'uscita da Recovery).
  Il pulsante **Apri Open3u** si abilita solo con i requisiti obbligatori soddisfatti,
  **Ripeti la verifica** forza un nuovo controllo senza riavviare l'app.
* **Download dei pacchetti mancanti:** accanto a ogni voce non trovata compare un link
  cliccabile che apre nel browser la pagina ufficiale del pacchetto — GitHub del progetto
  su Linux/macOS, build precompilate `libimobiledevice-windows` su Windows, pagina download
  Apple per il servizio USB di Windows — e il link **Guida all'installazione** apre le
  istruzioni di questo README, così il primo avvio non richiede di cercare i comandi.
* **Dashboard dispositivo:** lettura rapida di nome, modello commerciale (mappa
  `ProductType` → nome, es. `iPhone14,5` → iPhone 13), versione iOS con build, numero di
  serie, codice modello, UDID, IMEI, numero di telefono e MAC Wi-Fi. In Recovery/DFU i dati
  arrivano da `irecovery -q` (modello, ECID, iBoot, CPID) e la modalità (Normale, Recovery,
  DFU) è indicata da un badge colorato.
* **Upgrade (Salva Dati):** `idevicerestore --latest` — aggiorna iOS mantenendo i dati
  utente (ripristino di tipo *update*), utile anche per uscire da bootloop da memoria piena.
* **Flash Pulito (Cancella Tutto):** `idevicerestore --latest --erase` con finestra di
  conferma obbligatoria prima dell'avvio.
* **Flash da Firmware Locale:** selezione di un file `.ipsw` dal computer, validazione
  (estensione `.ipsw`, dimensione minima 64 KB, header PKZIP) e ripristino con
  `idevicerestore /percorso/file.ipsw`; la casella **Cancella i dati** aggiunge `--erase`.
  Anche il ripristino da IPSW chiede conferma prima di partire.
* **Utility Recovery:** uscita rapida dalla Recovery/DFU (`irecovery -n`).
* **Log e barra di avanzamento:** l'output del comando arriva in tempo reale nella console
  (pseudo terminale, così i tool non bufferizzano) e la barra di progresso diventa
  determinata quando compare una percentuale (`[ 42% ]`, `42%`, `progress 42`, `[3/40]`,
  `step 3/40`), restando animata a impulsi negli altri casi. Alla fine viene mostrato il
  codice di uscita (`completato` oppure `errore (N)`); la console conserva le ultime ~4000
  righe e il pulsante **Interrompi** termina il gruppo di processi del comando.
* **Interfaccia in italiano:** tema chiaro in stile iOS (palette blu, schede e pulsanti
  arrotondati), due schermate (verifica ambiente → area di lavoro) e icona dedicata
  (squircle blu con iPhone e freccia di download) per finestra, pacchetto `.deb` e `.app`.

---

## Requisiti di sistema (dipendenze esterne)

L'applicazione richiede che gli strumenti di base siano già installati nel `PATH` di sistema.

### 1. Base USB (Linux Mint / MX Linux / Debian / Ubuntu)

```bash
sudo apt update && sudo apt install -y usbmuxd libimobiledevice-utils python3-tk
```

### 2. Motore di flashing aggiornato

```bash
brew install libimobiledevice libirecovery        # macOS / Linux con Homebrew
```

Su macOS l'aggiornamento delle librerie avviene con Homebrew:

```bash
brew install libimobiledevice libirecovery usbmuxd
```

`idevicerestore` non è distribuito da Homebrew: va compilato da
<https://github.com/libimobiledevice/idevicerestore> (dipendenze: `libtool autoconf automake`
più le librerie installate con il comando sopra).

Su Debian/Ubuntu `idevicerestore` spesso non è pacchettizzato: va compilato da
<https://github.com/libimobiledevice/idevicerestore> (dipendenze: `libimobiledevice-dev`,
`libusbmuxd-dev`, `libplist-dev`, `libirecovery-dev`, `libssl-dev`, `libzip-dev`,
`libcurl4-openssl-dev`).

Su Windows servono una build Windows di libimobiledevice
(<https://github.com/jrjr/libimobiledevice-windows/releases>), la cartella aggiunta al
`PATH`, e iTunes o Apple Devices installati, che forniscono il servizio usbmuxd. Oltre al
`PATH`, l'app cerca i tool anche in `C:\Program Files\libimobiledevice` e nella cartella
indicata dalla variabile `LIBIMOBILEDEVICE_PATH`.

Le stesse pagine sono raggiungibili dall'app: ogni voce mancante nella schermata di
verifica mostra il pulsante-link **Scarica e installa** (su Windows, per `usbmuxd`,
**Scarica iTunes o Apple Devices**).

### Link di download

| Pacchetto | Linux / macOS | Windows |
| --- | --- | --- |
| `idevicerestore` | <https://github.com/libimobiledevice/idevicerestore> | <https://github.com/jrjr/libimobiledevice-windows/releases> |
| `ideviceinfo` (`libimobiledevice`) | <https://github.com/libimobiledevice/libimobiledevice> | <https://github.com/jrjr/libimobiledevice-windows/releases> |
| `irecovery` (`libirecovery`) | <https://github.com/libimobiledevice/libirecovery> | <https://github.com/jrjr/libimobiledevice-windows/releases> |
| `usbmuxd` | <https://github.com/libimobiledevice/usbmuxd> | <https://support.apple.com/it-it/downloads> |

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
`idevicerestore` lo dichiara nel proprio `--help` (viene letto una volta e messo in cache).
`-y` evita le domande interattive, che bloccherebbero la GUI: nessun input viene inviato su
`stdin` (aperto su `/dev/null`), tutte le conferme distruttive sono finestre di dialogo
dell'applicazione. L'output viene letto da uno pseudo terminale su Linux/macOS e da una
pipe non bufferizzata su Windows, con rimozione dei codici ANSI.

---

## Installazione e avvio

Dalla pagina **Releases** (v1.1.0):

* **Linux** — `sudo dpkg -i open3u_1.1.0_amd64.deb`, oppure archivio portabile
  `Open3u-1.1.0-linux-amd64.tar.gz` (`./Open3u`).
* **macOS** — `Open3u-1.1.0-macos-arm64.zip` (Apple Silicon) o
  `Open3u-1.1.0-macos-x86_64.zip` (Intel): scompattare e spostare `Open3u.app` in
  Applicazioni. La build non è firmata né notarizzata: al primo avvio usare
  *tasto destro → Apri*.
* **Windows** — `Open3u-1.1.0-windows-x86_64.zip`: scompattare ed eseguire `Open3u.exe`
  (nella release è allegato anche il solo eseguibile).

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
* **Framework GUI:** `customtkinter` 5.2.2 + Pillow (tema chiaro stile iOS, schede e
  pulsanti arrotondati).
* **Gestione processi:** `subprocess` con pseudo terminale + `threading` per eseguire i
  comandi CLI senza bloccare l'interfaccia, con streaming riga per riga e parsing delle
  percentuali; una coda di eventi (`queue`) porta i risultati al thread Tk.

```text
Open3u-Gui/
├── main.py                  # Punto di ingresso (controllo dipendenze, avvio GUI)
├── open3u/
│   ├── app.py               # Schermata di verifica, dashboard, azioni, console
│   ├── operations.py        # Costruzione delle righe di comando e conferme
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
workflow `release` esegue la build su Ubuntu 22.04, macOS 15 (arm64), macOS 15 Intel e
Windows 2022 a ogni tag `v*` e allega gli artefatti alla Release:

```bash
git tag v1.1.0 && git push origin v1.1.0
```

Il pacchetto `.deb` dichiara le dipendenze delle librerie X usate da Tk
(`libc6, libxcb1, libx11-6, libxext6, libxrender1, libxft2, libfontconfig1`) e consiglia
`usbmuxd, libimobiledevice-utils, idevicerestore`.

---

## Differenze rispetto alla specifica iniziale

Il README originale elencava alcune funzioni che la 1.1.0 **non** include ancora, e che
sono state rimosse dalla documentazione per non promettere ciò che l'app non fa:

* avvio assistito di `usbmuxd` via `pkexec` sui sistemi senza systemd (l'app si limita a
  verificare lo stato e a mostrare il comando di installazione);
* stato della batteria nella dashboard;
* riavvio e spegnimento forzato tramite `idevicediagnostics`;
* console espandibile a schermo intero e selettore tema chiaro/scuro (il tema è chiaro,
  in stile iOS);
* invio automatico di `YES\n` su `stdin`: sostituito da `-y` più conferme grafiche.

---

## Disclaimer

Questo progetto è un'interfaccia grafica open-source indipendente e non è affiliato con
Apple Inc. o 3uTools. L'utente è responsabile dei propri dati: si consiglia sempre di
effettuare un backup prima di eseguire operazioni di flashing.

> **Attenzione:** il flash cancella i dati e, se interrotto, può rendere il dispositivo
> inutilizzabile. `--latest` scarica l'ultimo firmware firmato e non conserva il baseband
> dei dispositivi con unlock. Usare a proprio rischio.

