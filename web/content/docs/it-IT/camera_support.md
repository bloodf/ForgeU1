---
title: "Supporto telecamere"
---

# Supporto telecamere {#camera-support}


ForgeU1 include il supporto per telecamere con accelerazione hardware e streaming WebRTC.

## Funzionalità {#features}

- Stack telecamera con accelerazione hardware (Rockchip MPP/VPU) e streaming WebRTC
- Supporto per telecamera interna MIPI CSI e telecamere USB
- Streaming WebRTC a bassa latenza (migliori qualità e prestazioni)
- Rilevamento delle telecamere USB collegate a caldo
- Preimpostazioni configurabili di risoluzione e frequenza dei fotogrammi (solo servizio `v4l2-mpp`)
- Controlli telecamera via web con persistenza delle impostazioni
- Supporto facoltativo per streaming RTSP
- Compatibile con il rilevamento AI e le funzioni Snapmaker Cloud

## Accesso alle telecamere {#accessing-cameras}

### Telecamera interna {#internal-camera}

Accedi a: `http://<printer-ip>/webcam/`

La telecamera interna viene configurata e abilitata automaticamente.

### Telecamera USB {#usb-camera}

Accedi a: `http://<printer-ip>/webcam2/`

Le telecamere USB devono prima essere abilitate. Vedi [Configurazione telecamera USB](#usb-camera-configuration) sotto per le istruzioni.

## Controlli telecamera {#camera-controls}

**Nota: i controlli telecamera e lo streaming RTSP sono disponibili solo con il servizio telecamera Hardware Accelerated (`v4l2-mpp`).**

Il servizio telecamera `v4l2-mpp` include un'interfaccia web per regolare le impostazioni in tempo reale. I controlli disponibili dipendono dalle capacità hardware della telecamera.

### Accesso ai controlli telecamera {#accessing-camera-controls}

I controlli telecamera sono accessibili su:
- Fotocamera interna: `http://<printer-ip>/webcam/control`
- Fotocamera USB: `http://<printer-ip>/webcam2/control`

Quando la fotocamera corrispondente è impostata su **Hardware Accelerated (`v4l2-mpp`)** (`paxx12` in `extended2.cfg`), Firmware Config mostra anche i collegamenti rapidi **Internal Camera Controls** e **USB Camera Controls** accanto ai collegamenti ai flussi video.

Per riavviare i servizi di streaming `v4l2-mpp` attivi (`S99v4l2-mpp-mipi` e `S99v4l2-mpp-usb`) senza riavviare la stampante, esegui **Restart Camera Streams** in **Actions → Services** in Firmware Config.

### Persistenza delle impostazioni {#settings-persistence}

Le impostazioni delle fotocamere vengono salvate automaticamente tra un riavvio e l'altro:
- Fotocamera interna: `/oem/printer_data/config/extended/camera/case.json`
- Fotocamera USB: `/oem/printer_data/config/extended/camera/usb.json`

Per ripristinare le impostazioni predefinite, elimina il file JSON corrispondente e riavvia la stampante.

## Configurazione {#configuration}

### Selezione della fotocamera interna {#internal-camera-selection}

Per impostazione predefinita, ForgeU1 usa un servizio personalizzato con accelerazione hardware (`paxx12` / `v4l2-mpp`).

#### Uso dell'interfaccia web firmware-config (consigliato) {#using-firmware-config-web-ui-preferred}

Apri l'interfaccia web [firmware-config](firmware_config.md), vai alla sezione Camera e seleziona il servizio della fotocamera interna preferito oppure disabilitalo (la modifica del driver e della modalità di streaming è bloccata durante la stampa):
- **Hardware Accelerated (`v4l2-mpp`)** (valore INI `paxx12` per compatibilità) arresta `S90lmd`, riavvia `S99v4l2-mpp-mipi`, riavvia `S90lmd` affinché `20-camera-selection.sh` precarichi `libv4l2-imposter.so` e mantenga attivo il touchscreen, e riavvia Moonraker.
- **Snapmaker** (`snapmaker`) arresta `S99v4l2-mpp-mipi`, riavvia `S90lmd` usando il percorso originale della fotocamera e riavvia Moonraker affinché `/etc/hooks/moonraker.d/14-internal-camera.sh` rimuova `[webcam case]` da `02_internal_camera.cfg` senza lasciare una voce webcam bloccata in connessione.
- **Disabled** (`none`) richiede conferma, scrive `[camera] internal: none` in `extended2.cfg`, rimuove `[webcam case]` da `02_internal_camera.cfg` e arresta sia `S99v4l2-mpp-mipi` sia `S90lmd`. L'arresto di `lmd` disattiva il touchscreen (incluso HelixScreen) e il rilevamento dei difetti con IA anche dopo i riavvii, finché la fotocamera interna non viene riattivata.

Quando `camera-internal` è impostato su `paxx12` o `paxx12-ai`, nella sezione Camera appare anche **Internal Camera Stream Mode** (`camera-internal-stream-mode`), con le opzioni `WebRTC` (predefinita), `H.264` e `MJPEG`. La modifica salva `[camera] internal_stream_mode` in `extended2.cfg` e riavvia Moonraker affinché `/etc/hooks/moonraker.d/14-internal-camera.sh` aggiorni sul posto l'unica voce `[webcam case]` in `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg`, senza creare webcam duplicate.

#### Configurazione manuale (avanzata) {#manual-setup-advanced}

**Passaggio 1:** modifica `/home/lava/printer_data/config/extended/extended2.cfg`.

Per passare al servizio originale Snapmaker:
```ini
[camera]
internal: snapmaker
```

Per disabilitare completamente la fotocamera interna (disabilita anche i timelapse):
```ini
[camera]
internal: none
```

**Passaggio 2:** (facoltativo) imposta `internal_stream_mode` sotto `[camera]` in `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
internal_stream_mode: webrtc
```

L'hook Moonraker `/etc/hooks/moonraker.d/14-internal-camera.sh` rigenera `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg` all'avvio di Moonraker con una sola sezione `[webcam case]`. Un eventuale file preesistente senza `# Managed by ` viene salvato una volta in `02_internal_camera.cfg.bak`.

**Modalità di streaming disponibili:**
- `webrtc` - streaming WebRTC (`webrtc-camerastreamer`, `/webcam/webrtc`, predefinito)
- `h264` - streaming iframe H264/MJPEG (`iframe`, `/webcam/player`)
- `mjpeg` - streaming MJPEG (`mjpegstreamer-adaptive`, `/webcam/stream.mjpg`)

**Passaggio 3:** riavvia la stampante per applicare le modifiche.

Nota: per la fotocamera interna può essere attivo un solo servizio e una sola modalità di streaming alla volta.

### Configurazione della fotocamera USB {#usb-camera-configuration}

Il supporto per la fotocamera USB è disabilitato per impostazione predefinita (solo servizio `v4l2-mpp`).

#### Uso dell'interfaccia web firmware-config (consigliato) {#using-firmware-config-web-ui-preferred-1}

Apri l'interfaccia web [firmware-config](firmware_config.md), vai alla sezione Camera e abilita il supporto per la fotocamera USB. Questo configura automaticamente il servizio della fotocamera e le impostazioni di streaming di Moonraker.

#### Configurazione manuale (avanzata) {#manual-setup-advanced-1}

**Passaggio 1:** modifica `/home/lava/printer_data/config/extended/extended2.cfg` per abilitare la fotocamera USB:
```ini
[camera]
usb: paxx12
```

**Passaggio 2:** (facoltativo) imposta `usb_stream_mode` sotto `[camera]` in `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
usb_stream_mode: webrtc
```

L'hook Moonraker `/etc/hooks/moonraker.d/15-usb-camera.sh` rigenera `/home/lava/printer_data/config/extended/moonraker/03_usb_camera.cfg` all'avvio di Moonraker con una sola sezione `[webcam usb]`. Un eventuale file preesistente senza `# Managed by ` viene salvato una volta in `03_usb_camera.cfg.bak`.

**Modalità di streaming disponibili:**
- `webrtc` - streaming WebRTC (`webrtc-camerastreamer`, `/webcam2/webrtc`, predefinito)
- `h264` - streaming iframe H264/MJPEG (`iframe`, `/webcam2/player`)
- `mjpeg` - streaming MJPEG (`mjpegstreamer-adaptive`, `/webcam2/stream.mjpg`)

<img src="images/usb_cam.png" alt="Fluidd USB camera settings" width="300"/>

**Passaggio 3:** riavvia la stampante per applicare le modifiche.

Per disabilitare la fotocamera USB, imposta `usb: none` in extended2.cfg.

Quando sono abilitate, le fotocamere USB sono accessibili su `http://<printer-ip>/webcam2/` e `03_usb_camera.cfg` di Moonraker viene sincronizzato automaticamente da `/etc/hooks/moonraker.d/15-usb-camera.sh` a partire da `[camera] usb` e `[camera] usb_stream_mode` (`webrtc`, `h264`, `mjpeg`), riutilizzando sempre l'unica sezione `[webcam usb]`. Se `[camera] usb_stream_mode` non è impostato, l'hook migra eventuali voci precedenti `h264` o `mjpeg` da `03_usb_camera.cfg` e le salva in `extended2.cfg`.

Le API JSON per il controllo delle fotocamere sono disponibili su `/webcam/api/controls` (interna) e `/webcam2/api/controls` (USB), tramite `/server/camera_controls/*` (vedi [API e contratti U1 Extended](u1_apis.md)).

Nota: per ogni fotocamera può essere attiva una sola modalità di streaming.

### Risoluzione e frequenza dei fotogrammi {#resolution--framerate}

Disponibile solo per il servizio della fotocamera Hardware Accelerated (`v4l2-mpp`).

La fotocamera interna è fissa a 1080p (necessario per il rilevamento IA); è possibile ridurre solo la frequenza dei fotogrammi. Per la fotocamera USB è possibile ridurre sia la risoluzione sia la frequenza dei fotogrammi per limitare l'uso di banda e CPU.

#### Uso dell'interfaccia web firmware-config (consigliato) {#using-firmware-config-web-ui-preferred-2}

Apri l'interfaccia web [firmware-config](firmware_config.md), vai alla sezione Camera e seleziona **Internal Camera Resolution** e/o **USB Camera Resolution**. **Internal Camera Resolution** appare quando la fotocamera interna è impostata su `paxx12` o `paxx12-ai`; **USB Camera Resolution** appare quando la fotocamera USB è impostata su `paxx12`.

#### Configurazione manuale (avanzata) {#manual-setup-advanced-2}

**Passaggio 1:** modifica `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
internal_resolution: 1080p25
usb_resolution: 720p25
```

Opzioni della fotocamera interna: `1080p30`, `1080p25` (predefinita), `1080p15`, `1080p5`.

Opzioni della fotocamera USB: `1080p30`, `1080p25` (predefinita), `1080p5`, `720p30`, `720p25`, `720p5`, `360p30`, `360p25`, `360p5`.

**Passaggio 2:** riavvia il servizio della fotocamera interessata (`S99v4l2-mpp-mipi` o `S99v4l2-mpp-usb`) oppure riavvia la stampante per applicare le modifiche.

### Esposizione della fotocamera interna {#internal-camera-exposure}

L’esposizione manuale richiede l’immagine di base di ForgeU1 `1.1.0`. La fotocamera interna `paxx12` usa l'esposizione automatica per impostazione predefinita. Seleziona **Internal Camera Exposure** in firmware-config per mantenere `exposure` e `analogue_gain` dai controlli della fotocamera, oppure imposta `internal_exposure: manual` sotto `[camera]` in `extended2.cfg`. Riavvia per applicare l'impostazione. L'esposizione manuale influisce anche sull'immagine usata per il rilevamento IA e i timelapse. Imposta l'esposizione in base alla luce.

L'impostazione non si applica a `snapmaker` o `paxx12-ai`. Quando è selezionato `manual`, la modifica della modalità della fotocamera interna in firmware-config riavvia la stampante per applicare la regolazione corretta. Se modifichi la modalità nel file di configurazione, riavvia successivamente.

### Streaming RTSP {#rtsp-streaming}

Lo streaming RTSP è disabilitato per impostazione predefinita (solo servizio `v4l2-mpp`).

Con la Base `1.1.0`, ogni client RTSP ha una coda separata. Se la coda si riempie, il client riprende dal fotogramma chiave H.264 (IDR) successivo con SPS e PPS. Lo streaming HTTP rimane invariato.

#### Uso dell'interfaccia web firmware-config (consigliato) {#using-firmware-config-web-ui-preferred-3}

Apri l'interfaccia web [firmware-config](firmware_config.md), vai alla sezione Camera e abilita lo streaming RTSP.

#### Configurazione manuale (avanzata) {#manual-setup-advanced-3}

**Passaggio 1:** modifica `/home/lava/printer_data/config/extended/extended2.cfg` per abilitare RTSP:
```ini
[camera]
rtsp: true
```

**Passaggio 2:** riavvia la stampante per applicare le modifiche.

I flussi RTSP saranno disponibili su:
- Fotocamera interna: `rtsp://<printer-ip>:8554/stream`
- Fotocamera USB: `rtsp://<printer-ip>:8555/stream`

### Modifiche telecamera Fluidd {#fluidd-camera-mods}

Aggiunte facoltative alle viste fotocamera di Fluidd, disattivate per impostazione predefinita:
- **Zoom** - scorri per ingrandire fino a 8x, trascina per spostare la vista e fai doppio clic per ripristinarla
- **Zoom + Overlay** - zoom e pannello di stato sulla fotocamera: stato della stampa, file, avanzamento, tempo rimanente e ora prevista (stima dello slicer combinata con l'avanzamento), temperature di ugello, piano e camera, utensili con i colori dei filamenti e quello attivo evidenziato, interruttore della luce, FPS e pulsante di arresto

Sono disponibili solo in Fluidd; Mainsail non cambia.

#### Uso dell'interfaccia web firmware-config (consigliato) {#using-firmware-config-web-ui-preferred-4}

Apri l'interfaccia web [firmware-config](firmware_config.md), vai alla sezione Web e seleziona **Fluidd Camera Mods**. Ricarica Fluidd (Ctrl+F5) per applicare la modifica.

#### Configurazione manuale (avanzata) {#manual-setup-advanced-4}

Modifica `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[web]
camera_mods: overlay
```

Opzioni: `off` (predefinita), `zoom`, `overlay`. Ricarica Fluidd per applicare la modifica.

### Registrazione della fotocamera {#camera-logging}

**Passaggio 1:** modifica `/home/lava/printer_data/config/extended/extended2.cfg` per abilitare la registrazione:
```ini
[camera]
logs: syslog
```

**Passaggio 2:** riavvia la stampante per applicare le modifiche.

I log sono disponibili in `/var/log/messages`.

## Supporto timelapse {#timelapse-support}

Attiva il timelapse nelle preferenze di stampa di Snapmaker. Il firmware originale registra con la fotocamera interna. Il video in diretta via USB non la sostituisce. Se Fluidd mostra uno schermo nero, controlla la diretta separatamente su `/webcam/`.

Il modulo di compatibilità di Moonraker mostra la cartella della fotocamera come `timelapse` in Fluidd e Mainsail. Restituisce sempre `enabled: false` e non salva le impostazioni. Controlla il G-code dello slicer in [Regolazioni di stampa](tweaks.md).

Se un MP4 non si apre, prova `fix_timelapse broken.mp4 recovered.mp4` tramite SSH. Puoi recuperare solo i fotogrammi esistenti.
