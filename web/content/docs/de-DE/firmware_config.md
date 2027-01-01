---
title: "Firmwarekonfiguration"
---

# Firmwarekonfiguration {#firmware-configuration}


> Wenn du noch `extended.cfg` verwendest, übertrage deine Einstellungen nach `extended2.cfg` oder verwende Firmware Config. Bei einem Upgrade von ForgeU1 1.0.5 bleibt die vorhandene Datei `extended2.cfg` erhalten.

Du kannst ForgeU1 auf zwei Arten konfigurieren.

1. **Weboberfläche Firmware Config**: Verwaltet Einstellungen und Firmware-Updates und bietet Funktionen zur Fehlerbehebung
2. **extended2.cfg**: Konfigurationsdatei zum Anpassen des Firmwareverhaltens

## Weboberfläche Firmware Config {#firmware-config-web-interface}

Öffne Firmware Config unter `http://<printer-ip>/firmware-config/` oder über **Firmware Config** in der oberen Leiste von Fluidd oder Mainsail. Die Schaltfläche öffnet einen neuen Tab. Fluidd zeigt sie unabhängig vom Port an, wenn die gewählte Moonraker-Verbindung denselben Hostnamen wie diese Seite verwendet. Bei einem anderen Hostnamen wird sie ausgeblendet.

Die Oberfläche hat fünf Ansichten (**Übersicht**, **Einstellungen**, **Aktionen**, **Updates und Sicherung** sowie **Hilfe und Dokumentation**) in einer responsiven Navigationsleiste, die auf kleinen Bildschirmen unten liegt. Dazu kommen eine zentrale Suchpalette (`/` oder `Ctrl+K`/`⌘K`), Kategoriefilter, der Schalter **Nur geänderte** für Einstellungen, die vom Standardwert abweichen, `Idle only`-Markierungen für während des Drucks gesperrte Bedienelemente, ein seitlich eingeblendeter kontextbezogener Hilfebereich (`?` in Zeilen, Dialogen und der Kopfzeile) und die Designauswahl `Auto` / `Dark` / `Light`. Einstellungen mit zwei Optionen verwenden segmentierte Auswahlschalter. Ab drei Optionen erscheint ein Auswahlmenü. Alle Ressourcen und die Dokumentation werden lokal geladen. Externe Schriftarten, CDNs und Skripte sind nicht erforderlich.

