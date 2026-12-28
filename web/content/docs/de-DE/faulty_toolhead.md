---
title: "Defekten Druckkopf überbrücken"
---

# Defekten Druckkopf überbrücken {#faulty-toolhead-bypass}

Diese Firmware ergänzt in Firmware Config zwei Wiederherstellungsoptionen für Snapmaker-U1-Drucker mit beschädigtem Druckkopf:

- **Thermistor überbrücken**: Bei Fehler `0003-0523-0000-0002`, wenn die
  MCU des Druckkopfs funktioniert und über USB erreichbar ist, der Thermistor aber defekt ist. Grundlage ist die offizielle Snapmaker-Anleitung: https://wiki.snapmaker.com/en/snapmaker_u1/troubleshooting/bypass_a_faulty_toolhead
- **MCU überbrücken (getrennt)**: Wenn die MCU des Druckkopfs defekt oder
  ihr USB-Kabel vollständig getrennt ist und Klipper sie nicht erreichen kann. Original-Klipper behandelt dies als schwerwiegenden Fehler für den ganzen Drucker. Ohne Überbrückung legt eine defekte Druckkopfplatine alle vier Druckköpfe lahm. Die Überbrückung verweist `[mcu]` des Druckkopfs auf einen Software-Simulator (siehe [Druckkopf-MCU-Simulator](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md)) statt auf die physische Platine. So kann Klipper weiterhin starten.

## Warnung {#warning}

Beide Überbrückungen dienen ausschließlich dazu, den Drucker zu starten und die übrigen Druckköpfe zu verwenden, bis das beschädigte Teil ersetzt oder wieder angeschlossen ist.

- **Thermistor überbrücken**: Heize und drucke mit dem defekten Druckkopf nicht,
  solange die Überbrückung aktiv ist.
- **MCU überbrücken (getrennt)**: Schrittmotor und Heizung des Druckkopfs sind
  bei aktiver Überbrückung vollständig außer Funktion. Der Druckkopf kann sich weder bewegen noch extrudieren oder heizen. **Setze ihn vor der Aktivierung in sein Dock oder nimm ihn aus dem Drucker. Klipper erkennt ihn mit dieser Überbrückung immer als geparkt.**
- Deaktiviere die Überbrückung nach der Reparatur wieder.

## Einrichtung {#configure}

1. Aktiviere den erweiterten Modus am Druckerbildschirm.
2. Öffne `http://<printer-ip>/firmware-config/`.
3. Öffne **Einstellungen → Fehlerbehebung**.
4. Verwende die Zeile des jeweiligen betroffenen Druckkopfs:
   `Faulty Toolhead 1`, `Faulty Toolhead 2`, `Faulty Toolhead 3` oder `Faulty Toolhead 4`.
5. Ändere die Einstellung von **Normal** auf **Thermistor überbrücken** (MCU funktioniert,
   Thermistor defekt) oder **MCU überbrücken (getrennt)** (MCU defekt oder Kabel getrennt).
6. Firmware Config startet den Druckkopfsimulator, falls erforderlich, und
   Klipper automatisch neu.

Stelle nach dem Austausch des defekten Teils jeden betroffenen Druckkopf wieder auf **Normal**.

## Änderungen durch die Thermistorüberbrückung {#what-bypass-thermistor-changes}

Für den ausgewählten Druckkopf gilt:

- Der Extruder-Temperaturanschluss `sensor_pin` wird auf `PC5` umgelegt
- Der Extruderwert `max_temp` steigt auf `999`
- Der Extruderwert `max_power` wird auf `0.000001` gesetzt, weil Klipper `0` ablehnt
- Der Wert `heater_temp` des zugehörigen Düsenlüfters wird auf `999` gesetzt
- Der Wert `fan_speed` des zugehörigen Düsenlüfters wird auf `0` gesetzt
- Der letzte Eintrag `stepped_temp_table` ändert sich von `260, 0.9` auf `260, 0`

Druckkopfzuordnung:

- Druckkopf 1: `[extruder]` und `[heater_fan e0_nozzle_fan]`
- Druckkopf 2: `[extruder1]` und `[heater_fan e1_nozzle_fan]`
- Druckkopf 3: `[extruder2]` und `[heater_fan e2_nozzle_fan]`
- Druckkopf 4: `[extruder3]` und `[heater_fan e3_nozzle_fan]`

## Änderungen durch die MCU-Überbrückung bei getrennter MCU {#what-bypass-mcu-disconnected-changes}

Für den ausgewählten Druckkopf gilt:

- Stellt für `[mcu eN]` den Eintrag `serial` auf einen MCU-Simulatorprozess um
  statt auf das fehlende physische serielle USB-Gerät
- Stellt für `[park_detector extruderN]` den Dock-Sensor `pin` auf den Simulator um,
  sodass der Druckkopf auch dann als geparkt gilt, wenn er aus dem Drucker genommen wurde. Das vermeidet den Fehler „Toolhead Swapping Anomaly ... detached“
- Der Extruderwert `max_temp` steigt auf `999`
- Der Extruderwert `max_power` wird auf `0.000001` gesetzt, weil Klipper `0` ablehnt
- Der Wert `heater_temp` des zugehörigen Düsenlüfters wird auf `999` gesetzt
- Der Wert `fan_speed` des zugehörigen Düsenlüfters wird auf `0` gesetzt
- Der letzte Eintrag `stepped_temp_table` ändert sich von `260, 0.9` auf `260, 0`

Druckkopfzuordnung:

- Druckkopf 1: `[mcu e0]`, `[extruder]`, `[heater_fan e0_nozzle_fan]`
- Druckkopf 2: `[mcu e1]`, `[extruder1]`, `[heater_fan e1_nozzle_fan]`
- Druckkopf 3: `[mcu e2]`, `[extruder2]`, `[heater_fan e2_nozzle_fan]`
- Druckkopf 4: `[mcu e3]`, `[extruder3]`, `[heater_fan e3_nozzle_fan]`

Informationen zur Funktionsweise findest du unter [Druckkopf-MCU-Simulator](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md).

## Hinweise zur Implementierung {#implementation-note}

Aus der offiziellen Anleitung und der Originaldatei `printer.cfg` des U1 ergibt sich:

- Laut offizieller Anleitung soll das Suffix des Temperatursensor-Pins auf `PC5` geändert werden.
- Die Originalkonfigurationen des U1 verwenden MCU-Pin-Namen pro Druckkopf (`e0:PA2`, `e1:PA2`,
  `e2:PA2`, `e3:PA2`).
- Daher ordnet diese Firmware je nach ausgewähltem Druckkopf `e0:PC5`, `e1:PC5`,
  `e2:PC5` oder `e3:PC5` zu.

Die aktive Ersatzkonfiguration wird hier installiert:

```text
/oem/printer_data/config/extended/klipper/
```

Dateinamensmuster:

- `faulty_toolhead1.cfg` / `faulty_toolhead1_mcu.cfg`
- `faulty_toolhead2.cfg` / `faulty_toolhead2_mcu.cfg`
- `faulty_toolhead3.cfg` / `faulty_toolhead3_mcu.cfg`
- `faulty_toolhead4.cfg` / `faulty_toolhead4_mcu.cfg`

Pro Druckkopf ist jeweils nur eine Überbrückung aktiv. Beim Wechsel zwischen **Thermistor überbrücken** und **MCU überbrücken (getrennt)** wird die Markierungsdatei der jeweils anderen Überbrückung entfernt. Für verschiedene Druckköpfe können gleichzeitig unterschiedliche Überbrückungen aktiv sein.
