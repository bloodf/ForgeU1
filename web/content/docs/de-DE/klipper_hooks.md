---
title: "Klipper-Druck-Hooks"
---

# Klipper-Druck-Hooks {#klipper-print-hooks}

ForgeU1 passt `fluidd.cfg` an und ergänzt Hooks für `PRINT_START`, `PRINT_END` und `CANCEL_PRINT`. Funktionen und eigene Makros können damit auf Druckereignisse reagieren, ohne Originalmakros zu ändern.

## Funktionsweise {#how-it-works}

Am Ende von `PRINT_START` sowie in `PRINT_END` und `CANCEL_PRINT` ruft das gepatchte Makro `RUN_PRINT_HOOKS` auf (bereitgestellt von `klippy/extras/print_hooks.py`), wenn `print_hooks` geladen ist. Jeder passende `gcode_macro` läuft isoliert. Bei einem Fehler protokolliert der Hook den Fehler und gibt eine Meldung in der Konsole aus. Nachfolgende Hooks, `TURN_OFF_HEATERS` und `CANCEL_PRINT_BASE` laufen weiter.

| Ereignis | Hook-Präfix | Aufruf |
|---|---|---|
| `PRINT_START` | `_PRINT_START_` | **Nach** dem Original |
| `PRINT_END` | `_PRINT_END_` | **Vor** dem Original |
| `CANCEL_PRINT` | `_CANCEL_PRINT_` | **Nach** `CANCEL_PRINT_BASE`, `M400` und `TURN_OFF_HEATERS` |

`_PRINT_END_` läuft vor dem Parken und Abschalten der Heizungen, damit Aufräum-Hooks vor dem Abschalten fertig werden können. `_CANCEL_PRINT_` läuft nach `CANCEL_PRINT_BASE`, `M400` und `TURN_OFF_HEATERS`, damit die Heizungen bei Ausführung der Abbruch-Hooks schon aus sind.

Schalte die Funktion in Firmware Config unter **Anpassungen → Klipper-Hooks für Druckereignisse** ein oder aus (`[print_hooks] enabled` in `extended/klipper/01_print_hooks.cfg`).

## Hook registrieren {#registering-a-hook}

Erstelle einen `gcode_macro` mit passendem Präfix in einer von Klipper geladenen Datei vom Typ `.cfg`. Empfohlener Speicherort ist `extended/klipper/`.

```cfg
[gcode_macro _PRINT_START_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print started"

[gcode_macro _PRINT_END_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print ended"

[gcode_macro _CANCEL_PRINT_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print cancelled"
```

Bestehende Makros müssen nicht geändert werden. Klipper ermittelt Hooks zur Laufzeit aus der aktiven Konfiguration.

## Reihenfolge der Hooks {#hook-ordering}

Klipper ermittelt Hooks über `printer.lookup_objects('gcode_macro')` und führt sie alphabetisch nach Makronamen sortiert aus. Wenn die Reihenfolge wichtig ist, verwende ein numerisches Präfix im Makronamen, etwa `_PRINT_END_10_SPOOLMAN` oder `_PRINT_END_20_NOTIFY`.

## Parameter übergeben {#passing-parameters}

Hooks erhalten keine Parameter. Wenn ein Hook Werte aus dem Slicer braucht, etwa die Betttemperatur, lies sie aus `printer.configfile.settings` oder über eine gemeinsame Variable `gcode_macro`.

## Beispiel für die Bauraumbeleuchtung {#example-cavity-led}

Schalte die Bauraumbeleuchtung beim Druckstart ein und bei Druckende oder Abbruch aus.

```cfg
[gcode_macro _PRINT_START_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=1.0

[gcode_macro _PRINT_END_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0

[gcode_macro _CANCEL_PRINT_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0
```
