---
title: "Druckkopf im laufenden Druck wechseln"
---

# Druckkopf im laufenden Druck wechseln {#switch-print-toolhead}

`SWITCH_PRINT_EXTRUDER` verlegt einen laufenden Druck von Hand auf einen anderen Druckkopf, zum Beispiel um einen Druck aus weißem PETG mit einer zweiten Spule weißem PETG zu beenden, bevor die erste leer ist.

```gcode
SWITCH_PRINT_EXTRUDER EXTRUDER=1
```

Sende den Befehl über die Konsole von Fluidd oder Mainsail, während gedruckt wird oder der Druck pausiert ist. Der Befehl:

1. Pausiert den Druck, falls er läuft. Die Pause parkt den Druckkopf wie eine normale Pause.
2. Gibt dem neuen Druckkopf die Temperatur des alten und schaltet den alten aus.
3. Ordnet für den Rest des Drucks jede Farbe, die der alte Druckkopf gedruckt hat, dem neuen zu.
4. Setzt den Druck so fort wie das Auto-Refill der Stock-Firmware nach leerem Filament: Er wechselt den Druckkopf, lädt und spült das Filament, wischt die Düse ab und druckt weiter.

Er verwendet dieselben Schritte wie das Auto-Refill der Stock-Firmware (`INNER_AUTO_REPLENISH_FILAMENT`), wobei der Druckkopf vorgegeben wird, statt ihn nach Filament und Farbe auszuwählen.

## Parameter {#parameters}

| Parameter | Beschreibung |
|-----------|-------------|
| `EXTRUDER` | Der Druckkopf, mit dem weitergedruckt wird, `0` bis `3` (T1 bis T4 auf dem Bildschirm) |
| `FORCE` | `1` erlaubt einen Druckkopf mit anderem oder nicht festgelegtem Filamenttyp oder -untertyp. Der neue Druckkopf erhält trotzdem die Temperatur des alten |

## Wann der Befehl ablehnt {#when-it-refuses}

Der Befehl ändert nichts und meldet einen Fehler, wenn:

- kein Druck läuft oder der Druck gerade endet
- Filament geladen oder entladen wird
- der Druckkopf der bereits druckende ist
- der Druckkopf einen anderen Düsendurchmesser oder Düsentyp hat
- der Druckkopf kein Filament hat oder sein Filament nicht geladen ist
- der Filamenttyp oder -untertyp abweicht oder nicht festgelegt ist und `FORCE=1` nicht angegeben ist
- er aus einer G-Code-Datei statt über die Konsole gesendet wird
- der Druck nicht pausiert, zum Beispiel innerhalb eines ausgeschlossenen Objekts
