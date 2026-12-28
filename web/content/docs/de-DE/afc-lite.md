---
title: "AFC-Lite-Kompatibilitätsschicht"
---

# AFC-Lite-Kompatibilitätsschicht {#afc-lite-stub-implementation}

**EXPERIMENTELL:** Diese Funktion ist experimentell und kann jederzeit ohne Ankündigung entfallen.

## Übersicht {#overview}

Eine schmale Kompatibilitätsschicht bildet das [ArmoredTurtle AFC-Klipper-Add-On](https://github.com/ArmoredTurtle/AFC-Klipper-Add-On/) nach, damit die AFC-Ansichten in Fluidd und Mainsail erscheinen. Sie meldet den Status und steuert keine AFC-Hardware.

## Zweck {#why-this-exists}

Ermöglicht die Verwaltung der U1-Extruder über die Oberfläche von `Fluidd/Mainsail`.

## Funktionen {#what-it-provides}

**Statusanzeige:**

- AFC-kompatible Statusendpunkte für die Oberfläche von Fluidd und Mainsail
- Ordnet die vier U1-Extruder den AFC-Kanälen E0–E3 zu
- Zeigt Filamentdaten aus `print_task_config` an
- Fluidd-Dialog zum Druckstart mit Kanalauswahl pro Werkzeug. Moonraker meldet
  die Metadaten `filament_weights` und `filament_colors`. Lies die Metadaten von Dateien, die du vor dem Update hochgeladen hast, erneut ein.

**Makros:**

- `CHANGE_TOOL` ruft `AUTO_FEEDING` auf
- `LANE_UNLOAD` ruft `AUTO_FEEDING UNLOAD=1` auf
- `SET_COLOR` ruft `SET_PRINT_FILAMENT_CONFIG` auf
- `SET_MATERIAL` ruft `SET_PRINT_FILAMENT_CONFIG` auf
- `SET_MAP` ruft `SET_PRINT_EXTRUDER_MAP` auf

## Einschränkungen {#limitations}

**Nicht unterstützt:**

- Spoolman-Integration (für eine spätere Version geplant)
- Filamentverfolgung und Datenbanken
- Reservenachschub-Kanal konfigurieren
- Einen Extruder mehreren logischen Werkzeugen zuordnen
- AFC-Hardware (Hubs, Puffer, physische Geräte)

**Technische Einschränkungen:**

- Die Einstellungen in AFC.cfg gelten nicht für AFC-Lite
- Ändern sich Farbe, Material oder andere Daten von per RFID geladenem Filament über AFC, meldet die Firmware einen Fehler
- Das Gewicht ist fest auf 1000 g eingestellt und lässt sich nicht ändern
- Der Reservenachschub-Kanal lässt sich nicht ändern
- Alle Filamentvorgänge verwenden Snapmakers `AUTO_FEEDING` des U1
- Meldet nur den Status und steuert keine AFC-Hardware

## Aktivieren und deaktivieren {#enablingdisabling}

> **AFC Lite und das vollständige AFC-Klipper-Add-On können nicht gleichzeitig
> aktiv sein.** Wenn du das vollständige Add-on aktivierst, schaltet die Firmware AFC Lite zuerst aus.
> Solange das vollständige Add-on aktiv ist, lehnt die Firmware die Aktivierung von AFC Lite ab.
> Deaktiviere zuerst das vollständige Add-on.

Aktiviere die Funktion in den Einstellungen von Fluidd oder Mainsail unter **Integrationen > AFC Lite über Fluidd/Mainsail** oder von Hand:

```bash
ln -sf /usr/local/share/firmware-config/tweaks/klipper/afc.cfg \
       /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

Zum Deaktivieren:

```bash
rm /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

## Beispiele {#examples}

**Synchronisierung mit Snapmaker Orca:**

![AFC-Synchronisierung mit Snapmaker Orca](images/afc_snpamaker_orca.gif)

**Werkzeuge neu zuordnen:**

![AFC-Werkzeuge neu zuordnen](images/afc_tools.gif)

## Siehe auch {#see-also}

- [Spoolman-Integration](spoolman.md): Spulen automatisch finden, Tag-UIDs zuordnen und die aktive Spule über SpoolLink verfolgen
