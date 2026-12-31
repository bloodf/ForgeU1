---
title: "Klipper-Anpassungen"
---

# Klipper-Anpassungen {#klipper-tweaks}

Erweiterte experimentelle Anpassungen an der Klipper-Konfiguration und den Druckerfunktionen. Stelle sie in der Weboberfläche [Firmwarekonfiguration](firmware_config.md) ein. **Heizbetttyp** liegt unter **Einstellungen → Snapmaker-Komponenten**. **Sicher pausieren beim Druck pro Objekt** und **Objektverarbeitung für adaptives Bettnetz** findest du unter **Einstellungen → Druckeinstellungen**. Die übrigen Optionen auf dieser Seite liegen unter **Einstellungen → Anpassungen**. Einstellungen, die Klipper neu starten, sind während eines aktiven Drucks gesperrt.

> **Warnung**: Diese experimentellen Funktionen können grundlegende Druckereinstellungen ändern. Verwende sie mit Vorsicht und beobachte den Drucker nach dem Aktivieren genau.

## Hauptplatinen mit dem Chip `gd32h757` {#mainboards-with-the-gd32h757-chip}

Manche Drucker haben eine Hauptplatine mit dem Chip `gd32h757`. Sie laden `printer_v2.cfg` statt `printer.cfg` und steuern die X-, Y- und Z-Motoren ohne TMC-Treiber. Suche zur Prüfung im Systemprotokoll nach `Main MCU model:`.

Auf diesen Platinen sind **TMC AutoTune**, **Reduzierter TMC-Motorstrom**, **Stärkere Treiberkühlung** und **Höchstgeschwindigkeit** ausgeblendet, weil sie für die TMC-Hauptplatine vorgesehen sind. Das vollständige AFC-Klipper-Add-On ist ebenfalls ausgeblendet. Andere Einstellungen und eigene Dateien unter `extended/klipper/` funktionieren wie gewohnt.

Dateien in `extended/klipper/` dürfen `[tmc2240 stepper_x]`, `[tmc2240 stepper_y]` oder `[tmc2209 stepper_z]` nicht verwenden, sonst startet Klipper nicht. Lösche dort noch vorhandene Dateien `tmc_autotune.cfg`, `tmc_current.cfg` oder `10_max_speed.cfg`.

Einzelheiten stehen unter [Druckerversionen](design/printer_versions.md).

## TMC AutoTune {#tmc-autotune}

Passt die SpreadCycle-Chopper- und Verzögerungsregister der TMC2240-Schrittmotortreiber für X und Y an.

Die Originalfirmware `2.2.0` betreibt die TMC2240-Treiber für X und Y im SpreadCycle-Modus (Schwellenwerte für StealthChop und CoolStep sind deaktiviert) und setzt nach der Referenzfahrt `TOFF=5`, `TBL=1`, `HSTRT=7`, `HEND=8`, `TPFD=2` und `SLOPE_CONTROL=2` über `SET_TMC_FIELDS`. Weil die Register für StealthChop (`driver_PWM_*`) und CoolStep (`driver_SE*`) im werkseitigen SpreadCycle-Modus wirkungslos sind, lässt `tmc_autotune.cfg` sie weg und behält nur die aktiven SpreadCycle-Parameter (`driver_TOFF`, `driver_HSTRT`, `driver_HEND: 9`, `driver_TBL`, `driver_TPFD`, `driver_MULTISTEP_FILT`, `driver_IHOLDDELAY` und `driver_IRUNDELAY`).

**Auswirkungen:**
- Erhöht `driver_HEND` von werkseitig `8` auf `9` für `stepper_x` und `stepper_y`. Das Makro `SET_TMC_FIELDS` übernimmt die Einstellung nach der Referenzfahrt
- Setzt `driver_MULTISTEP_FILT: True`, `driver_IHOLDDELAY: 12` und `driver_IRUNDELAY: 0`
- Behält die werkseitigen Werte für `driver_TOFF: 5`, `driver_HSTRT: 7`, `driver_TBL: 1` und `driver_TPFD: 2` bei

**Risiken:**
- Kann Motorresonanzen verändern oder die Motoren stärker erwärmen
- Kann unter hoher Last das Drehmoment verringern oder Schrittverluste verursachen
- Ändert grundlegende Treiberparameter und überschreibt damit Werkseinstellungen

