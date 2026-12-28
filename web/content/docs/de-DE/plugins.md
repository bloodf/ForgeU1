---
title: "Begleit-Plugins und Werkzeuge"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Begleit-Plugins und Werkzeuge {#companion-plugins-and-tools}

Diese quelloffenen Plugins und Hardwarewerkzeuge sind für den Einsatz mit **ForgeU1** und dem Snapmaker U1 vorgesehen.

## OrcaSlicer-Plugins {#orcaslicer-plugins}

| Projekt | Zweck | Zusammenspiel mit ForgeU1 |
| --- | --- | --- |
| [U1 Control (`u1control`)](https://github.com/bloodf/u1control) | Plugin für OrcaSlicer 2.5+ zur Druckvorbereitung mit Druckkopfzuordnung, Live-Kamerabildern, RFID-Filamentprofilen, Spoolman-Synchronisierung, Dateiverwaltung und Firmware-Einstellungen | Liest `GET /firmware-config/api/capabilities` und verwendet die [Wave-7-APIs](u1_apis.md) (Authentifizierung per `X-Api-Key`, Bearer, Cookie oder `?token=`) |
| [Spooler](https://github.com/bloodf/spooler) | Spoolman-Bestandsverwaltung für OrcaSlicer mit automatisch synchronisierten Filamentprofilen und aktuellen Druckersteckplätzen | Arbeitet mit [SpoolLink](spoolman.md) zusammen, damit Slicer-Profile und eingelegte Spulen übereinstimmen |
| [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator) | Kalkuliert jede Druckplatte anhand von Spoolman-Filamentkosten, Energie, Arbeit, Gebühren und Staffelpreisen und erstellt Angebote | Liest Filamentkostendaten aus derselben Spoolman-Instanz wie ForgeU1 |
| [Embedder](https://github.com/bloodf/embedder) | Erstellt in OrcaSlicer 2.5+ Aussparungen für Magnete und NFC mit automatischen Druckpausen | Arbeitet mit Klipper `PAUSE`/`RESUME` und der sicheren Pause beim Druck pro Objekt in ForgeU1 zusammen |
| [Orca Organizer](https://github.com/bloodf/orca_organizer) | Ordnet Teile anhand ihrer tatsächlichen Geometrie auf der Druckplatte an, sodass konkave Formen ineinandergreifen | Läuft komplett im Slicer und ist mit ForgeU1-Druckaufträgen kompatibel |

## Ergänzende Hardware und Desktop-Programme {#companion-hardware-and-desktop-tools}

| Projekt | Zweck | Zusammenspiel mit ForgeU1 |
| --- | --- | --- |
| [Spoolancer](https://github.com/bloodf/spoolancer) | Quelloffene Filamentwaage auf ESP32-S3-Basis mit NFC, lokaler Bestandsverwaltung im Browser, optionaler Spoolman-Anbindung und druckbaren CAD-Dateien | Erfasst Restgewicht und Spulen-Tags ergänzend zu [OpenRFID](design/rfid.md#enabling-openrfid) und [Spoolman](spoolman.md) in ForgeU1 |
| [PeekForge](https://github.com/bloodf/peekforge) | macOS-Erweiterung für Quick Look für 3D-Druck- und CAD-Dateien (STL, mehrfarbige 3MF, STEP, IGES, GLB, OBJ) und Markdown | Zeigt exportierte U1-Druckplatten und Anleitungen aus dem Repository lokal unter macOS an |

## U1 Control mit ForgeU1 verwenden {#using-u1-control-with-forgeu1}

1. Installiere [U1 Control](https://github.com/bloodf/u1control) in OrcaSlicer 2.5+.
2. Stelle die Adresse deines Druckers ein (`http://<printer-ip>`).
3. Ist **Anmeldung verlangen** (`force_logins: true`) in [Firmware Config](firmware_config.md) aktiv, gib deinen Moonraker-API-Schlüssel (`X-Api-Key`) an oder melde dich an, damit die nginx-Authentifizierung für `/firmware-config/`, `/screen/` und `/webcam*/` erfolgreich ist.
4. `u1control` ruft `GET /firmware-config/api/capabilities` auf und erkennt damit `brand: "ForgeU1"`, die aktive Schichtversion, Kameras, die Touchscreen-Oberfläche, den reinen Anzeigemodus und die verfügbaren Endpunkte.

Die vollständige Endpunktreferenz findest du unter [ForgeU1-APIs und Schnittstellenverträge](u1_apis.md).
