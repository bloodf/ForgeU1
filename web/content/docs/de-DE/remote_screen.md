---
title: "Bildschirmfernzugriff"
---

# Bildschirmfernzugriff {#remote-screen-access}


Zeige den Touchscreen deines Druckers in einem beliebigen Webbrowser an und bediene ihn aus der Ferne.

## Funktionen {#features}

- Spiegelt den gesamten Bildschirm und unterstützt Berührungseingaben
- Funktioniert im Browser auf Rechner, Tablet und Smartphone
- Übernimmt die Authentifizierung von Fluidd und Mainsail
- Unterstützt Progressive Web Apps (PWA)

## Zugriff {#access}

Nach dem Aktivieren erreichbar unter `http://<printer-ip>/screen/`

## Bildschirmfernzugriff aktivieren {#enabling-remote-screen}

Der Bildschirmfernzugriff ist standardmäßig deaktiviert.

### Über die Weboberfläche von Firmware Config (empfohlen) {#using-firmware-config-web-ui-preferred}

Öffne [Firmware Config](firmware_config.md), wechsle zum Bereich „Web“ und aktiviere den Bildschirmfernzugriff.

### Manuelle Einrichtung (erweitert) {#manual-setup-advanced}

**Schritt 1:** Bearbeite `/home/lava/printer_data/config/extended/extended2.cfg` und setze `remote_screen` auf `true`:
```ini
[web]
remote_screen: true
```

**Schritt 2:** Bearbeite `/home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg` und setze `enabled` auf `true`:
```ini
[webcam gui]
enabled: true
```

**Schritt 3:** Starte den Drucker neu, um die Änderungen zu übernehmen.

**Bearbeiten über Fluidd oder Mainsail:**
1. Aktiviere den **erweiterten Modus** in den Druckereinstellungen.
2. Öffne den Reiter „Konfiguration“ in Fluidd oder Mainsail.
3. Bearbeite die Konfigurationsdateien.
4. Speichere die Dateien und starte den Drucker neu.

**Bearbeiten über SSH:**
```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
vi /home/lava/printer_data/config/extended/moonraker/04_remote_screen.cfg
```

## Fehlerbehebung {#troubleshooting}

**Der Fernzugriff ist nicht erreichbar:**
- Prüfe, ob der Bildschirmfernzugriff in beiden Konfigurationsdateien aktiviert ist.
- Starte den Drucker nach dem Aktivieren neu.
- Prüfe, ob die Weboberflächen von Fluidd oder Mainsail normal funktionieren.

**Das Bildschirmbild scheint eingefroren:**
- Lade die Browserseite neu.
- Prüfe, ob der Touchscreen am Drucker reagiert.
- Starte den Dienst neu: erst `ssh lava@<printer-ip>`, dann `sudo /etc/init.d/S99fb-http restart`.

## Nur anzeigen {#view-only-mode}

Wechsle in [Firmware Config](firmware_config.md) unter **Web** bei **Modus für den Bildschirmfernzugriff** zwischen `Control (Touch Enabled)` und `View Only (Touch Blocked)`. Die Einstellung bleibt in `[web] remote_screen_view_only` in `extended2.cfg` gespeichert und steuert `/run/remote-screen-view-only`:

- `GET /screen/mode` liefert nach der Authentifizierung `{"view_only":true}` oder `{"view_only":false}`.
- Im reinen Anzeigemodus liefert `/screen/touch` den Wert `403`. `/screen/snapshot` und `/screen/stream` liefern weiterhin Bildschirmbilder.

## Technische Details {#technical-details}

Der Bildschirmfernzugriff nutzt einen schlanken Python-HTTP-Server (`fb-http.py`), der Momentaufnahmen des Framebuffers erstellt und Berührungseingaben verarbeitet. nginx stellt ihn bereit. Einzelheiten zur Implementierung stehen in der [README des Overlays](../overlays/firmware-extended/61-app-remote-screen/README.md).
