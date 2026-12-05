# LibreFlash-iOS

Un'interfaccia grafica (GUI) leggera, moderna e open-source per Linux (testata su Linux Mint e MX Linux), ispirata alla semplicità di 3uTools.

**LibreFlash-iOS** agisce esclusivamente come *wrapper grafico* attorno agli strumenti ufficiali da riga di comando della suite `libimobiledevice` (`idevicerestore`, `ideviceinfo`, `irecovery`). Non include binari proprietari o precompilati: il motore sottostante si aggiorna in modo indipendente tramite il gestore pacchetti del sistema (es. Homebrew / `apt`).

---

## Funzionalità principali

* **Controllo automatico dell'ambiente:** Verifica all'avvio che `idevicerestore`, `ideviceinfo`, `irecovery` e il demone `usbmuxd` siano presenti e attivi (con avvio assistito via `pkexec` su sistemi senza `systemd` come MX Linux).
* **Dashboard Dispositivo:** Lettura rapida di modello, versione iOS, numero di serie, stato batteria e modalità attuale (Normale, Recovery, DFU) tramite `ideviceinfo`.
* **Upgrade / Sblocco memoria piena (Salva Dati):** Esegue `idevicerestore --latest` per aggiornare iOS o risolvere bootloop da spazio esaurito mantenendo intatti i dati utente.
* **Flash Pulito (Cancella Tutto):** Esegue `idevicerestore --erase --latest` per una reinstallazione completa da zero.
* **Flash da Firmware Locale:** Selezione manuale di un file `.ipsw` dal computer (`idevicerestore /percorso/file.ipsw`).
* **Utility Recovery & Diagnostica:**
  * Uscita rapida dalla Recovery Mode (`irecovery -n`).
  * Riavvio e spegnimento forzato (`idevicediagnostics`).
* **Log e Barra di Avanzamento:** Parsing in tempo reale dell'output del terminale per mostrare una barra di progresso chiara e una console espandibile per il debug.

---

## Requisiti di sistema (Dipendenze esterne)

L'applicazione richiede che gli strumenti di base siano già installati nel `PATH` di sistema.

### 1. Base USB (Linux Mint / MX Linux / Debian / Ubuntu)
```bash
sudo apt update && sudo apt install -y usbmuxd libimobiledevice-utils python3-tk
```

### 2. Motore di flashing aggiornato (Consigliato via Homebrew)
```bash
brew install idevicerestore libirecovery
```

---

## Architettura del progetto (Specifiche per lo sviluppo)

* **Linguaggio:** Python 3.10+
* **Framework GUI:** `customtkinter` (tema scuro/chiaro moderno, layout a schede o sidebar laterale stile 3uTools).
* **Gestione processi:** Modulo `subprocess` + `threading` per eseguire i comandi CLI senza bloccare l'interfaccia grafica, gestendo automaticamente i prompt interattivi (es. invio automatico di `YES\n` su `stdin` previa conferma tramite finestra di dialogo grafica).
* **Struttura cartelle consigliata:**
  ```text
  LibreFlash-iOS/
  ├── main.py              # Punto di ingresso dell'applicazione GUI
  ├── core/
  │   ├── checker.py       # Verifica dipendenze nel PATH e stato di usbmuxd
  │   ├── device.py        # Wrapper per ideviceinfo, irecovery e diagnostica
  │   └── flasher.py       # Gestione thread idevicerestore e parsing percentuali
  ├── ui/
  │   └── app_window.py    # Componenti grafici, pulsanti e barra di progresso
  ├── requirements.txt     # customtkinter
  └── README.md
  ```

---

## Installazione e Avvio

```bash
git clone https://github.com
cd LibreFlash-iOS
pip install -r requirements.txt
python3 main.py
```

---

## Disclaimer
Questo progetto è un'interfaccia grafica open-source indipendente e non è affiliato con Apple Inc. o 3uTools. L'utente è responsabile dei propri dati: si consiglia sempre di effettuare un backup prima di eseguire operazioni di flashing.
