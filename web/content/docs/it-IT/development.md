---
title: "Compilazione dai sorgenti"
---

# Compilazione dai sorgenti {#building-from-source}

## Comprendere gli overlay {#understanding-overlays}

ForgeU1 modifica il firmware originale Snapmaker tramite overlay. Ogni overlay può eseguire una o più di queste operazioni.

- Aggiungere patch per modificare i file del firmware esistenti
- Copiare file aggiuntivi nel filesystem radice del firmware
- Eseguire script durante la compilazione per installare componenti
- Abilitare funzioni senza modificare i sorgenti del firmware di base

Ogni overlay è autonomo e numerato per controllarne l'ordine di applicazione. Questo approccio modulare consente di:
- Abilitare o disabilitare funzioni includendo o escludendo overlay
- Aggiungere modifiche personalizzate senza conflitti

Per i componenti esterni di terze parti, vedi [Integrazioni di terze parti](design/third_party.md).

Per i dettagli dell'API RFID esterna e delle associazioni, vedi [Supporto RFID esterno](design/filament_detect.md).

Per le funzioni che dipendono dalla scheda principale, vedi [Versioni della stampante](design/printer_versions.md).

## Prerequisiti {#prerequisites}

- Git con supporto ai sottomoduli
- Docker con il demone in esecuzione

Lo script `./dev.sh` compila ed esegue un container Debian Trixie con gli strumenti di compilazione nativi e i cross-compilatori ARM64 usati per il firmware. Non esegue un sistema Debian ARM64.

Su Windows, usa WSL2 con l'integrazione Docker Desktop e mantieni il repository nel filesystem Linux di WSL, ad esempio `~/src`. Il launcher `./dev.sh` controlla il tipo di filesystem del repository e si arresta prima di avviare Docker se WSL usa un filesystem montato da Windows (`drvfs` o `9p`). Sposta il repository nel filesystem Linux di WSL ed esegui nuovamente il comando. Git estrae i file di testo con terminazioni LF, inclusi gli script senza estensione. Prima di creare l'immagine squashfs, il compilatore si arresta se uno script preparato ha uno shebang CRLF o se non riesce a completare la scansione del filesystem.

## Repository dei sorgenti {#source-repository}

