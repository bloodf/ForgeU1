---
title: "Kameraunterstützung"
---

# Kameraunterstützung {#camera-support}


ForgeU1 unterstützt hardwarebeschleunigte Kameras mit WebRTC-Streaming.

## Funktionen {#features}

- Hardwarebeschleunigtes Kamerasystem (Rockchip MPP/VPU) mit WebRTC-Streaming
- Interne MIPI-CSI-Kamera und USB-Kameras
- WebRTC-Streaming mit geringer Latenz und bester Qualität und Leistung
- Erkennt im laufenden Betrieb angeschlossene USB-Kameras
- Einstellbare Profile für Auflösung und Bildrate (nur Dienst `v4l2-mpp`)
- Kameraeinstellungen im Browser, die einen Neustart überdauern
- Optionales RTSP-Streaming
- Kompatibel mit KI-Erkennung und Snapmaker-Cloud-Funktionen

## Kameras aufrufen {#accessing-cameras}

### Interne Kamera {#internal-camera}

Aufruf unter `http://<printer-ip>/webcam/`

Die Firmware richtet die interne Kamera automatisch ein und schaltet sie ein.

### USB-Kamera {#usb-camera}

Aufruf unter `http://<printer-ip>/webcam2/`

USB-Kameras musst du zuerst aktivieren. Folge dazu [USB-Kamera einrichten](#usb-camera-configuration).

## Kamerasteuerung {#camera-controls}

**Hinweis:** Kamerasteuerung und RTSP-Streaming gibt es nur mit dem hardwarebeschleunigten Kameradienst (`v4l2-mpp`).

Der Kameradienst `v4l2-mpp` bietet eine Weboberfläche, in der du Kameraeinstellungen in Echtzeit ändern kannst. Welche Einstellungen verfügbar sind, hängt von der Kamera ab.

### Kamerasteuerung aufrufen {#accessing-camera-controls}

Die Kamerasteuerung erreichst du unter diesen Adressen:
- Interne Kamera: `http://<printer-ip>/webcam/control`
- USB-Kamera: `http://<printer-ip>/webcam2/control`

Ist die jeweilige Kamera auf **Hardwarebeschleunigt (`v4l2-mpp`)** eingestellt (`paxx12` in `extended2.cfg`), zeigt Firmware Config neben den Stream-Links auch die Schnelllinks **Interne Kamera steuern** und **USB-Kamera steuern**.

Um die aktiven `v4l2-mpp`-Kamerastream-Dienste (`S99v4l2-mpp-mipi` und `S99v4l2-mpp-usb`) ohne Druckerneustart neu zu starten, wähle **Kamerastreams neu starten** unter **Aktionen → Dienste** in Firmware Config.

### Kameraeinstellungen speichern {#settings-persistence}

Kameraeinstellungen bleiben nach einem Neustart automatisch erhalten:
- Interne Kamera: `/oem/printer_data/config/extended/camera/case.json`
- USB-Kamera: `/oem/printer_data/config/extended/camera/usb.json`

Um die Kameraeinstellungen auf die Standardwerte zurückzusetzen, lösche die betreffende JSON-Datei und starte den Drucker neu.

## Konfiguration {#configuration}

### Interne Kamera auswählen {#internal-camera-selection}

Standardmäßig verwendet ForgeU1 einen eigenen hardwarebeschleunigten Kameradienst (`paxx12` / `v4l2-mpp`).

#### Über die Weboberfläche von Firmware Config (empfohlen) {#using-firmware-config-web-ui-preferred}

Öffne [Firmware Config](firmware_config.md) und wechsle zum Bereich „Kamera“. Wähle den gewünschten Dienst für die interne Kamera oder deaktiviere sie. Kameratreiber und Stream-Modus lassen sich während des Drucks nicht ändern:
- **Hardwarebeschleunigt (`v4l2-mpp`)** (INI-Wert `paxx12` aus Kompatibilitätsgründen) stoppt `S90lmd`, startet `S99v4l2-mpp-mipi` neu und startet `S90lmd` wieder, damit `20-camera-selection.sh` die Datei `libv4l2-imposter.so` vorab lädt und der Touchscreen aktiv bleibt. Danach startet Moonraker neu.
- **Snapmaker** (`snapmaker`) stoppt `S99v4l2-mpp-mipi`, startet `S90lmd` mit dem Original-Kamerapfad neu und startet Moonraker neu. Dadurch entfernt `/etc/hooks/moonraker.d/14-internal-camera.sh` den Eintrag `[webcam case]` aus `02_internal_camera.cfg`, damit kein Webcam-Eintrag mit einem endlosen Verbindungsversuch stehen bleibt.
- **Deaktiviert** (`none`) fragt nach einer Bestätigung, schreibt `[camera] internal: none` nach `extended2.cfg`, entfernt `[webcam case]` aus `02_internal_camera.cfg` und stoppt `S99v4l2-mpp-mipi` und `S90lmd`. Das Stoppen von `lmd` schaltet den Touchscreen (einschließlich HelixScreen) und die KI-Fehlererkennung auch über Neustarts hinweg aus, bis du die interne Kamera wieder aktivierst.

Steht `camera-internal` auf `paxx12` oder `paxx12-ai`, erscheint im Kamerabereich auch **Stream-Modus der internen Kamera** (`camera-internal-stream-mode`) mit `WebRTC` (Standard), `H.264` und `MJPEG`. Beim Ändern speichert die Firmware `[camera] internal_stream_mode` in `extended2.cfg` und startet Moonraker neu. Damit aktualisiert `/etc/hooks/moonraker.d/14-internal-camera.sh` den einzigen `[webcam case]`-Eintrag in `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg` direkt, ohne doppelte Webcam-Einträge anzulegen.

#### Manuelle Einrichtung (erweitert) {#manual-setup-advanced}

**Schritt 1:** Bearbeite `/home/lava/printer_data/config/extended/extended2.cfg`.

So wechselst du zu Snapmakers Original-Kameradienst:
```ini
[camera]
internal: snapmaker
```

So deaktivierst du die interne Kamera vollständig. Das deaktiviert auch Zeitraffer:
```ini
[camera]
internal: none
```

**Schritt 2 (optional):** Setze `internal_stream_mode` unter `[camera]` in `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
internal_stream_mode: webrtc
```

Der Moonraker-Hook `/etc/hooks/moonraker.d/14-internal-camera.sh` erzeugt `/home/lava/printer_data/config/extended/moonraker/02_internal_camera.cfg` beim Start von Moonraker neu und setzt einen einzelnen Abschnitt `[webcam case]`. Eine vorhandene Datei ohne `# Managed by ` sichert er einmalig nach `02_internal_camera.cfg.bak`.

**Verfügbare Stream-Modi:**
- `webrtc`: WebRTC-Streaming (`webrtc-camerastreamer`, `/webcam/webrtc`, Standard)
- `h264`: H264/MJPEG-Streaming per Iframe (`iframe`, `/webcam/player`)
- `mjpeg`: MJPEG-Streaming (`mjpegstreamer-adaptive`, `/webcam/stream.mjpg`)

**Schritt 3:** Starte den Drucker neu, um die Änderungen zu übernehmen.

Für die interne Kamera können jeweils nur ein Kameradienst und ein Stream-Modus aktiv sein.

### USB-Kamera einrichten {#usb-camera-configuration}

USB-Kameras sind standardmäßig deaktiviert (nur Dienst `v4l2-mpp`).

#### Über die Weboberfläche von Firmware Config (empfohlen) {#using-firmware-config-web-ui-preferred-1}

Öffne [Firmware Config](firmware_config.md), wechsle zum Kamerabereich und aktiviere die USB-Kamera. Das richtet den Kameradienst und die Moonraker-Streaming-Einstellungen automatisch ein.

#### Manuelle Einrichtung (erweitert) {#manual-setup-advanced-1}

**Schritt 1:** Bearbeite `/home/lava/printer_data/config/extended/extended2.cfg`, um die USB-Kamera zu aktivieren:
```ini
[camera]
usb: paxx12
```

**Schritt 2 (optional):** Setze `usb_stream_mode` unter `[camera]` in `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
usb_stream_mode: webrtc
```

Der Moonraker-Hook `/etc/hooks/moonraker.d/15-usb-camera.sh` erzeugt `/home/lava/printer_data/config/extended/moonraker/03_usb_camera.cfg` beim Start von Moonraker neu und setzt einen einzelnen Abschnitt `[webcam usb]`. Eine vorhandene Datei ohne `# Managed by ` sichert er einmalig nach `03_usb_camera.cfg.bak`.

**Verfügbare Stream-Modi:**
- `webrtc`: WebRTC-Streaming (`webrtc-camerastreamer`, `/webcam2/webrtc`, Standard)
- `h264`: H264/MJPEG-Streaming per Iframe (`iframe`, `/webcam2/player`)
- `mjpeg`: MJPEG-Streaming (`mjpegstreamer-adaptive`, `/webcam2/stream.mjpg`)

<img src="images/usb_cam.png" alt="USB-Kameraeinstellungen in Fluidd" width="300"/>

**Schritt 3:** Starte den Drucker neu, um die Änderungen zu übernehmen.

Setze in extended2.cfg den Wert `usb: none`, um die USB-Kamera zu deaktivieren.

Aktivierte USB-Kameras sind unter `http://<printer-ip>/webcam2/` erreichbar. Moonrakers `03_usb_camera.cfg` wird von `/etc/hooks/moonraker.d/15-usb-camera.sh` automatisch mit `[camera] usb` und `[camera] usb_stream_mode` (`webrtc`, `h264`, `mjpeg`) abgeglichen. Der Abgleich verwendet immer denselben Abschnitt `[webcam usb]`. Ist `[camera] usb_stream_mode` nicht gesetzt, übernimmt der Hook einen vorhandenen älteren Eintrag `h264` oder `mjpeg` aus `03_usb_camera.cfg` und speichert ihn dauerhaft in `extended2.cfg`.

JSON-APIs zur Kamerasteuerung gibt es unter `/webcam/api/controls` (intern) und `/webcam2/api/controls` (USB). `/server/camera_controls/*` stellt sie bereit. Siehe [U1-Extended-APIs und Schnittstellen](u1_apis.md).

Pro Kamera kann nur ein Stream-Modus aktiv sein.

### Auflösung und Bildrate {#resolution--framerate}

Nur für den hardwarebeschleunigten Kameradienst (`v4l2-mpp`) verfügbar.

Die interne Kamera ist auf 1080p festgelegt, weil die KI-Erkennung diese Auflösung braucht. Du kannst nur die Bildrate senken. Bei der USB-Kamera kannst du sowohl Auflösung als auch Bildrate senken, um Bandbreite und CPU-Last zu reduzieren.

#### Über die Weboberfläche von Firmware Config (empfohlen) {#using-firmware-config-web-ui-preferred-2}

Öffne [Firmware Config](firmware_config.md), wechsle zum Bereich „Kamera“ und wähle **Auflösung der internen Kamera**, **Auflösung der USB-Kamera** oder beides. **Auflösung der internen Kamera** erscheint, wenn die interne Kamera auf `paxx12` oder `paxx12-ai` steht. **Auflösung der USB-Kamera** erscheint, wenn die USB-Kamera auf `paxx12` steht.

#### Manuelle Einrichtung (erweitert) {#manual-setup-advanced-2}

**Schritt 1:** Bearbeite `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[camera]
internal_resolution: 1080p25
usb_resolution: 720p25
```

Optionen der internen Kamera: `1080p30`, `1080p25` (Standard), `1080p15`, `1080p5`.

Optionen der USB-Kamera: `1080p30`, `1080p25` (Standard), `1080p5`, `720p30`, `720p25`, `720p5`, `360p30`, `360p25`, `360p5`.

**Schritt 2:** Starte den betreffenden Kameradienst (`S99v4l2-mpp-mipi` oder `S99v4l2-mpp-usb`) oder den Drucker neu, damit die Änderungen wirksam werden.

### Belichtung der internen Kamera {#internal-camera-exposure}

Für die manuelle Belichtung ist das Basisimage von ForgeU1 `1.1.0` erforderlich. Die interne Kamera `paxx12` verwendet standardmäßig die Belichtungsautomatik. Wähle **Belichtung der internen Kamera** in Firmware Config, damit `exposure` und `analogue_gain` aus der Kamerasteuerung erhalten bleiben. Alternativ setze `internal_exposure: manual` unter `[camera]` in `extended2.cfg`. Starte den Drucker neu, um die Einstellung anzuwenden. Die manuelle Belichtung wirkt sich auch auf das Bild für die KI-Erkennung und den Zeitraffer aus. Passe die Belichtung an die Lichtverhältnisse an.

Die Einstellung gilt nicht für `snapmaker` oder `paxx12-ai`. Ist `manual` ausgewählt, startet Firmware Config den Drucker neu, wenn du den Modus der internen Kamera änderst. Dadurch wird die passende Abstimmung angewendet. Wenn du den Modus in der Konfigurationsdatei änderst, starte den Drucker danach neu.

### RTSP-Streaming {#rtsp-streaming}

RTSP-Streaming ist standardmäßig deaktiviert (nur Dienst `v4l2-mpp`).

Ab Base `1.1.0` hat jeder RTSP-Client eine eigene Warteschlange. Ist sie voll, setzt dieser Client die Wiedergabe beim nächsten H.264-Schlüsselbild (IDR) mit SPS und PPS fort. HTTP-Streaming bleibt unverändert.

#### Über die Weboberfläche von Firmware Config (empfohlen) {#using-firmware-config-web-ui-preferred-3}

Öffne [Firmware Config](firmware_config.md), wechsle zum Bereich „Kamera“ und aktiviere RTSP-Streaming.

#### Manuelle Einrichtung (erweitert) {#manual-setup-advanced-3}

**Schritt 1:** Bearbeite `/home/lava/printer_data/config/extended/extended2.cfg`, um RTSP zu aktivieren:
```ini
[camera]
rtsp: true
```

**Schritt 2:** Starte den Drucker neu, um die Änderungen zu übernehmen.

Die RTSP-Streams sind anschließend hier erreichbar:
- Interne Kamera: `rtsp://<printer-ip>:8554/stream`
- USB-Kamera: `rtsp://<printer-ip>:8555/stream`

### Fluidd-Kameraerweiterungen {#fluidd-camera-mods}

Optionale Erweiterungen für die Kameraansichten in Fluidd, standardmäßig aus:
- **Zoom**: Scrolle zum Vergrößern bis auf das Achtfache, ziehe zum Verschieben und doppelklicke zum Zurücksetzen.
- **Zoom + Einblendung**: Ergänzt den Zoom um ein Statusfeld im Kamerabild. Es zeigt Druckstatus, Datei, Fortschritt, Restzeit und voraussichtliches Ende aus Slicer-Schätzung und Fortschritt. Dazu kommen Düsen-, Bett- und Bauraumtemperatur, die Werkzeuge mit Filamentfarben und Markierung des aktiven Werkzeugs, ein Lichtschalter, die Bildrate und eine Stopp-Schaltfläche.

Die Erweiterungen gelten nur für Fluidd. Mainsail bleibt unverändert.

#### Über die Weboberfläche von Firmware Config (empfohlen) {#using-firmware-config-web-ui-preferred-4}

Öffne [Firmware Config](firmware_config.md), wechsle zum Bereich „Web“ und wähle **Fluidd-Kameraerweiterungen**. Lade Fluidd mit Strg+F5 neu, um die Änderung zu übernehmen.

#### Manuelle Einrichtung (erweitert) {#manual-setup-advanced-4}

Bearbeite `/home/lava/printer_data/config/extended/extended2.cfg`:
```ini
[web]
camera_mods: overlay
```

Optionen: `off` (Standard), `zoom`, `overlay`. Lade Fluidd neu, um die Änderung zu übernehmen.

### Kameraprotokolle {#camera-logging}

**Schritt 1:** Bearbeite `/home/lava/printer_data/config/extended/extended2.cfg`, um die Protokollierung einzuschalten:
```ini
[camera]
logs: syslog
```

**Schritt 2:** Starte den Drucker neu, um die Änderungen zu übernehmen.

Die Protokolle liegen in `/var/log/messages`.

## Zeitraffer {#timelapse-support}

Aktiviere den Zeitraffer in den Druckeinstellungen von Snapmaker. Die Originalfirmware nimmt mit der internen Kamera auf. Ein USB-Livestream kann sie nicht ersetzen. Bleibt das Bild in Fluidd schwarz, prüfe den Livestream separat unter `/webcam/`.

Das Moonraker-Modul stellt den Kameraordner in Fluidd und Mainsail als `timelapse` bereit. Es meldet immer `enabled: false` und speichert keine Einstellungen. Prüfe den G-Code des Slicers unter [Druckanpassungen](tweaks.md).

Wenn eine MP4-Datei nicht abspielbar ist, versuche über SSH `fix_timelapse broken.mp4 recovered.mp4`. Damit kannst du nur vorhandene Bilder retten.