**Empfehlung:**
- Kalibriere nach dem Aktivieren oder Deaktivieren die Schwingungskompensation (Input Shaper / `SHAPER_CALIBRATE`) erneut
- Beobachte beim ersten Einsatz die Motortemperaturen
- Teste vor dem produktiven Einsatz mit einfachen Drucken
- Deaktiviere die Einstellung bei Problemen wieder

**Konfiguration:** Öffne in Firmware Config **Einstellungen → Anpassungen → TMC AutoTune**. Während eines aktiven Drucks ist die Einstellung gesperrt.

## Stärkere Treiberkühlung {#driver-fan-boost}

**Einstellungen → Anpassungen → Stärkere Treiberkühlung** ist standardmäßig aus. Auf Hauptplatinen mit TMC2240 kann die Temperatur der X- und Y-Treiber damit die Netzteillüfterdrehzahl erhöhen. Der heißere Treiber legt bei 55 °C eine Mindestdrehzahl von 40 % fest, die bis 75 °C auf 100 % steigt. Unterhalb von 52 °C oder wenn beide Treibertemperaturen fehlen, entfällt diese Mindestdrehzahl. Die werkseitige Düsensteuerung kann weiterhin eine höhere Drehzahl anfordern.

Führe `DRIVER_FAN_STATUS` in der Klipper-Konsole aus, um beide Temperaturen, die Anhebung und die Netzteillüfterdrehzahl anzuzeigen. Bei heißen Treibern kann der Lüfter lauter laufen.

## Reduzierter TMC-Motorstrom {#tmc-reduced-current}

Senkt den Betriebsstrom der Schrittmotoren für X und Y von 1,2 A auf 1,0 A.

**Auswirkungen:**
- Senkt den Motorstrom für X und Y auf 1,0 A
- Verringert die Wärmeentwicklung der Motoren
- Macht den Motorbetrieb leiser

**Risiken:**
- Kann bei hoher Last oder schnellen Bewegungen Schrittverluste verursachen
- Kann bei anspruchsvollen Drucken zu Schichtversatz führen
- Kann bei hoher Beschleunigung die Positioniergenauigkeit verringern

**Empfehlung:**
- Kalibriere nach dem Aktivieren oder Deaktivieren die Schwingungskompensation (Input Shaper / `SHAPER_CALIBRATE`) erneut
- Prüfe nach der Aktivierung die Druckqualität
- Achte auf Schichtversatz oder Positionierungsprobleme
- Deaktiviere die Einstellung bei Bewegungsproblemen

**Konfiguration:** Öffne in Firmware Config **Einstellungen → Anpassungen → Reduzierter TMC-Motorstrom**. Während eines aktiven Drucks ist die Einstellung gesperrt.

## Höchstgeschwindigkeit {#max-speed}

Hebt die Grenzwerte für XY-Bewegungen an und beschleunigt Werkzeugwechsel. Es ändern sich nur die Bewegungseinstellungen. Die Register der Schrittmotortreiber und damit die sensorlose Referenzfahrt bleiben unverändert.

Beide Stufen überschreiten die von Snapmaker vorgesehenen Bewegungsgrenzen. Die Spalte `Stock` zeigt die vorgesehene Konfiguration. Jeder Wert rechts davon liegt außerhalb der Gerätespezifikation. Die Community hat diese Werte getestet, eine Freigabe des Herstellers liegt nicht vor. Die höhere Geschwindigkeit erhöht den Verschleiß.