Compila dal [repository ForgeU1](https://github.com/bloodf/ForgeU1). Il sito Next.js per Vercel usa `web/` ed è pubblicato su [forgeu1.vercel.app](https://forgeu1.vercel.app). I pacchetti offline **Help & Docs** della stampante provengono da `docs/` tramite `scripts/build_docs_bundle.py`.

### Uso del mirror Codeberg {#using-codeberg-mirror}

Per scaricare le dipendenze di terze parti `paxx12` per fotocamera e schermo da [Codeberg](https://codeberg.org/paxx12-snapmaker-u1), configura Git affinché riscriva il prefisso URL `paxx12`.

```bash
git config --global url."https://codeberg.org/paxx12-snapmaker-u1/".insteadOf "https://github.com/paxx12/"
```

Questa impostazione globale influisce su tutti i repository che usano il prefisso specificato.

## Avvio rapido {#quick-start}

Compila gli strumenti e scarica il firmware:

```bash
./dev.sh make tools
./dev.sh make firmware
```

La compilazione verifica i download rispetto ai valori SHA256 fissati. Sostituisce un download nella cache solo dopo che il sostituto ha superato la verifica.

Compila il profilo ForgeU1 `extended`.

```bash
./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin
```

I workflow di rilascio impostano `FIRMWARE_SOURCE_URL` sull'URL del repository in cui vengono eseguiti e l'immagine lo salva in `/etc/FIRMWARE_SOURCE_URL`. Le altre compilazioni non hanno questo file.

Apri una shell nell'ambiente di sviluppo:

```bash
./dev.sh bash
```

## Test {#tests}

Esegui i test di download e cache senza scaricare il firmware originale:

```bash
./dev.sh make test-downloads
```

Esegui l'intera suite di test:

```bash
./dev.sh make test
```

Il target completo esegue i test di regressione per download, cache e controlli della compilazione, compila gli strumenti firmware e verifica che l'immagine originale fissata rimanga identica byte per byte dopo estrazione e ricompressione. Scarica l'immagine originale se non è già nella cache. I test dei controlli coprono il rifiuto dei filesystem WSL e il rilevamento degli shebang CRLF negli script preparati.

La CI delle pull request esegue questa suite prima di compilare i profili rolling correnti. Una nuova esecuzione per la stessa pull request annulla quella precedente; pull request diverse vengono eseguite indipendentemente.

## Mod {#mods}

L'argomento `PROFILE` viene interpretato come `<firmware>[-<mod>]*`: un nome firmware obbligatorio seguito da zero o più nomi di mod facoltativi, ciascuno collegato con `-`. Il nome firmware seleziona gli overlay da `overlays/firmware-<firmware>/` e ogni nome mod aggiunge overlay da `overlays/mods/<mod>/`. Le mod si possono combinare liberamente, per esempio `extended-devel`, `extended-qemu` o `extended-devel-qemu`.

Esegui `make mods` per elencare i firmware e le mod attualmente disponibili.

Vedi [Mod](mods.md) per le convenzioni sui nomi e le regole per contribuire con una mod personale.

## Overlay {#overlays}

Gli overlay sono organizzati in categorie in base al loro ambito e alle mod di compilazione. Ogni overlay è numerato per indicare l'ordine di applicazione nella propria categoria.

### Categorie di overlay {#overlay-categories}

- **common/** - modifiche fondamentali applicate a tutte le compilazioni firmware
- **firmware-\<name\>/** - modifiche specifiche di un firmware, per esempio `firmware-extended/`
- **mods/\<name\>/** - overlay facoltativi combinabili abilitati aggiungendo `-<name>` a `PROFILE`, per esempio `mods/devel/`

## Opzioni di compilazione {#build-options}

- `extended-devel` - aggiunge gli overlay della mod `devel` da `overlays/mods/devel/`
  - per esempio `./dev.sh make build PROFILE=extended-devel`
- `extended-qemu` - aggiunge gli overlay della mod `qemu` da `overlays/mods/qemu/` (hotplug eth0 e associazione hwdb virtio-touch per l'ambiente di sviluppo QEMU)
  - per esempio `./dev.sh make build PROFILE=extended-qemu`
  - I profili QEMU usano gzip per SquashFS perché il kernel dell'emulatore fissato non può montare immagini Zstandard. I profili della stampante continuano a usare Zstandard.
  - QEMU mantiene l’ora del computer host tramite l’orologio virtuale affinché il browser accetti le nuove sessioni di accesso.
- `extended-afc` - **Sperimentale; incluso nei rilasci ForgeU1.** Aggiunge gli overlay della mod `afc` da `overlays/mods/afc/`, integrando l'intero [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On) per hardware AFC fisico (hub, buffer, controllo delle corsie) su bus CAN. Vedi [Mod AFC sperimentale](#experimental-afc-mod) sotto.
  - per esempio `./dev.sh make build PROFILE=extended-afc`
- `extended-multiace` - **Sperimentale; incluso nei rilasci ForgeU1.** Aggiunge la mod mantenuta `multiace` da `overlays/mods/multiace/` per il supporto Anycubic ACE. È un profilo separato da `extended-afc`.
  - per esempio `./dev.sh make build PROFILE=extended-multiace`

### Funzioni della mod devel {#devel-mod-features}

Quando si esegue un firmware compilato con la mod `devel`, sono disponibili strumenti di sviluppo aggiuntivi:

**Gestore pacchetti Entware**

> Entware è considerato un componente altamente inaffidabile
> e potrebbe essere rimosso in qualsiasi momento senza preavviso.

La mod devel include il supporto Entware per installare pacchetti aggiuntivi. Dopo aver avviato il firmware devel, inizializza Entware:

```bash
entware-ctrl init
```

Questo configura l'ambiente Entware in `/userdata/extended/entware` e installa i pacchetti bootstrap.

Altri comandi entware-ctrl:

- `entware-ctrl start` - attiva Entware (monta /opt)
- `entware-ctrl stop` - disattiva Entware (smonta /opt)
- `entware-ctrl nuke` - rimuove completamente l'installazione Entware

Dopo l'inizializzazione, usa `opkg` per installare pacchetti dal repository Entware.

### Mod AFC sperimentale {#experimental-afc-mod}

> **Sperimentale**: la mod `afc` non è mantenuta da ForgeU1 (vedi
> [Mod](mods.md#rules)) e può smettere di funzionare o essere rimossa in qualsiasi momento senza
> preavviso. È distribuita nei rilasci ForgeU1 come profilo facoltativo e rimane
> disabilitata in Firmware Config fino all'abilitazione esplicita.

A differenza dello [stub AFC-Lite](afc-lite.md), un adattatore di compatibilità che segnala solo lo stato incluso nella compilazione normale `extended`, la mod `afc` aggiunge il vero [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On) per chi possiede hardware AFC fisico (hub, buffer, controllo delle corsie) collegato tramite bus CAN. La mod:

- Clona `AFC-Klipper-Add-On` da upstream durante la compilazione in
  `/home/lava/AFC-Klipper-Add-On`.
- Aggiunge regole udev che attivano il chip CAN integrato a 1 Mbps affinché le
  MCU AFC siano raggiungibili: vedi [`overlays/mods/afc/docs/canbus.md`](https://github.com/bloodf/ForgeU1/blob/develop/overlays/mods/afc/docs/canbus.md) per le istruzioni di cablaggio e flash delle MCU.
- Applica patch al parser dei metadati G-code di Moonraker e alla gestione degli estrusori di Klipper
  per la compatibilità con gli estrusori virtuali delle corsie AFC.
- Espone un interruttore **Enable AFC-Klipper-Add-On Plugin** sotto
  **Integrations** nella configurazione firmware Fluidd/Mainsail, che esegue l'installatore di AFC-Klipper-Add-On per collegarlo a Klipper. È disabilitato per impostazione predefinita anche nelle compilazioni `extended-afc`. AFC Lite e il componente completo si escludono a vicenda: abilitare il componente completo rimuove la configurazione di AFC Lite, mentre abilitare AFC Lite con il componente completo attivo viene rifiutato; disabilita prima il componente completo.

### Struttura delle directory {#directory-structure}

```text
├── common/                          Core overlays applied to all builds
├── firmware-${firmware}/            Firmware-specific overlays
└── mods/${mod}/                     Optional overlays enabled by `-${mod}` in PROFILE
```

### Struttura degli overlay {#overlay-structure}

Ogni directory di overlay può contenere:

- `patches/` - file patch applicati al firmware estratto
- `root/` - file copiati nel filesystem radice del firmware
- `scripts/` - script eseguiti durante la compilazione del firmware
- `pre-scripts/` - script eseguiti prima del processo principale di compilazione

### Ordine di applicazione {#application-order}

Gli overlay vengono applicati nel seguente ordine:

1. Tutti gli overlay da `common/` (in ordine numerico)
1. Overlay specifici del firmware da `firmware-${firmware}/` (in ordine numerico)
1. Overlay specifici delle mod da `mods/${mod}/` (in ordine numerico), per ogni `-${mod}` in `PROFILE`, nell'ordine indicato

### Funzioni di Firmware Config {#firmware-config-functions}

Gli overlay aggiungono voci alla pagina di Firmware Config con file YAML in `/usr/local/share/firmware-config/functions/`. A ogni caricamento della pagina vengono valutati `get_cmd` e `if` di ogni voce, e Firmware Config viene eseguito entro un limite di memoria di 96 MB, quindi preferisci le forme che non avviano un processo:

- Un `get_cmd` esattamente uguale a `[/usr/local/bin/extended-config.py, get, <file>, <section>, <key>, <default>]` viene letto all'interno del processo (stesso parser e stessi valori predefiniti dello script).
- Un `if` che usa `config` confronta un valore di `extended2.cfg` senza eseguire un comando.

Sezioni di stato, impostazioni, azioni, azioni rapide e collegamenti vengono mostrati solo quando il loro `if` facoltativo è soddisfatto. Una condizione è una delle seguenti:

```yaml
# Un comando shell, vero quando termina con 0
if: test -e /var/run/printer-v1

# Un valore di configurazione. `default` si applica quando la chiave non è impostata (vuoto se omesso),
# `file` legge un file di configurazione diverso da extended2.cfg e deve essere un percorso assoluto
if: {config: [components, upgrade], default: none, is: stable}

# `is` corrisponde a uno qualsiasi dei valori di un elenco, `not` a nessuno di essi
if: {config: [components, upgrade], default: none, not: [none, beta]}

# AND: tutte le condizioni di un elenco sono soddisfatte. `all:` equivale a un elenco semplice
if:
  - test -e /etc/FIRMWARE_UPGRADE_URL
  - {config: [components, upgrade], default: none, is: [stable, beta]}

# OR: almeno una è soddisfatta. `any` e `all` si possono annidare
if:
  any:
    - all:
        - test -e /var/run/printer-v1
        - {config: [camera, usb], default: none, is: paxx12}
    - {config: [camera, internal], default: paxx12, is: paxx12}
```

`any` e `all` si fermano alla prima condizione che decide il risultato, quindi metti i controlli sulla configurazione prima dei comandi. Un elenco semplice è consentito solo al livello principale; all'interno di `any` o `all`, usa `all:`.

I valori vengono confrontati come testo. I booleani YAML diventano `true` e `false`, quindi metti `yes`, `no`, `on` e `off` tra virgolette quando il file di configurazione contiene quelle parole.

Una voce viene nascosta, e il motivo registrato nel log, quando la sua condizione non è valida o non può essere valutata, per esempio con una chiave sconosciuta, un elenco vuoto, un comando che impiega più di 5 secondi o un file di configurazione che non si riesce ad analizzare. Una sezione di stato con un `if` viene nascosta anche finché nessuno dei suoi elementi ha un valore.

La condizione viene controllata di nuovo prima di eseguire un'impostazione o un'azione, quindi una pagina rimasta aperta non può eseguire una voce non più disponibile. `if` sostituisce `if_cmd`, `if_config` e il `condition` dei collegamenti. Una voce che ha ancora una di queste chiavi viene nascosta e registrata nel log.

### Integrazione delle patch Klipper upstream {#integrating-upstream-klipper-patches}

L'overlay `11-patch-klipper` in `firmware-extended/` applica commit Klipper upstream a una versione precedente. Per aggiungere nuove patch:

1. **Scarica il commit come patch da GitHub:**
   ```bash
   wget https://github.com/Klipper3d/klipper/commit/16fc46fe5.patch -O 01_16fc46fe5.patch
   ```
   GitHub fornisce qualsiasi commit come patch aggiungendo `.patch` all'URL del commit.

2. **Assegna un nome con prefisso d'ordine e hash del commit:**
   ```text
   01_16fc46fe5.patch
   02_6d1256ddc.patch
   03_16b4b6b30.patch
   ```

3. **Inserisci nel percorso di destinazione nell'overlay:**
   ```text
   overlays/firmware-extended/11-patch-klipper/patches/home/lava/klipper/
   ```
   La directory `patches/` corrisponde alla radice del firmware, quindi `patches/home/lava/klipper/` applica le patch a `/home/lava/klipper/` dove è installato Klipper.

4. **Modifica la patch per rimuovere le sezioni non pertinenti:**
   I commit upstream includono spesso modifiche a `docs/` e alla configurazione che non si applicano. Rimuovi tali sezioni, mantenendo solo le modifiche al codice Python in `klippy/`.

5. **Documenta nel README dell'overlay:**
   Aggiorna `11-patch-klipper/README.md` con i collegamenti ai commit upstream.

## Struttura del progetto {#project-structure}

```text
.
├── .github/                     Automated release builds
├── overlays/                    Overlay directories
│   ├── common/                  Core overlays for all builds
│   ├── firmware-${firmware}/    Firmware-specific overlays
│   └── mods/${mod}/             Optional overlays enabled by `-${mod}` in PROFILE
├── firmware/                    Downloaded and generated firmware files
├── scripts/                     Build and modification scripts
├── tmp/                         Temporary build artifacts
├── tools/                       Firmware manipulation tools
│   ├── rk2918_tools/            Rockchip image tools
│   └── upfile/                  Firmware unpacking tool
├── Makefile                     Build configuration
└── vars.mk                      Firmware version and kernel configuration
```

## Configurazione {#configuration}

Modifica `vars.mk` per configurare firmware di base e kernel.

## Estrarre il firmware {#extract-firmware}

Per estrarre ed esaminare il firmware di base:

```bash
./dev.sh make extract
```

Output: `tmp/extracted-<version>/` (il `FIRMWARE_VERSION` da `vars.mk`)

## Aggiornare il firmware {#upgrade-firmware}

Per compilare e distribuire il firmware direttamente a una stampante collegata:

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@<printer-ip> <profile>
```

Esempio:

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

Per impostazione predefinita, lo script usa `snapmaker` come password SSH. Per usare un'altra password:

```bash
PASSWORD=mypassword ./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

## Processo di rilascio {#release-process}

Il progetto usa GitHub Actions e Semantic Versioning (`vMAJOR.MINOR.PATCH`) per i rilasci:

1. Aggiungi una sezione per il rilascio in [CHANGELOG.md](../CHANGELOG.md) (oppure lascia che `scripts/generate_changelog.py` classifichi i commit dall'ultimo tag SemVer)
2. Invia un tag di versione come `v1.0.0` su `main` (oppure avvia manualmente `.github/workflows/release.yaml`)
3. Vengono compilati i profili ForgeU1 (`extended`, `extended-afc`, `extended-multiace`), i livelli modulari e il manifest delle app
4. Le note di rilascio categorizzate e i checksum vengono generati e pubblicati su GitHub Releases

## Strumenti {#tools}

### rk2918_tools {#rk2918_tools}

- `afptool` - strumento per pacchetti firmware Android
- `img_maker` - crea immagini Rockchip
- `img_unpack` - estrae immagini Rockchip
- `mkkrnlimg` - crea immagini kernel

### upfile {#upfile}

Utilità per estrarre i file di aggiornamento firmware Snapmaker.
