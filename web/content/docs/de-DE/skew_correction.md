---
title: "Schiefstellung korrigieren"
---

# Schiefstellung korrigieren {#skew-correction}

Der Klipper-Build des U1 enthält das Klipper-Modul `skew_correction` (`klippy/extras/skew_correction.py` in [Snapmaker/u1-klipper](https://github.com/Snapmaker/u1-klipper)). Mit der erweiterten Firmware kannst du es über `extended/klipper/` aktivieren und zu Beginn jedes Drucks mit einem [Druck-Hook](klipper_hooks.md) laden.

## Vermessen {#measure}

Erstelle `extended/klipper/skew_correction.cfg` mit genau dieser Zeile und starte Klipper neu:

```cfg
[skew_correction]
```

Dadurch wird das Modul ohne Korrektur geladen und stellt die Befehle zur Schiefstellung bereit. Drucke ein Kalibrierquadrat und miss die Diagonalen `AC` und `BD` sowie die Seite `AD` mit einem Messschieber, wie in der Klipper-[Anleitung zur Schiefstellungskorrektur](https://www.klipper3d.org/Skew_Correction.html) beschrieben. Führe anschließend diesen Befehl mit deinen Werten in mm in der Konsole aus:

```
CALC_MEASURED_SKEW AC=141.6 BD=141.1 AD=100.0
```

Der Befehl zeigt die Schiefstellung in Bogenmaß und Grad an und ändert keine Einstellungen.

## Einrichtung {#configure}

Ergänze in derselben Datei ein Profil mit dem Bogenmaß in `xy_skew` und die Hooks:

```cfg
[skew_correction]

[skew_correction u1]
xy_skew: 0.003537
xz_skew: 0
yz_skew: 0

[gcode_macro _PRINT_START_SKEW]
gcode:
    SKEW_PROFILE LOAD=u1

[gcode_macro _PRINT_END_SKEW]
gcode:
    SET_SKEW CLEAR=1

[gcode_macro _CANCEL_PRINT_SKEW]
gcode:
    SET_SKEW CLEAR=1
```

Starte Klipper neu. Die Korrektur ist ab dem Ende von `PRINT_START` bis zum Beginn von `PRINT_END` oder `CANCEL_PRINT` aktiv. Führe zur Prüfung während eines Drucks `GET_CURRENT_SKEW` aus.

## Hinweise {#notes}

- Verwende im Hook `SKEW_PROFILE LOAD` und vermeide `SET_SKEW XY=...`. Im U1-Modul setzt `SET_SKEW XY=...` die Position `gcode_move` nicht zurück. Dadurch kann die nächste Bewegung, die nicht sowohl `X` als auch `Y` angibt, den Druckkopf in X verschieben. `SKEW_PROFILE LOAD` und `SET_SKEW CLEAR=1` setzen die Position zurück
- Beim Werkzeugwechsel in `extruder.py` bewegt sich der Druckkopf mit `toolhead.manual_move`. Das umgeht die Transformationen von `gcode_move`, daher werden diese Bewegungen nicht korrigiert
- Bei einem Druckfehler führt `[virtual_sdcard]` den Befehl `CANCEL_PRINT` aus (`on_error_gcode` in `fluidd.cfg`), sodass der Abbruch-Hook die Korrektur löscht. Bei einer Druckpause bleibt sie erhalten
- Entferne zum erneuten Vermessen das Makro `_PRINT_START_SKEW`, starte Klipper neu und drucke das Quadrat

## Siehe auch {#see-also}

- [Eigene Konfigurationsdateien für Klipper und Moonraker einbinden](klipper_includes.md)
- [Klipper-Druck-Hooks](klipper_hooks.md)