Firmware Config und Filament Manager verwenden standardmäßig die Sprache deines Browsers. In der Sprachauswahl kannst du eine andere Sprache einstellen. Beide Seiten verwenden dieselbe Einstellung (`u1-locale`), wenn du sie im selben Browser unter demselben Ursprung öffnest. Hebräisch wird von rechts nach links dargestellt. Fehlende Übersetzungen und Offline-Anleitungen erscheinen auf Englisch. Übersetzte Anleitungen findest du auf der [ForgeU1-Website](https://forgeu1.vercel.app).

| Fluidd | Mainsail |
| --- | --- |
| ![Firmware Config in der oberen Fluidd-Leiste](screenshots/firmware-config-topbar.png) | ![Firmware Config in der oberen Mainsail-Leiste](screenshots/firmware-config-topbar-mainsail.png) |

**Hinweis:** Firmware Config ist nur im erweiterten Modus verfügbar. Öffne am Drucker-Touchscreen **Settings > Maintenance > Advanced Mode**, aktiviere den Modus und starte den Drucker neu.

![Übersicht von Firmware Config](screenshots/firmware-config.png)

### Status {#status}

Zeigt unter anderem folgende Systeminformationen an:
- Version der Basisfirmware
- Build-Version und Profil
- Aktiver Firmware-Slot (A/B)
- Gerätename

### Schnellzugriff {#quick-links}

Die verfügbaren Links hängen von den aktuellen Einstellungen ab:
- **Weboberfläche**: Öffnet Fluidd oder Mainsail
- **Interne Kamera**: Kamerastream, wenn der hardwarebeschleunigte Dienst `v4l2-mpp` aktiv ist
- **USB-Kamera**: USB-Kamerastream, sofern aktiviert
- **Bildschirmfernzugriff**: Fernzugriff auf den Bildschirm, sofern aktiviert
- **Push-Benachrichtigungen**: Benachrichtigungseinstellungen ([Push-Benachrichtigungen](notifications.md))

### Einstellungen {#settings}

Nach dem Speichern wartet der Dialog auf die aktualisierten Einstellungen. Wenn das Speichern erfolgreich war, die Seite die Einstellungen aber nicht neu laden konnte, schließe den Dialog und wähle **Aktualisieren**. Wiederhole die Änderung nicht. Aktualisierungsanfragen laufen nach 30 Sekunden ab. Aktionen werden verfügbar, sobald die jeweilige Liste samt Bestätigungsdialogen geladen ist.

Ändere die Einstellungen direkt in der Weboberfläche:

| Einstellung | Optionen | Beschreibung |
|---------|---------|-------------|
| Weboberfläche | Fluidd, Mainsail | Zwischen den Weboberflächen wechseln |
| Webdesign | Snapmaker U1 dunkel, Snapmaker U1 hell, Original | Snapmaker-U1-Studio-Design für Fluidd und Mainsail wählen (`[web] theme`, Standard `u1-dark`). Lade Fluidd oder Mainsail nach dem Wechsel neu. **Original** stellt die eigenen Einstellungen der App wieder her |
| Anmeldung verlangen (nur Fluidd) | Aktiviert, Deaktiviert | Anmeldung für den Zugriff auf die Moonraker-API verlangen |
| Regeln für USB-Geräte | Deaktiviert, Aktiviert | [Berechtigungen für serielle USB-Geräte oder Energieeinstellungen für USB-Hubs](data_persistence.md#usb-device-rules) beim Start anwenden, ohne den Debugmodus des Touchscreens einzuschalten |
| HTTPS-Zertifikat | Deaktiviert, Selbstsigniert, Manuell, ACME | [HTTPS und optionale Clientzertifikate](https.md) einrichten |
| Syncthing | Deaktiviert, Aktiviert | [Ausgewählte Ordner](syncthing.md) mit gekoppelten Geräten synchronisieren |
| KI fragen | Deaktiviert, Aktiviert | [Browserassistenten mit Lesezugriff](assistant.md) anzeigen |
| Belichtung der internen Kamera | Automatisch, Manuell | Belichtungssteuerung für die interne hardwarebeschleunigte Kamera wählen |
| Interne Kamera | Hardwarebeschleunigt (v4l2-mpp), Snapmaker, Deaktiviert | Kameradienst wählen. Der INI-Wert `paxx12` bleibt aus Kompatibilitätsgründen erhalten |
| Auflösung der internen Kamera | 1080p30, 1080p25, 1080p15, 1080p5 | Bildrate der internen Kamera (nur beim Dienst `v4l2-mpp`. Für die KI-Erkennung bleibt die Auflösung bei 1080p) |
| Kamera-RTSP-Stream | Aktiviert, Deaktiviert | RTSP-Streaming aktivieren |
| USB-Kamera | Aktiviert, Deaktiviert | USB-Kameraunterstützung aktivieren |
| Auflösung der USB-Kamera | 1080p30, 1080p25, 1080p5, 720p30, 720p25, 720p5, 360p30, 360p25, 360p5 | Auflösung und Bildrate der USB-Kamera (nur beim Dienst `v4l2-mpp`) |
| Bildschirmfernzugriff | Aktiviert, Deaktiviert | Fernzugriff auf den Bildschirm aktivieren |
| Aktive Drucke schützen | Aktiviert, Deaktiviert | Änderungen in Firmware Config sowie Host-Neustarts und -Abschaltungen aus Fluidd oder Mainsail ablehnen, wenn sie einen aktiven Druck unterbrechen würden ([Details](#protect-active-prints)) |
| Erweiterte Einstellungen wiederherstellen | Aktiviert, Deaktiviert | Bereich zum Sichern und Wiederherstellen anzeigen ([Details](#backup-and-restore)) |
| Host über Fluidd neu starten und herunterfahren | Aktiviert, Deaktiviert | Die Host-Schaltflächen zum Neustarten und Herunterfahren in Fluidd und Mainsail über das freigegebene Hilfsprogramm `sudo` zulassen |
| Kamerastreams schützen | Aktiviert, Deaktiviert | Moonraker-Anmeldung für `/webcam/` bis `/webcam4/` verlangen (nur Fluidd. RTSP `:8554`/`:8555` läuft an nginx vorbei) |
| Exporter für Klipper-Messwerte | Aktiviert, Deaktiviert | Prometheus-Messwerte aktivieren |
| VPN-Anbieter | Keiner, Tailscale | VPN-Fernzugriff aktivieren (experimentell), optional mit eigener Steuerungsserver-URL (Headscale) |
| Cloud | Keiner, OctoEverywhere | Cloud-Fernzugriff aktivieren (experimentell). Funktioniert parallel zur Webanmeldung |
| Netzwerk | Hostname, mDNS-Hostnamenalias | DHCP- und Systemhostname ([Hostname](hostname.md)) und Bekanntgabe über `<mdns_hostname>.local` konfigurieren |
| Snapmaker-Komponenten | Filamenterkennung, RFID-Tags beschreiben, Spule ohne Tag entfernen, Heizbetttyp, Filamentzuführungen, Touchscreen-Oberfläche (experimentell), Touchscreen-Sprache | Integrierte Hardware- und Oberflächenkomponenten von Snapmaker auswählen ([Übersetzungen](touchscreen_translations.md)) |
| Integrationen | Firmware-Update, Flashen aktueller MCUs überspringen, AFC Lite über Fluidd/Mainsail, Spoolman-Integration, Spoolman-Tag-Speicher, Spoolman-Kartencache bereinigen, Untertyp vom Tag beibehalten, in Fluidd ausgewählte Spule zuweisen, PandaBreath-/DragonBreath-Bauraumheizung (mit Schalter für das Warten auf Abkühlung) | Optionale Anbindungen für Zubehör und Dienste |
| Druckeinstellungen | Bettnetzkalibrierung erzwingen, Objektverarbeitung für adaptives Bettnetz, Zeitraffer erzwingen, sicher pausieren beim Druck pro Objekt, intelligente Flusskalibrierung, manuelle Abluftlüfterdrehzahl beibehalten, Mindestdrehzahl des Abluftlüfters | Einstellungen zum Druckverhalten ([Anpassungen](tweaks.md)) |
| Anpassungen | Höchstgeschwindigkeit, TMC AutoTune, reduzierter TMC-Motorstrom, RFID-Leseleistung (Steckplätze 3 und 4), Temperatursensor der Hauptplatine, Z-Beschleunigung, Leerlaufzeit bis zum Abschalten, Bogenauflösung, Input-Shaper-Diagramme, Klipper-Hooks für Druckereignisse, WLAN-Energiesparmodus deaktivieren | Experimentelle Klipper-Anpassungen ([Anpassungen](tweaks.md)) |
| Fehlerbehebung | Defekten Druckkopf überbrücken | Druckkopfthermistor vorübergehend überbrücken, um die übrigen Druckköpfe weiterzuverwenden ([Defekten Druckkopf überbrücken](faulty_toolhead.md)) |

![Einstellungen in Firmware Config](screenshots/firmware-config-settings.png)

Änderungen werden sofort übernommen und die betroffenen Dienste neu gestartet.

Firmware Config führt jeweils eine Änderung aus. Beginnt eine weitere Änderung, während eine läuft, wird sie mit `Another operation is already in progress` abgelehnt. Eine bereits gestartete Änderung läuft bis zum Ende, auch wenn du die Seite schließt.

### Aktive Drucke schützen {#protect-active-prints}

Solange ein Druck läuft oder pausiert ist, lehnen Firmware Config und Moonraker Folgendes ab:

- Firmware-Updates per URL oder Datei
- Wiederherstellen einer Sicherung der erweiterten Konfiguration
- **Klipper neu starten** und **System neu starten**
- Host-Neustarts und -Abschaltungen aus Fluidd und Mainsail (Moonraker antwortet mit HTTP `409`)
- **Erweiterte Einstellungen zurücksetzen**, **Zurücksetzen und Backup-Firmware starten** und **Zur Backup-Firmware wechseln**
- Andere Einstellungen und Aktionen, die in ihrer YAML-Datei mit `block_while_printing: true` gekennzeichnet sind

Einstellungen ohne diese Kennzeichnung können auch während eines Drucks Dienste neu starten. Firmware Config fragt den Druckstatus bei Moonraker ab. Antwortet Moonraker nicht innerhalb von 2 Sekunden, ist die Änderung zulässig. So kannst du auch einen Drucker mit defekter Konfiguration reparieren.

Wenn du solche Änderungen während eines Drucks vornehmen willst, setze **Aktive Drucke schützen** auf **Deaktiviert**.

### RFID-Leseleistung (Steckplätze 3 und 4) {#rfid-reader-power-slots-3-and-4}

Belasse **Original**, wenn alle Tags korrekt gelesen werden. Steckplätze 3 und 4 teilen sich einen Leser. Liegt in Steckplatz 4 eine Spule mit Tag, wird Steckplatz 3 unter Umständen nicht gelesen oder zeigt das Filament von Steckplatz 4. Wähle dann **Reduziert**, um die Leseleistung beider Steckplätze auf etwa ein Viertel zu senken. Die Leistung wird für beide gemeinsam geändert, weil eine Verringerung nur für Steckplatz 3 bei einem Nutzer dazu führte, dass Steckplatz 4 nichts mehr las. Die Steckplätze 1 und 2 bleiben unverändert.

Wenn ein Steckplatz seinen eigenen Tag danach nicht mehr liest, wechsle zurück zu **Original** und prüfe die Position des Tags.

So prüfst du eine Änderung:

1. Lege je eine Spule mit Tag in Steckplatz 3 und Steckplatz 4 ein.
2. Öffne die Filamentseite und drücke mehrmals **Spulen-Tags lesen**. Beim Ändern der Einstellung starten die Leser neu, daher müssen die Tags erneut gelesen werden.
3. Wiederhole die Prüfung erst nur mit der Spule in Steckplatz 3 und dann nur mit der Spule in Steckplatz 4.

Jeder Steckplatz sollte jedes Mal sein eigenes Filament anzeigen. Einzelheiten findest du unter [RFID-Leseleistung](design/rfid.md#rfid-reader-power).

### Fehlerbehebung {#troubleshooting}

Verfügbare Aktionen:
- **MCU-Firmwareversionen anzeigen**: Firmwareversionen der Mikrocontroller anzeigen
- **Systemprotokolle sammeln**: Systemprotokolle zur Fehlersuche erstellen und herunterladen
- **Erweiterte Einstellungen exportieren**: Erweiterte Konfiguration herunterladen ([Details](#backup-and-restore))
- **Klipper neu starten**: Klipper-Dienst neu starten
- **Moonraker neu starten**: Moonraker-Dienst neu starten
- **System neu starten**: Drucker neu starten
- **Änderungen rückgängig machen**: Konfigurationsänderungen entfernen und dauerhafte Speicherung deaktivieren
- **Backup-Firmware wiederherstellen**: Vorherige Firmwareversion wiederherstellen

### Tastenkürzel {#keyboard-shortcuts}

Die Kürzel gelten, wenn der Fokus außerhalb von Text- und Auswahlfeldern liegt und keine IME-Eingabe aktiv ist:

| Tastenkürzel | Aktion |
| --- | --- |
| `/` oder `Ctrl+K` / `⌘K` | Gemeinsame Suche für Einstellungen, Aktionen und Dokumentation öffnen |
| `?` | Kontextbezogenen Hilfebereich zur aktuellen Seite öffnen |
| `ArrowUp` / `ArrowDown` | Zwischen Suchergebnissen in der Suchpalette wechseln |
| `Home` / `End` | Zum ersten oder letzten Suchergebnis springen |
| `Enter` | Ausgewähltes Suchergebnis öffnen |
| `Escape` | Obersten Hilfebereich, Dialog oder die Suchpalette schließen |

### Sichern und wiederherstellen {#backup-and-restore}

**Exportieren** lädt `extended-config-backup.tar.gz` herunter, eine Kopie des Ordners `extended` mit `extended2.cfg` und den Dateien in `klipper/` und `moonraker/`. Die Sicherung enthält alle in diesen Dateien gespeicherten Passwörter und Tokens. Gib sie daher nicht öffentlich weiter. Anpassungen, die über Links auf Dateien in der Firmware verweisen, werden als Kopien gespeichert. Nach der Wiederherstellung behalten sie den Stand der Sicherung und werden bei Firmware-Updates nicht mehr aktualisiert. Deaktiviere und aktiviere die jeweilige Anpassung, um sie wieder zu verknüpfen. Die Sicherung lässt symbolische Links aus, die nicht auf Dateien in `extended/` oder `/usr/local/share/` zeigen, ebenso harte Links auf Dateien, die einem anderen Benutzer gehören.

So stellst du eine Sicherung wieder her:

1. Wähle die Datei `.tar.gz` aus und klicke auf **Wiederherstellen**
2. Der aktuelle Ordner `extended` wird in `extended.backup.N` umbenannt. Die Sicherung nimmt seinen Platz ein
3. Starte den Drucker neu

Die Datei darf gepackt und entpackt höchstens 10 MB groß sein. Erlaubt sind höchstens 500 Einträge mit je höchstens 2 MB pro Datei. Archive mit Links, Gerätedateien oder Pfaden außerhalb des Ordners werden abgelehnt. Die aktuelle Konfiguration bleibt dabei erhalten.

Setze **Erweiterte Einstellungen wiederherstellen** auf **Deaktiviert**, um den Bereich auszublenden und Uploads zur Wiederherstellung abzulehnen.

### Firmware-Update {#firmware-upgrade}

Für Firmware-Updates stehen zwei Verfahren zur Verfügung:

**Über eine URL herunterladen:**
1. Gib eine Firmware-URL ein
2. Klicke auf „Herunterladen und aktualisieren“
3. Das System lädt die Firmware herunter und installiert sie

**Datei hochladen:**
1. Wähle eine Firmwaredatei aus oder ziehe sie in das Feld
2. Klicke auf „Hochladen und aktualisieren“
3. Die Datei wird hochgeladen und installiert

Nach einem erfolgreichen Update startet das System automatisch neu.

## Konfigurationsdatei (extended2.cfg) {#configuration-file-extended2cfg}

Für erweiterte Einstellungen kannst du die Konfigurationsdatei direkt bearbeiten.

### Speicherort der Datei {#file-location}

```
/home/lava/printer_data/config/extended/extended2.cfg
```

### Konfigurationsdatei bearbeiten {#editing-the-configuration-file}

Die Firmware legt die Datei `extended2.cfg` automatisch an.

Manche Optionen in Firmware Config, etwa Anpassungen und Hilfsfunktionen zur Fehlerbehebung, installieren Dateien in `extended/klipper/` oder `extended/moonraker/`, statt in `extended2.cfg` zu schreiben.

#### Über Fluidd oder Mainsail {#via-fluiddmainsail}

1. Öffne auf dem Drucker **Settings > Maintenance > Advanced Mode** und aktiviere den Modus
2. Öffne Fluidd oder Mainsail im Browser (`http://<printer-ip>`)
3. Öffne den Reiter **Configuration**
4. Wechsle in das Verzeichnis `extended` und öffne `extended2.cfg`
5. Ergänze oder ändere die gewünschten Einstellungen (siehe unten)
6. Speichere die Datei
7. Starte den Drucker neu

#### Per SSH {#via-ssh}

```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
```

Starte den Drucker nach dem Speichern neu.

### Konfigurationsoptionen {#configuration-options}

#### [web] {#web}

**frontend**: Auswahl der Weboberfläche (nur eine kann aktiv sein)
- `fluidd` (Standard): Weboberfläche Fluidd
- `mainsail`: Weboberfläche Mainsail

**firmware_config**: Weboberfläche Firmware Config aktivieren oder deaktivieren
- `true` (Standard): Firmware Config ist im erweiterten Modus unter `/firmware-config/` erreichbar
- `false`: Firmware Config bleibt auch im erweiterten Modus deaktiviert

**remote_screen**: Bildschirmfernzugriff unter `http://<printer-ip>/screen/` aktivieren
- `true`: Bildschirm im Browser ansehen und per Touch-Eingabe bedienen
- `false` (Standard): Bildschirmfernzugriff deaktiviert

Hinweis: Für den Bildschirmfernzugriff ist eine zusätzliche Moonraker-Konfiguration nötig. Die vollständige Einrichtung findest du unter [Bildschirmfernzugriff](remote_screen.md).

**protect_active_print**: Änderungen in Firmware Config ablehnen, die einen aktiven Druck abbrechen würden
- `true` (Standard): Siehe [Aktive Drucke schützen](#protect-active-prints)
- `false`: Änderungen zulassen

**config_restore**: Sicherung der erweiterten Konfiguration in Firmware Config wiederherstellen
- `true` (Standard): Siehe [Sichern und wiederherstellen](#backup-and-restore)
- `false`: Bereich ausblenden und Uploads zur Wiederherstellung ablehnen

**host_power_actions**: Neustarts und Abschaltungen des Hosts über Fluidd und Mainsail zulassen
- `true`: Erstellt `/run/host-power-actions.enabled`, damit `/usr/bin/sudo` die freigegebenen Befehle `reboot`, `poweroff` und `halt` zulässt
- `false`: Entfernt die Freigabedatei, damit das Hilfsprogramm Befehle zum Neustarten und Herunterfahren ablehnt

**protect_cameras**: Moonraker-Anmeldung für `/webcam/` bis `/webcam4/` verlangen
- `true`: Erzwingt `auth_request /webcam_auth_check;` für die Webcam-Pfade in der aktiven nginx-Site (nur Fluidd. RTSP auf `:8554` und `:8555` läuft an nginx vorbei)
- `false` (Standard): Webcam-HTTP-Endpunkte bleiben ohne Anmeldung zugänglich

#### [camera] {#camera}

**internal**: Kameradienst der internen Kamera auswählen (nur einer kann aktiv sein)
- `paxx12` (Standard): Hardwarebeschleunigter Kameradienst v4l2-mpp mit WebRTC und Zeitraffer
- `snapmaker`: Originaler Snapmaker-Kameradienst
- `none`: Interne Kamera deaktivieren

**internal_resolution**: Bildrate der internen Kamera (nur beim Dienst `v4l2-mpp`. Für die KI-Erkennung bleibt die Auflösung bei 1080p)
- `1080p30`, `1080p25` (Standard), `1080p15`, `1080p5`

**usb**: Kameradienst der USB-Kamera auswählen
- `paxx12`: USB-Kamera mit hardwarebeschleunigtem Dienst `v4l2-mpp` unter `http://<printer-ip>/webcam2/` aktivieren
- `none` (Standard): USB-Kamera deaktiviert

**usb_resolution**: Auflösung und Bildrate der USB-Kamera (nur beim Dienst `v4l2-mpp`)
- `1080p30`, `1080p25` (Standard), `1080p5`, `720p30`, `720p25`, `720p5`, `360p30`, `360p25`, `360p5`

**rtsp**: RTSP-Streaming aktivieren (nur beim Dienst `v4l2-mpp`)
- `true`: RTSP-Streaming unter `rtsp://<printer-ip>:8554/stream` (intern) und `rtsp://<printer-ip>:8555/stream` (USB) aktivieren
- `false` (Standard): RTSP-Streaming deaktiviert

**logs**: Ziel für die Protokolle des Kameradienstes
- `syslog`: Protokollierung nach `/var/log/messages` aktivieren

#### [components] {#components}

**rfid**: Verfahren zur Erkennung von Filament-Tags
- `snapmaker` (Standard): Integrierte RFID-Leser von Snapmaker
- `external`: Integrierte Leser deaktivieren (etwa bei externen Lesern)
- `openrfid`: Alternative Erkennung mit Unterstützung für weitere Spulen und Tags
- `openrfid-generic`: Wie openrfid, meldet aber alle Spulenhersteller als generisch

Die Einrichtung steht unter [Alternative Filamenterkennung](design/rfid.md#enabling-openrfid).

**rfid_tag_writer**: Befehle zum Schreiben von OpenSpool-Tags des Typs NTAG215/216 aktivieren (`FILAMENT_TAG_PEEK`, `FILAMENT_TAG_WRITE`, `FILAMENT_TAG_CANCEL`)
- `true`: `filament_tag_writer` in Klipper laden
- `false` (Standard): Tag-Schreibfunktion bleibt deaktiviert

**rfid_clear_stale**: Gespeicherte Spulendaten löschen, wenn beim Laden oder Klipper-Start kein Tag antwortet
- `true`: `FM175XX_CARD_ACTIVATE_ERR` beim Laden oder Start als Löschsignal behandeln (manuelle Änderungen bleiben erhalten)
- `false` (Standard): Zuvor gespeicherte Spulendaten beibehalten

**skip_current_mcu_flash**: Beim `upgrade_all` das Flashen von MCUs überspringen, auf denen bereits die Zielversion läuft
- `true`: Haupt- und Druckkopf-MCUs nicht flashen, wenn `get_mcu_version` mit `MCU_DESC` übereinstimmt (siehe [Firmware-Updatekanäle](firmware_upgrade.md))
- `false` (Standard): Alle MCUs wie bei der Originalfirmware flashen

**gui_language**: Sprache der originalen Touchscreen-Oberfläche
- `stock` (Standard): Sprachen der Originalfirmware
- `pl-PL`, `it-IT`, `pt-PT`: Mitgelieferte Übersetzung, die anstelle von Englisch erscheint. Siehe [Touchscreen-Übersetzungen](touchscreen_translations.md)

Du kannst auch [eine eigene Touchscreen-Sprache hochladen](touchscreen_translations.md#uploading-a-language). Die Touchscreen-Sprache ist unabhängig von der Spracheinstellung im Browser.

#### [backup_toolhead] {#backup_toolhead}

**mode** - [Reserve-Druckkopf](backup_toolhead.md), wenn eine Spule klemmt oder leer ist
- `none` - Verhalten der Originalfirmware (Standard)
- `auto` - Wechselt zu einem Druckkopf mit passendem Filament
- `screen` - Lässt dich zusätzlich eine Reserve auf dem Touchscreen wählen

#### [rfid_power] {#rfid_power}

**slot34**: RFID-Leseleistung für Steckplätze 3 und 4
- `stock` (Standard): Leseleistung aus der Originalkonfiguration (`medium` für Steckplatz 3 auf manchen Platinen, sonst volle Leistung)
- `reduced`: Etwa 25 % der werkseitigen Leseleistung für Steckplätze 3 und 4

Siehe [RFID-Leseleistung](design/rfid.md#rfid-reader-power).

#### [remote_access] {#remote_access}

**ssh**: SSH-Fernzugriff über dropbear aktivieren
- `true`: SSH-Zugriff aktivieren (Anmeldung mit Passwort und öffentlichem Schlüssel)
- `pubkey_only`: SSH-Zugriff nur mit öffentlichem Schlüssel aktivieren (Passwortanmeldung deaktiviert)
- `false` (Standard): SSH deaktiviert

Unter [SSH-Zugriff](ssh_access.md) findest du Einzelheiten zu autorisierten Schlüsseln und Hostschlüsseln.

**vpn**: VPN-Anbieter für Fernzugriff (nur einer kann aktiv sein)
- `none` (Standard): VPN deaktiviert
- `tailscale`: Über [Tailscale](https://tailscale.com) mit deinem Tailnet verbinden

**vpn_login_server**: Optionale eigene URL für den Tailscale-Steuerungsserver (zum Beispiel Headscale). Wird als `--login-server` an `tailscale up` übergeben

Die Einrichtung steht unter [Fernzugriff per VPN](vpn.md).

**cloud**
- `none` (Standard): Kein Cloud-Anbieter aktiviert.
- `octoeverywhere`: Fernzugriff über [OctoEverywhere.com](https://octoeverywhere.com). Bei aktivierter Webanmeldung wird der Moonraker-API-Schlüssel über `moonraker.sock` gelesen

Die Einrichtung steht unter [3D-Druck-Clouds](cloud.md).

#### [network] {#network}

**wlan_powersave_disable**: WLAN-Energiesparmodus ausschalten
- `true` (Standard): WLAN-Energiesparmodus deaktivieren
- `false`: Werkseitiges Verhalten des WLAN-Energiesparmodus beibehalten

**hostname_mode**: Modus für DHCP- und Systemhostname (siehe [Druckerhostname](hostname.md))
- `stock` (Standard): Werkseitigen Hostnamen `U1` behalten und Änderungen am Druckernamen nicht überwachen
- `auto`: Hostnamen mit dem Druckernamen abgleichen
- `custom`: `[network] hostname` verwenden

**hostname**: Eigener Hostname nach RFC 1123 (1–63 Zeichen), wenn `hostname_mode` auf `custom` steht

**mdns_hostname_alias**: `<mdns_hostname>.local` zusätzlich zum Seriennummerneintrag als mDNS-Dienst `_http._tcp` bekanntgeben
- `true` (Standard): Alias bekanntgeben, wenn er gültig ist und vom Namen mit der Seriennummer abweicht
- `false`: Nur den werkseitigen Seriennummerneintrag bekanntgeben

#### [runtime] {#runtime}

**service_supervisor**: ForgeU1-Dienste nach einem Absturz neu starten
- `true` (Standard): Firmware Config und weitere unterstützte Dienste unter `fake-service` ausführen
- `false`: Dienste direkt starten

#### [monitoring] {#monitoring}

**klipper_exporter**: Prometheus-Exporter für Klipper-Messwerte aktivieren
- `:9101`: Messwerte unter `http://<printer-ip>:9101/metrics` bereitstellen
- Benutzerdefiniertes Format: `[host]:port` (z. B. `127.0.0.1:9101`, `:8080`)
- Nicht gesetzt (Standard): Klipper-Exporter deaktiviert

Die Anbindung an Grafana, Home Assistant oder DataDog findest du unter [Überwachung](monitoring.md).

#### [spoolman] {#spoolman}

Wird in Firmware Config unter **Einstellungen → Integrationen** verwaltet. Zu den optionalen Schlüsseln gehören `duplicate_uid_guard`, `extended_colors`, `log_spool_drops`, `cache_reconcile`, `keep_tag_subtype` und `fluidd_assign`. Einzelheiten findest du unter [Spoolman-Integration](spoolman.md).

### Beispielkonfiguration {#example-configuration}

```ini
[web]
# Web interface frontend: fluidd, mainsail
frontend: fluidd
# Enable access at http://<printer-ip>/firmware-config/: true, false
firmware_config: true
# Enable access at http://<printer-ip>/screen/: true, false
remote_screen: false
# Refuse Firmware Config changes that would stop a print while one is active: true, false
# protect_active_print: true
# Allow restoring an extended config backup in Firmware Config: true, false
# config_restore: true

[camera]
# Internal (Case) camera options: paxx12, snapmaker, none
internal: paxx12
# Internal (Case) camera resolution/framerate preset, resolution is always 1080p: 1080p30, 1080p25, 1080p15, 1080p5
# internal_resolution: 1080p25
# External (USB) camera options: paxx12, none
usb: none
# External (USB) camera resolution/framerate preset: 1080p30, 1080p25, 1080p5, 720p30, 720p25, 720p5, 360p30, 360p25, 360p5
# usb_resolution: 1080p25
# Enable RTSP streaming server: true, false
rtsp: false

[components]
# Filament tag detection system: external, snapmaker, openrfid, openrfid-generic
rfid: snapmaker

[remote_access]
# Enable SSH access: true, pubkey_only, false
ssh: false
# VPN provider for remote access: none, tailscale
# Must SSH and run "tailscale up" to complete login flow
vpn: none
# Cloud: none, octoeverywhere
# - none - No cloud services enabled.
# - octoeverywhere - OctoEverywhere.com remote access
cloud: none

[monitoring]
# Enable Klipper Prometheus exporter on specified address
# klipper_exporter: :9101
```

### Angepasste Einstellungen erkennen {#identifying-customized-settings}

Wenn du eine Konfigurationsdatei änderst, legt das System daneben automatisch eine Datei `.default` mit den ursprünglichen Standardwerten an. Wenn du etwa `extended2.cfg` anpasst, findest du `extended2.cfg.default` im selben Verzeichnis.

So kannst du:
- Sehen, welche Dateien du angepasst hast
- Deine Änderungen mit den Standardwerten vergleichen
- Bei Bedarf die Standardwerte wiederherstellen

Die Dateien `.default` werden bei jedem Start auf die aktuellen Firmware-Standardwerte gebracht.

## Wichtige Hinweise {#important-notes}

- Starte den Drucker nach Änderungen an `extended2.cfg` neu, damit sie wirksam werden
- Die Datei verwendet das INI-Format mit Abschnitten wie `[camera]` und `[web]`
- Zeilen, die mit `#` beginnen, sind Kommentare und werden ignoriert
- Wenn eine Zeile in `extended2.cfg` nicht gelesen werden kann, verwenden die Dienste ihre Standardwerte, bis der Fehler behoben ist
- Für die interne Kamera kann jeweils nur ein Kameradienst aktiv sein
- Es kann jeweils nur eine Weboberfläche aktiv sein
- Viele Einstellungen in Firmware Config ändern `extended2.cfg`. Einige Optionen
  verwalten zusätzlich Dateien in `extended/klipper/` oder `extended/moonraker/`

## Wiederherstellung und Zurücksetzen {#recovery--reset}

### Standardkonfiguration wiederherstellen {#reset-to-default-configuration}

Um die erweiterte Standardkonfiguration wiederherzustellen, lösche den Ordner `extended` im Reiter „Configuration“ von Fluidd oder Mainsail oder benenne ihn um. Starte dann den Drucker neu.

### Passwort wiederherstellen {#password-recovery}

Falls du bei aktivierter Anmelde- oder Passwortpflicht (nur Fluidd) dein Moonraker-Administratorpasswort vergisst:

1. Lege auf einem USB-Stick eine leere Datei namens `extended-recover.txt` an
2. Stecke den USB-Stick in den Drucker
3. Starte den Drucker neu
4. Die erweiterte Konfiguration samt Authentifizierungseinstellungen wird gesichert und zurückgesetzt
5. Ziehe den USB-Stick ab
6. Aktiviere die Anmelde- oder Passwortpflicht (nur Fluidd) in Firmware Config erneut, um ein neues Administratorpasswort zu erzeugen

**Wichtig:** Das Verfahren mit `extended-recover.txt` setzt die gesamte erweiterte Konfiguration zurück. Auch deine anderen Einstellungen (Kamera, VPN usw.) werden auf Standardwerte zurückgesetzt.

### Fehlerhafte Konfiguration wiederherstellen {#recovery-from-configuration-issues}

Wenn eine ungültige Konfiguration Moonraker beeinträchtigt und der Drucker sich nicht mit dem WLAN verbindet:

1. Lege auf einem USB-Stick eine leere Datei namens `extended-recover.txt` an
2. Stecke den USB-Stick in den Drucker
3. Starte den Drucker neu
4. Die erweiterte Konfiguration wird unter `extended.backup.N` gesichert und auf Standardwerte zurückgesetzt
5. Ziehe den USB-Stick ab. Die Wiederherstellungsdatei wird automatisch gelöscht

Wenn Windows Erweiterungen bekannter Dateitypen ausblendet, kann die Datei als `extended-recover.txt.txt` gespeichert werden. Beide Namen werden erkannt.

Der Drucker muss `extended-recover.txt` und `full-recover.txt` löschen können. Ist der USB-Stick schreibgeschützt, wird die Wiederherstellung übersprungen, weil sie sonst bei jedem Start erneut ausgeführt würde.

**Wichtig:** Sowohl `extended-recover.txt` als auch `full-recover.txt` setzen `[remote_access]` `ssh` auf `false` zurück. Wenn sich die Ersteinrichtung nicht abschließen lässt, bleibt SSH gesperrt, sofern du nicht auch `enable-ssh.txt` auf dem USB-Stick ablegst (siehe [SSH per USB erneut aktivieren](#re-enabling-ssh-via-usb)).

### Vollständige Wiederherstellung {#full-recovery}

Wenn das Zurücksetzen der erweiterten Konfiguration nicht ausreicht, etwa weil eine dauerhaft gespeicherte Änderung oder ein `/oem/.debug`-Schalter den fehlerhaften Zustand über Neustarts hinweg erhält, verwende die vollständige Wiederherstellung. Sie setzt die erweiterte Konfiguration zurück, entfernt zusätzlich `/oem/.printer_data` und `/oem/.debug` und startet neu. Beim nächsten Start werden das Overlay (`S01aoverlayfs`) und die Druckerdaten (`S48setup-lava-env`) aus den Standardwerten neu aufgebaut.

1. Lege auf einem USB-Stick eine leere Datei namens `full-recover.txt` an
   (`full-recover.txt.txt` wird ebenfalls erkannt)
2. Stecke den USB-Stick in den Drucker
3. Starte den Drucker neu
4. Der Drucker entfernt die Wiederherstellungsdatei, löscht die Schalter für Persistenz und Fehlersuche,
   markiert die erweiterte Konfiguration zum Zurücksetzen und startet neu
5. Ziehe den USB-Stick ab

**Wichtig:** Die vollständige Wiederherstellung setzt die gesamte erweiterte Konfiguration zurück (einschließlich `[remote_access]` `ssh` auf `false`) und löscht dauerhaft gespeicherte Änderungen und Druckerdaten. Verwende sie nur, wenn das normale Zurücksetzen mit `extended-recover.txt` das Problem nicht löst.

### SSH per USB erneut aktivieren {#re-enabling-ssh-via-usb}

Sowohl `extended-recover.txt` als auch `full-recover.txt` setzen `[remote_access]` `ssh` in `extended2.cfg` auf `false` zurück. Dadurch bleibt SSH gesperrt, wenn sich die Ersteinrichtung nicht abschließen lässt. So aktivierst du SSH beim Start ohne Touchscreen oder Weboberfläche:

1. Lege auf einem FAT32-USB-Stick eine leere Datei namens `enable-ssh.txt` an
   (Unter Windows mit ausgeblendeten Dateierweiterungen wird auch `enable-ssh.txt.txt` erkannt)
2. Stecke den USB-Stick in den Drucker
3. Starte den Drucker neu
4. Beim Start setzt `S49extended-config` den Eintrag `[remote_access]` `ssh` auf `true` in
   `extended2.cfg`, schreibt das Ergebnis und die aktuellen IPv4-Adressen nach `/mnt/udisk/enable-ssh-log.txt` und löscht die Auslösedatei nur, wenn die Änderung gelingt und `[remote_access]` `ssh` beim erneuten Lesen `true` ergibt. Andernfalls bleibt `enable-ssh.txt` auf dem USB-Stick. Das Protokoll nennt den Fehler und schlägt `extended-recover.txt` vor.
5. Der Drucker wartet im Hintergrund bis zu 90 Sekunden auf eine Antwort von Dropbear und eine IPv4-Adresse. Im Protokoll zeigt `dropbear`, ob der Dienst antwortet, und `ssh_enable`, ob die Einstellung übernommen wurde. Warte 2 volle Minuten, bevor du den USB-Stick abziehst.

Du kannst `enable-ssh.txt` zusammen mit `extended-recover.txt` oder `full-recover.txt` auf demselben USB-Stick ablegen, um die Konfiguration zurückzusetzen und SSH nach der Wiederherstellung aktiviert zu lassen.

### Per SSH installierte Erweiterungen {#custom-extensions-installed-via-ssh}

Die obigen Wiederherstellungsverfahren setzen nur Änderungen an der unterstützten erweiterten Konfiguration zurück. Wenn du Erweiterungen von Drittanbietern oder Änderungen per SSH installierst, etwa [helixscreen](https://github.com/prestonbrown/helixscreen), werden Dateien außerhalb dieses Mechanismus geschrieben. Weder `extended-recover.txt` noch `full-recover.txt` macht solche Änderungen zuverlässig rückgängig. Sie können das System beschädigen und eine Wiederherstellung erheblich erschweren.

Installiere eigene Erweiterungen per SSH nur, wenn du die Risiken kennst und den Drucker wiederherstellen kannst. Wenn etwas schiefgeht, versuche die Wiederherstellung in dieser Reihenfolge:

1. `extended-recover.txt` setzt nur die erweiterte Konfiguration zurück
2. `full-recover.txt` löscht zusätzlich dauerhaft gespeicherte Änderungen, Druckerdaten und den Schalter für die
   Fehlersuche und startet neu
3. Flashe die Originalfirmware oder ForgeU1 neu (siehe [Installationsanleitung](install.md)), wenn
   keines der beiden Verfahren das Problem behebt

## Weiterführende Dokumentation {#related-documentation}

- [Kameraunterstützung](camera_support.md): Kamerafunktionen und WebRTC-Streaming
- [Eigene Konfigurationsdateien für Klipper und Moonraker einbinden](klipper_includes.md): Eigene Konfigurationsdateien hinzufügen
- [Klipper-Druck-Hooks](klipper_hooks.md): Über Hook-Makros auf Druckereignisse reagieren
- [Dauerhafte Datenspeicherung](data_persistence.md): Dauerhafte Speicherung verstehen
- [Fernzugriff per VPN](vpn.md): Sicherer Fernzugriff über Tailscale
- [Panda-Breath-Bauraumheizung](panda_breath.md): Anbindung von BIQU Panda Breath an Klipper