Die Werte stammen von [@JNP-1](https://github.com/JNP-1/Snapmaker-U1-Config).

**Zwei Stufen:**

| | Original | Ausgewogen | Aggressiv |
|---|---|---|---|
| Maximale XY-Geschwindigkeit | 500 mm/s | 600 mm/s | 750 mm/s |
| Maximale Beschleunigung | 20000 mm/s² | 22000 mm/s² | 25000 mm/s² |
| Geschwindigkeit beim Werkzeugwechsel | 400 mm/s | 550 mm/s | 700 mm/s |
| Langsame Einfahrt ins Dock | 60 mm/s | 40 mm/s | 60 mm/s |
| Geschwindigkeit beim Aufnehmen aus dem Dock | 10 mm/s | 30 mm/s | 50 mm/s |
| Beschleunigung beim Werkzeugwechsel | 5000 mm/s² | 12000 mm/s² | 25000 mm/s² |

**Wahl der Stufe:** Beginne mit `Balanced` und wechsle erst zu `Aggressive`, wenn die Werkzeugwechsel zuverlässig funktionieren. Die Einfahrtgeschwindigkeit von `Balanced` liegt bewusst unter dem Originalwert. Die Strecke ist kurz, eine etwas langsamere Dockanfahrt ist hier vorgesehen.

**Voraussetzungen:**
- Die Dockpositionen sind richtig kalibriert
- Die Riemenspannung stimmt
- Der Input Shaper ist für deinen Drucker kalibriert (führe `SHAPER_CALIBRATE` aus)
- Werkzeugwechsel funktionieren mit der Originalkonfiguration bereits zuverlässig

**Risiken:**
- Schnellerer Verschleiß durch Betrieb oberhalb der vorgesehenen Grenzwerte
- Kollisionen mit Werkzeugdocks bei falschen Dockpositionen
- Schichtversatz und Schrittverluste unter hoher Last
- Höhere Temperaturen an Treibern und Motoren
- Ringing und andere Druckfehler ohne kalibrierten Input Shaper

**Empfehlung:**
- Kalibriere den Drucker vor der Aktivierung vollständig
- Beginne mit `Balanced` und einem kleinen Testdruck. Beobachte die ersten Werkzeugwechsel
- Deaktiviere die Einstellung bei Problemen mit der Dockausrichtung oder bei Schichtversatz

**Hinweis:** Diese Anpassung lässt sich nicht mit [Reduzierter TMC-Motorstrom](#tmc-reduced-current) kombinieren. Der Betrieb der X/Y-Motoren mit 1,0 A bei diesen höheren Grenzwerten ist ungetestet. Firmware Config lehnt die Kombination ab und nennt die Einstellung, die zuerst deaktiviert werden muss. [TMC AutoTune](#tmc-autotune) lässt sich zusammen mit „Höchstgeschwindigkeit“ nutzen. Beide ändern inzwischen unterschiedliche Einstellungen.

**Konfiguration:** Diese Funktion lässt sich **nur** über Firmware Config einstellen. Die manuelle Konfiguration wird nicht unterstützt.

## Heizbetttyp {#heated-bed-type}

Wählt die Konfiguration für das eingebaute Heizbett. Standard ist `Stock`. Wähle `R3men Graphite Bed` nur, wenn dieses Bett eingebaut ist.

**Auswirkungen:**
- Übernimmt die R3men-Thermistordefinition und die Einstellungen der Bettheizung einschließlich einer Höchsttemperatur von 120 °C
- Setzt den Endanschlag und die maximale Position der Z-Achse auf 265 mm und begrenzt Parkbewegungen auf 260,5 mm
- Startet Klipper nach einer Änderung der Auswahl neu

**Hinweis zum Thermistor:** Das Originalbett und das R3men-Bett verwenden beide einen Standard-NTC-Thermistor mit 100 kΩ. Die R3men-Konfiguration nutzt einen anderen Beta-Wert (`4157.62`), damit die Temperaturmessung absichtlich abweicht. Das Bett wird dadurch wärmer als angezeigt. R3men hat diese Abweichung eingeführt, damit die Bettecken eher die Zieltemperatur erreichen, und veröffentlicht den Wert in seiner [Installationsanleitung](https://www.r3men.com/products/graphite-heated-bed-for-snapmaker-u1). Berechnet anhand der werkseitigen Sensortabelle:

| Angezeigt | Tatsächlich |
|-------|--------|
| 50 °C | 51,5 °C |
| 60 °C | 62,2 °C |
| 80 °C | 82,9 °C |
| 100 °C | 103,7 °C |
| 120 °C (Grenzwert) | 123,9 °C |

R3men gibt das Bett für bis zu 130 °C frei. Die Auswahl der R3men-Konfiguration ist optional. Sie wählt `sensor_type: R3men_bed`, wofür die R3men-Thermistordefinition nötig ist. Die R3men-Option ändert auch die oben beschriebenen Einstellungen von Heizung und Z-Achse.

So verzichtest du auf die Abweichung durch den Beta-Wert und behältst die übrigen R3men-Einstellungen:
1. Wähle `R3men Graphite Bed` in Firmware Config
2. Öffne `extended/klipper/r3men_bed.cfg` in Fluidd oder Mainsail
3. Ersetze `sensor_type: R3men_bed` durch `sensor_type: Generic 3950`
4. Speichere die Datei und starte Klipper neu

`Generic 3950` ist ein in Klipper integrierter Thermistortyp und benötigt keine eigene Definition. Firmware Config kann den Thermistor nicht separat auswählen. Wenn du `R3men Graphite Bed` erneut auswählst, wird die Datei überschrieben und `sensor_type: R3men_bed` wiederhergestellt. Wiederhole die Bearbeitung bei Bedarf.

**Risiken:**
- Wenn du die R3men-Konfiguration für ein anderes Bett auswählst, gelten für Heizung und Z-Achse Einstellungen für die falsche Hardware
- Falsche Heizungs- oder Z-Achsen-Einstellungen können zu unsicherem Heiz- oder Bewegungsverhalten führen

**Empfehlung:**
- Stelle die **Druckbare Höhe** in den Druckereinstellungen des Slicers auf 260,5 mm. Das R3men-Bett ist dicker und lässt weniger Z-Verfahrweg
- Prüfe vor der Auswahl, ob das R3men-Graphitheizbett eingebaut ist
- Beobachte den Drucker beim ersten Aufheizen des Betts und beim Verfahren der Z-Achse genau
- Wähle nach dem Wiedereinbau des Originalbetts vor dem Heizen oder der Referenzfahrt `Stock`. Bis dahin gelten weiterhin die Grenze von 120 °C, die Temperaturabweichung und die Z-Höhe von 265 mm

**Konfiguration:** Wähle das eingebaute Bett in Firmware Config unter **Einstellungen → Snapmaker-Komponenten → Heizbetttyp**. Bestätige die Warnung. Klipper startet neu, um die Auswahl zu übernehmen.

## Sicher pausieren beim Druck pro Objekt {#print-by-object-safe-pause}

Verhindert, dass der Druckkopf beim Pausieren oder Fortsetzen eines Drucks pro Objekt mit höheren, bereits fertigen Objekten kollidiert.

**Auswirkungen:**
- Setzt `INNER_PAUSE.max_printed_z` auf `0.0` zurück, und zwar in `PRINT_START`
- Erhöht `max_printed_z` in `SET_PRINT_STATS_INFO` immer dann, wenn das aktuelle Z über dem gespeicherten Wert liegt. So löschen Slicer, die `CURRENT_LAYER` pro Objekt zurücksetzen, die erfasste Höhe nicht
- Senkt das Bett beim Pausieren um den größeren der beiden Werte ab: die werkseitigen 5 mm oder den nötigen Abstand zu `max_printed_z` plus dem eingestellten Freiraum (standardmäßig `2.0` mm oder `5.0` mm). Die Absenkung ist auf `move_z_max_heigh` begrenzt
- Übergibt beim Fortsetzen `XY_FIRST=1` an `RESUME_BASE`, damit der Druckkopf sich horizontal über das aktuelle Objekt bewegt, bevor das Bett angehoben wird
- Wenn `Disabled` eingestellt ist, überspringt die Funktion sowohl den zusätzlichen Z-Abstand in `INNER_PAUSE` als auch `XY_FIRST=1` in `INNER_RESUME`. Das stellt das ursprüngliche Verhalten beim Pausieren und Fortsetzen wieder her

**Optionen:**
- `Enabled — 2 mm clearance` (Standard): Hält 2 mm Abstand zum höchsten gedruckten Objekt
- `Enabled — 5 mm clearance`: Hält 5 mm Abstand zum höchsten gedruckten Objekt
- `Disabled`: Verwendet die ursprüngliche Absenkung beim Pausieren und die diagonale Bewegung beim Fortsetzen

**Konfiguration:** Öffne in Firmware Config **Einstellungen → Druckeinstellungen → Sicher pausieren beim Druck pro Objekt**. Während eines aktiven Drucks ist die Einstellung gesperrt.

## Klipper-Hooks für Druckereignisse {#klipper-lifecycle-hooks}

Führt eigene `gcode_macro`-Hooks mit den Präfixen `_PRINT_START_`, `_PRINT_END_` und `_CANCEL_PRINT_` über die Klipper-Erweiterung `print_hooks` (`RUN_PRINT_HOOKS`) aus. Makrobeispiele findest du unter [Klipper-Druck-Hooks](klipper_hooks.md).

**Auswirkungen:**
- Führt passende Hooks alphabetisch nach Makronamen sortiert aus
- Behandelt Fehler für jeden Hook einzeln. Wenn ein Hook fehlschlägt, wird der Fehler protokolliert und in der Konsole angezeigt. Die übrigen Hooks und das aufrufende Makro laufen weiter
- Führt `_CANCEL_PRINT_`-Hooks nach `TURN_OFF_HEATERS` in `CANCEL_PRINT` aus, damit die Heizungen schon vor den Abbruch-Hooks abgeschaltet sind
- Sichert Hook-Aufrufe in `fluidd.cfg` mit `{% if 'print_hooks' in printer %}` ab, damit eine fehlende Konfiguration nie einen Fehler wegen eines unbekannten Befehls auslöst

**Optionen:**
- `Enabled (Error-Isolated)` (Standard): Setzt `enabled: True` in `extended/klipper/01_print_hooks.cfg`
- `Disabled`: Setzt `enabled: False` in `extended/klipper/01_print_hooks.cfg`, um alle Druck-Hooks zu überspringen

**Konfiguration:** Öffne in Firmware Config **Einstellungen → Anpassungen → Klipper-Hooks für Druckereignisse**. Während eines aktiven Drucks ist die Einstellung gesperrt.

## Objektverarbeitung für adaptives Bettnetz {#object-processing-for-adaptive-mesh}

Aktiviert die Objektverarbeitung in der Dateiverwaltung von Moonraker für adaptive Bettnetze.

**Auswirkungen:**
- Verarbeitet G-Code-Dateien, um Objektinformationen zu lesen
- Ermittelt Grenzen für die adaptive Druckbettvermessung
- Ermöglicht Druckeinstellungen und Bedienelemente pro Objekt

**Risiken:**
- Kann bei großen G-Code-Dateien (> 100 MB) sehr lange dauern
- Kann beim Hochladen von Dateien zu längeren Verzögerungen führen
- Snapmaker Orca kann beim Senden von Druckaufträgen lange bei 100 % stehen bleiben
- Hoher Speicherverbrauch bei der Dateiverarbeitung
- Kann den Druckstart verzögern

**Wichtig:**
- Das Aktivieren dieser Einstellung allein reicht für ein adaptives Bettnetz nicht aus
- Passe außerdem den Start-G-Code im Slicer an, damit er `BED_MESH_CALIBRATE ADAPTIVE=1` verwendet
- So vermisst Klipper nur den Bereich, in dem Objekte gedruckt werden

**Empfehlung:**
- **Bevorzugtes Vorgehen:** Aktiviere stattdessen `Exclude Object` in den Slicer-Einstellungen
- Vom Slicer erzeugte Objektmarkierungen sind zuverlässiger und brauchen keine serverseitige Verarbeitung
- Aktiviere die Objektverarbeitung in Moonraker nur, wenn dein Slicer keinen Objektausschluss unterstützt
- Deaktiviere sie, wenn du häufig große G-Code-Dateien druckst
- Beobachte nach dem Aktivieren die Uploadzeiten
- Teile große Modelle in kleinere Drucke auf, wenn die Verarbeitung zu lange dauert

**Konfiguration:** Diese Funktion lässt sich **nur** über Firmware Config einstellen. Die manuelle Konfiguration wird nicht unterstützt.

## Automatische Druckbettvermessung erzwingen {#force-auto-bed-leveling}

Überschreibt die Einstellung des Druckers zur Bettnetzkalibrierung, damit vor jedem Druck ein Bettnetz gemessen wird.

- **Vollständiges Bettnetz erzwingen**: Vermisst vor jedem Druck das gesamte Bett (`extended/klipper/bed_leveling_force.cfg`).
- **Adaptives Bettnetz erzwingen**: Vermisst nur den von den Druckobjekten belegten Bereich (`extended/klipper/bed_leveling_adaptive_force.cfg`). Damit Klipper die Objektgrenzen erhält, muss **Exclude Object** im Slicer aktiv sein. Andernfalls wird das gesamte Bett vermessen.
- **Deaktiviert** (Standard): Verwendet die normale Druckeinstellung von Snapmaker.

Öffne **Einstellungen → Druckeinstellungen → Bettnetzkalibrierung erzwingen**. Während eines aktiven Drucks ist die Einstellung gesperrt.

## Zeitraffer erzwingen {#force-timelapse}

Erlaubt `TIMELAPSE_START`, die Snapmaker-Zeitraffereinstellung zu umgehen und einen Zeitraffer aufzunehmen, sobald dein Slicer die Zeitraffermakros (`extended/klipper/timelapse_force.cfg`) aufruft.

Wenn dein Slicer beide Methoden anbietet, nimmt der traditionelle Modus bei jedem Schichtwechsel ein Bild auf. Der glatte Modus parkt vorher den Druckkopf. Das Erzwingen der Aufnahme wählt keine Methode und ergänzt keine fehlenden Makros.

Der G-Code deines Slicers muss `TIMELAPSE_START`, `TIMELAPSE_TAKE_FRAME` und `TIMELAPSE_STOP` aufrufen.

Öffne **Einstellungen → Druckeinstellungen → Zeitraffer erzwingen** (Standard `disabled`). Während eines aktiven Drucks ist die Einstellung gesperrt.

## Intelligente Flusskalibrierung {#smart-flow-calibration}

Überspringt die Flusskalibrierung vor dem Druck für Druckköpfe, deren geladenes Filament seit der letzten erfolgreichen Flusskalibrierung weder entladen, entfernt, bearbeitet noch neu zugewiesen wurde.

**Auswirkungen:**
- Erfasst Zuführungszustand und Filamentsignatur, einschließlich `filament_spool_id`, wenn dies auf `print_task_config` definiert ist. Direkte Zuweisungen über SpoolLink machen die gespeicherte Kalibrierung der Zuführung ungültig
- Prüft die Zuführung sowohl in `_PRINT_START_SMART_FLOW` als auch in den Wrappern für Kalibrierung und Vorheizen. Dadurch funktioniert die Prüfung auch bei deaktivierten Klipper-Druck-Hooks
- Markiert eine Zuführung nur nach erfolgreicher Flusskalibrierung als gültig (`SUCCESS=1` von `flow_calibrator.py`) und verhindert damit, dass Ausweichwerte zwischengespeichert werden
- Verwendet einen eigenen symbolischen Link `smart_flow_save_variables.cfg`, den `klipper.d/20-smart-flow-vars.sh` verwaltet. Dieses fügt `[save_variables]` nur hinzu, wenn keine andere aktive Konfiguration, etwa `multiACE`, bereits einen passenden Eintrag definiert
- Stellt die Makros `SMART_FLOW_RESET` und `SMART_FLOW_MARK_VALID` bereit, jeweils mit einem optionalen Parameter `EXTRUDER=0..3`

**Konfiguration:** Öffne in Firmware Config **Einstellungen → Druckeinstellungen → Intelligente Flusskalibrierung** (Standard `disabled`). Während eines aktiven Drucks ist die Einstellung gesperrt.

## Schnelle Düsenabkühlung {#fast-nozzle-cooldown}

Experimentelle Unterstützung durch den Bauteillüfter beim letzten Abkühlen der Düse vor der präzisen Z-Referenzfahrt. Aktiviere sie unter **Einstellungen → Druckeinstellungen → Schnelle Düsenabkühlung**. Sie ist standardmäßig deaktiviert. Während eines Drucks ist die Einstellung gesperrt.

Suche im Start-G-Code deines Slicers das letzte `M109` für die aktive Düse nach `FINELY_CLEAN_NOZZLE_STAGE_2` und vor dem präzisen `G28 Z`. Ersetze nur diesen Wartebefehl durch `FAST_NOZZLE_COOLDOWN S=<temperature>` und behalte den Sollwert des Slicers bei. Ersetze beispielsweise `M109 S130` durch `FAST_NOZZLE_COOLDOWN S=130`. Behalte beide Düsenreinigungsphasen, die Befehle für den Zusatzlüfter und alle Referenzfahrt- und Messschritte bei.

Der Befehl führt die ursprüngliche Wartefunktion `M109` bei derselben Temperatur aus. Ist die Einstellung aktiv, lässt er beim Abkühlen zusätzlich den Bauteillüfter laufen und stellt etwa 5 °C über dem Sollwert die vorherige Drehzahl wieder her. Im Konfigurationsabschnitt `[fast_nozzle_cooldown]` bestimmt die Option `settle_margin` den Abstand in °C. Lasse alle anderen `M109`-Befehle unverändert, auch Wartebefehle für Werkzeugwechsel und Flusskalibrierung.

## Steuerung des Abluftlüfters {#exhaust-fan-controls}

Ermöglicht es, die manuelle Drehzahl des Filter-Abluftlüfters beizubehalten und in Wärmespeichermodi einen Mindestluftstrom einzustellen.

**Auswirkungen:**
- **Manuelle Abluftlüfterdrehzahl beibehalten**: Solange ein Bauraummodus aktiv ist, bleibt die über `exhaust_fan` (einschließlich `0%`) oder `control/purifier` manuell eingestellte Drehzahl erhalten, bis der Modus in den Leerlauf wechselt, der Druck endet oder du `SET_PURIFIER EXHAUST_LOCK=0` ausführst. Bei kritischer Bauraumtemperatur läuft der Lüfter weiterhin auf voller Drehzahl und der Temperaturalarm pausiert den Druck
- **Mindestdrehzahl des Abluftlüfters**: Hält den Abluftlüfter beim Vorheizen und in heißen Bauraummodi auf `10%`, `20%` oder `30%` statt `0%`, wenn keine manuelle Drehzahl festgehalten wird

**Konfiguration:** Öffne **Einstellungen → Druckeinstellungen → Manuelle Abluftlüfterdrehzahl beibehalten** und **Mindestdrehzahl des Abluftlüfters** (Standard `disabled` und `0%`). Während eines aktiven Drucks sind die Einstellungen gesperrt.

## Schritte beim Druckstart {#print-start-steps}

Die U1-Profile von OrcaSlicer rufen beim Start eines Drucks drei Befehle der Original-Firmware auf. Sie wirken auf die Werkzeugköpfe, die der Druck verwendet. Der Drucker liest diese aus der Datei, daher funktionieren die Befehle gleich, egal ob du den Druck aus OrcaSlicer, Fluidd, Mainsail, Snapmaker Orca oder über den Touchscreen startest.

| Befehl | Funktion |
|---|---|
| `SM_PRINT_CHECK_SWITCH_EXTRUDER` | Nimmt jeden Werkzeugkopf einmal auf, etwa 5 Sekunden pro Kopf |
| `SM_PRINT_AUTO_FEED` | Lädt Filament, das im Feeder, aber nicht im Werkzeugkopf ist |
| `SM_PRINT_PREEXTRUDE_FILAMENT` | Spült 20 mm Filament bei der ersten Verwendung eines Werkzeugkopfs, etwa 15 Sekunden pro Kopf |

Das gemischte Profil `0.4+0.6 nozzle` von OrcaSlicer enthält diese Befehle nicht. Um sie zu nutzen, kopiere den Start- und den Filamentwechsel-G-Code aus dem 0,4-mm-Profil.

Jeder Befehl hat unter **Einstellungen → Druckeinstellungen** eine Einstellung, die standardmäßig aktiviert ist. Während eines aktiven Drucks sind die Einstellungen gesperrt.

| Einstellung | Wenn deaktiviert |
|---|---|
| Werkzeugkopfprüfung beim Druckstart | Ein Werkzeugkopf, der nicht aufgenommen werden kann, fällt erst bei seiner ersten Verwendung im Druck auf |
| Filament beim Druckstart laden | Der Druck pausiert bei der ersten Verwendung eines Werkzeugkopfs, der nicht geladen ist. Beim Fortsetzen nach einem Filamentende wird die neue Spule weiterhin geladen |
| Spülen bei erster Verwendung | Die ersten Linien jedes Werkzeugkopfs können dünn ausfallen |

Ist das Spülen deaktiviert, heizt die Düse dafür vor dem Druck auch nicht auf Drucktemperatur auf und kühlt nicht wieder ab, was etwa eine Minute dauert. Ein Start-G-Code, der vor dem ersten `G28 Z` extrudiert, wird nicht geändert.

## Temperatursensor der Hauptplatine {#mainboard-temperature-sensor}

Ergänzt den Eintrag `[temperature_sensor Mainboard]` und verwendet Klippers Sensor `temperature_host`, um die Temperatur des Hauptprozessors im Dashboard anzuzeigen.

- Grenzen: `0` bis `100` °C (Klipper schaltet oberhalb von `100` °C ab)
- Öffne **Einstellungen → Anpassungen → Temperatursensor der Hauptplatine** (Standard `disabled`). Während eines aktiven Drucks ist die Einstellung gesperrt.

## Z-Beschleunigung {#z-acceleration}

Ändert `[printer] max_z_accel` von werkseitig `500` mm/s² auf `300`, `200` oder `100` mm/s², um Z-Sprünge leiser zu machen.

- Öffne **Einstellungen → Anpassungen → Z-Beschleunigung** (Standard `stock`). Während eines aktiven Drucks ist die Einstellung gesperrt.

## Leerlaufzeit bis zum Abschalten {#idle-timeout}

Ändert `[idle_timeout] timeout` von werkseitig `5` Minuten (`300` s) auf `10`, `20`, `30` oder `60` Minuten (`600`, `1200`, `1800` oder `3600` s).

- Öffne **Einstellungen → Anpassungen → Leerlaufzeit bis zum Abschalten** (Standard `stock`). Während eines aktiven Drucks ist die Einstellung gesperrt.

## Bogenauflösung {#arc-resolution}

Ändert `[gcode_arcs] resolution` von werkseitig `0.5` mm auf `0.1` mm für feinere Bogensegmente. Bei vielen dichten Bogenbewegungen steigt die CPU-Last des Hosts etwas.

- Öffne **Einstellungen → Anpassungen → Bogenauflösung** (Standard `stock`). Während eines aktiven Drucks ist die Einstellung gesperrt.

## Input-Shaper-Diagramme {#input-shaper-graphs}

Aktiviert `[resonance_tester] debug: 1`, sodass `SHAPER_CALIBRATE` und `TEST_RESONANCES` CSV-Zusammenfassungen schreiben und zusätzlich PNG-Diagramme erzeugen, wenn `matplotlib` in Python installiert ist.

- Beim Aktivieren prüft die Funktion `python3` auf `matplotlib` und meldet, ob PNG-Ausgabe verfügbar ist
- Enthält den Klipper-Patch `14_resonance_tester_debug_shapers.patch`. Damit löst `debug: 1` keine Abschaltung durch `TypeError` mehr während `TEST_RESONANCES` aus
- Öffne **Einstellungen → Anpassungen → Input-Shaper-Diagramme** (Standard `disabled`). Während eines aktiven Drucks ist die Einstellung gesperrt.

## Einstellungen ändern {#how-to-configure}

1. Öffne die Weboberfläche des Druckers (Fluidd oder Mainsail)
2. Öffne **Firmware Config** im Menü
3. Öffne **Einstellungen → Anpassungen**
4. Wähle für jede Anpassung die gewünschte Option
5. Bestätige den Warnhinweis, falls er erscheint
6. Klipper startet automatisch neu, um die Änderungen zu übernehmen

Die Änderungen gelten sofort nach dem Klipper-Neustart. Ein Neustart des Druckers ist nicht erforderlich.

## Technische Details {#technical-details}

Diese Anpassungen fügen Konfigurationsdateien in `/oem/printer_data/config/extended/` hinzu, aktualisieren oder entfernen sie:
- `klipper/01_print_hooks.cfg`: Klipper-Druck-Hooks aktivieren oder deaktivieren (`[print_hooks]`)
- `klipper/pbo_safe_pause.cfg`: Symbolischer Link für eine abweichende Einstellung zum sicheren Pausieren beim Druck pro Objekt (`[gcode_macro _PBO_SAFE_PAUSE_CONFIG]`, fehlt beim Standardabstand von 2 mm)
- `klipper/smart_flow_calibration.cfg` und `klipper/smart_flow_save_variables.cfg`: Makros für die intelligente Flusskalibrierung und abgesicherter symbolischer Link `[save_variables]`
- `klipper/fast_nozzle_cooldown.cfg`: Aktiviert Lüfterunterstützung für `FAST_NOZZLE_COOLDOWN`
- `klipper/purifier_exhaust_manual_lock.cfg` und `klipper/purifier_exhaust_min_*.cfg`: Manuelle Drehzahl und Mindestdrehzahl des Abluftlüfters
- `klipper/host_temperature_sensor.cfg`, `klipper/z_accel_*.cfg`, `klipper/idle_timeout_*.cfg`, `klipper/gcode_arcs_fine.cfg`, `klipper/shaper_graphs.cfg`: Optionale Klipper-Anpassungen
- `klipper/tmc_autotune.cfg`: SpreadCycle-Parameter für TMC AutoTune
- `klipper/tmc_current.cfg`: Einstellungen für den reduzierten Motorstrom
- `klipper/10_max_speed.cfg`: Bewegungsgrenzen und Werkzeugwechselgeschwindigkeiten für „Höchstgeschwindigkeit“. Beide Stufen verwenden diese Datei
- `klipper/r3men_bed.cfg`: Heizung und Z-Achse für das R3men-Graphitbett
- `moonraker/object_processing.cfg`: Moonraker-Objektverarbeitung
- `klipper/print_start_no_toolhead_check.cfg`, `print_start_no_load.cfg`, `print_start_no_purge.cfg`: deaktivierte Schritte beim Druckstart

Die Hauptkonfiguration bindet diese Dateien automatisch ein, wenn sie vorhanden sind. Firmware Config kann manuelle Änderungen überschreiben.

Die Firmware stellt die R3men-Thermistordefinition separat bereit und bindet sie in die Klipper-Konfiguration ein.
