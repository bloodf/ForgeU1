---
title: "Eigene Konfigurationsdateien für Klipper und Moonraker einbinden"
---

# Eigene Konfigurationsdateien für Klipper und Moonraker einbinden {#klipper-and-moonraker-custom-includes}


Füge eigene Konfigurationsdateien für Klipper und Moonraker über die Weboberfläche von Fluidd oder Mainsail hinzu.

Konfigurationsdateien werden automatisch aus diesen Verzeichnissen eingebunden:
- Klipper: `extended/klipper/*.cfg`
- Moonraker: `extended/moonraker/*.cfg`

## Verwendung {#usage}

1. Öffne Fluidd oder Mainsail (`http://<printer-ip>`)
2. Öffne den Reiter **Configuration**
3. Öffne den Ordner **extended/klipper/** oder **extended/moonraker/**
4. Erstelle Dateien vom Typ `.cfg` mit deiner Konfiguration
5. Starte nach Änderungen den jeweiligen Dienst neu

### Beispiel für ein eigenes Klipper-Makro {#example-custom-klipper-macro}

Erstelle `extended/klipper/custom-macros.cfg`:

```cfg
[gcode_macro CUSTOM_MACRO]
gcode:
    G28
    G1 Z10 F600
```

Beispiele für Kamerakonfigurationen findest du unter [Kameraunterstützung](camera_support.md#configuration).

## Wichtige Hinweise {#important-notes}

- Alle Dateien vom Typ `.cfg` in `extended/klipper/` und `extended/moonraker/` werden automatisch eingebunden
- Konfigurationsdateien bleiben nach Neustarts erhalten
- Ändere oder entferne die Platzhalterdateien `00_keep.cfg` nicht
- Eine ungültige Konfiguration verhindert den Start von Klipper oder Moonraker
- Prüfe Änderungen vor dem Drucken sorgfältig

## Konfiguration wiederherstellen {#configuration-recovery}

Wenn eine ungültige Konfiguration Moonraker beeinträchtigt und der Drucker sich nicht mit dem WLAN verbindet, folge der Anleitung unter [Firmwarekonfiguration – Wiederherstellung und Zurücksetzen](firmware_config.md#recovery--reset).

## Siehe auch {#see-also}

- [Klipper-Druck-Hooks](klipper_hooks.md): Reagiere in deinen eingebundenen Dateien auf die Ereignisse `PRINT_START`, `PRINT_END` und `CANCEL_PRINT`
