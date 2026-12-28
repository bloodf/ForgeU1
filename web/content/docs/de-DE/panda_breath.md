---
title: "Bauraumheizung mit DragonBreath und Panda Breath"
---

# Bauraumheizung {#chamber-heater}

Der Snapmaker U1 kann über Klipper eine externe Bauraumheizung mit der [BIQU-Panda-Breath-Platine](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation) und einer von zwei Firmwares steuern:

- **[DragonBreath](#dragonbreath) (empfohlen).** Offene Community-Firmware für die
  Panda-Breath-Platine. Sie wird aktiv gepflegt, hat geräteeigene Sicherheitsfunktionen und ist der bevorzugte Weg in dieser Firmware.
- **[Panda Breath](#panda-breath).** Die Originalfirmware von BIQU. Sie wird über die
  WebSocket-API gesteuert.

Beide Varianten nutzen dieselbe 300-W-PTC-Bauraumheizung mit HEPA- und Aktivkohlefilter. Klipper erkennt beide als standardmäßiges `heater_generic`, sodass die Bauraumtemperaturbefehle des Slicers (`M141`/`M191`) direkt funktionieren. **Es kann nur jeweils eine Variante aktiv sein.**

Wenn du bereits Panda Breath hast, kannst du es per [Umstellung](#migrating-from-panda-breath-no-usb) über WLAN ohne USB auf DragonBreath wechseln.

## Risiken und Garantie {#risks-and-warranty}

> Die Risiken gelten für **beide** Varianten der Bauraumheizung. Sie entstehen durch den Betrieb
> des U1 mit heißem Bauraum unabhängig vom eingesetzten Gerät.

### Garantie {#warranty}

Einbau und Betrieb einer Bauraumheizung erhöhen die Dauertemperatur im Gehäuse erheblich. Dadurch verschleißen Elektronik, Motoren und andere Komponenten außerhalb ihrer vorgesehenen Betriebsbedingungen schneller. Schäden durch erhöhte Wärmebelastung sind wahrscheinlich nicht von der Garantie gedeckt. **Die Nutzung erfolgt auf eigenes Risiko.**

### Überhitzung der Hauptplatine {#motherboard-overheating}

Die Hauptplatine des U1 hat bei dauerhaft erhöhten Bauraumtemperaturen zu wenig thermische Reserve. Es gibt dokumentierte Fälle, in denen eine überhitzte Hauptplatine zum Ausfall während des Drucks führte. Der RK3562-Hauptprozessor drosselt ab 85 °C. Dadurch verschlechtert sich die Echtzeitleistung von Klipper und es können Bewegungs- oder Kommunikationsfehler auftreten.

**Vor dem Einsatz einer Bauraumheizung muss die Hauptplatine zusätzlich aktiv gekühlt werden.**

Druckbare Kühllösungen auf MakerWorld:

- [Snapmaker U1 MCU Mainboard Cooler Fan Holder](https://makerworld.com/pl/models/2396929-snapmaker-u1-mcu-mainboard-cooler-fanholder): Kühlt die gesamte Hauptplatine einschließlich des RK3562-Hauptprozessors (**empfohlen**).
- [Cooling of drivers on Snapmaker U1 (6015)](https://makerworld.com/pl/models/2464667-cooling-of-drivers-on-snapmaker-u1-6015): Kühlt nur die Schrittmotortreiber. Der RK3562-Hauptprozessor bleibt **ungekühlt**, daher reicht diese Lösung allein nicht aus.

Siehe auch [Quick overview on fan mods applied for Snapmaker U1](https://www.reddit.com/r/SnapmakerU1/comments/1tlk27r/quick_overview_on_fan_mods_applied_for_snapmaker/), einen Community-Thread zu weiteren Lüfterumbauten, die noch geprüft werden müssen.

---

# DragonBreath {#dragonbreath}

[DragonBreath](https://github.com/plastikman/DragonBreath) ist eine offene Community-Firmware für die Panda-Breath-Platine. Sie steuert dieselbe PTC-Heizung und dasselbe Filtergebläse, ergänzt geräteeigene Schutzfunktionen (Sensorprüfung, Sollwertbegrenzung, Leistungsdrosselung des Heizelements, Übertemperaturabschaltung, Lüftung beim Abkühlen und Kommunikationsüberwachung) und wird in Klipper als `heater_generic` eingebunden.

> ⚠️ **Sicherheit.** DragonBreath steuert eine **netzbetriebene** Heizung und kommt **ohne
> Garantie**. Ein Defekt kann Überhitzung, Brand oder Schäden verursachen. Der Betrieb erfolgt auf eigenes Risiko.
> **Betreibe die Heizung niemals unbeaufsichtigt.** Die Hauptplatine muss zusätzlich gekühlt werden. Siehe
> [Risiken und Garantie](#risks-and-warranty).

## Voraussetzungen {#prerequisites}

1. **Kühlung für die Hauptplatine einbauen.** Siehe [Risiken und Garantie](#risks-and-warranty).
2. Eine Panda-Breath-Platine, die **mit DragonBreath geflasht und für dein
   Netzwerk eingerichtet** ist. Siehe [Geräteeinrichtung](#device-setup) oder [Umstellung](#migrating-from-panda-breath-no-usb) eines vorhandenen Panda Breath.
3. Eine **feste DHCP-Zuordnung** für DragonBreath. Klipper verbindet sich bei jedem Druck per
   IP-Adresse mit dem Gerät, die sich deshalb nicht ändern darf.

## Aktivieren {#enabling}

Öffne in Firmware Config unter `http://<printer-ip>/firmware-config/` **Integrationen → PandaBreath-/DragonBreath-Bauraumheizung** und wähle **DragonBreath (empfohlen)**.

Du wirst aufgefordert,

- die Warnung zu lesen und durch Eingabe von **`I UNDERSTAND`** anzunehmen und
- die **IP-Adresse** des DragonBreath-Geräts einzugeben.

Beim Aktivieren wird die Klipper-Konfiguration geschrieben und Klipper neu gestartet. Das Gerät selbst wird **nicht** verändert. DragonBreath hält seine eigene Verbindung zum Drucker (siehe [Verwendung](#usage)). Das Gerät muss daher bereits geflasht und eingerichtet sein.

> Wenn Panda Breath bereits aktiv ist, kannst du beide nicht gleichzeitig verwenden. Stelle
> die Einstellung zuerst auf **Deaktiviert** oder wähle
> [Auf DragonBreath umstellen](#migrating-from-panda-breath-no-usb).

![Einstellung der DragonBreath-Bauraumheizung](screenshots/dragonbreath-setting.png)

## Von Panda Breath umstellen (ohne USB) {#migrating-from-panda-breath-no-usb}

Wenn Panda Breath bereits eingerichtet ist, bietet Firmware Config die Aktion **Auf DragonBreath umstellen** an. Sie stellt das Gerät über WLAN ohne USB und ohne manuelles Flashen um:

1. Die Aktion flasht die mitgelieferte DragonBreath-Firmware in den **inaktiven** OTA-Slot
   der Platine und startet von dort neu. Die Originalfirmware bleibt im anderen Slot. Die Änderung lässt sich daher **rückgängig machen**.
2. Die WLAN- und Moonraker-Einstellungen werden beim ersten Start aus der Originalkonfiguration **übernommen**.
   Das Gerät verbindet sich dadurch ohne erneute Einrichtung mit deinem Netzwerk.
3. Die Panda-Breath-Anbindung wird entfernt und die DragonBreath-Klipper-Konfiguration
   nimmt ihren Platz ein.

![Auf DragonBreath umstellen](screenshots/dragonbreath-migrate.png)

Um zurückzuwechseln, starte das Gerät wieder vom Slot mit der Originalfirmware. Wähle am Gerät **Settings → Maintenance → Boot inactive slot**. Das funktioniert, bis das nächste DragonBreath-Firmware-Update diesen Slot überschreibt.

## Geräteeinrichtung {#device-setup}

Wenn du die Umstellungsfunktion nicht verwendest, richte das Gerät direkt ein:

1. **DragonBreath flashen.** Öffne in der **originalen** Panda-Breath-Weboberfläche **Firmware
   Update** und lade `dragonbreath-<version>.bin` aus den [DragonBreath-Releases](https://github.com/plastikman/DragonBreath/releases) hoch. Die Originalfirmware schreibt sie in den inaktiven Slot und startet von dort neu.
2. **WLAN.** DragonBreath übernimmt beim ersten Start die WLAN-Zugangsdaten aus der
   Originalkonfiguration. Wenn die Verbindung fehlschlägt, etwa nach einem Netzwechsel, startet das Gerät den Access Point **`DragonBreath_XXXX`** (Passwort **`987654321`**). Verbinde dich damit und die Einrichtungsseite öffnet sich automatisch. Du kannst auch `http://192.168.4.1` aufrufen.
3. **Steuerungsquelle.** Öffne am Gerät die Seite **`/setup`**, die auch im Access-Point-Portal erreichbar ist.
   Stelle **Control source** auf **Klipper / Moonraker** (Standard) und gib den Moonraker-Host des Druckers ein. Es kann nur eine Quelle ausgewählt werden. Die anderen Quellen (Bambu, Home Assistant, Klipper-MQTT) schließen einander aus.
4. **Feste DHCP-Zuordnung.** Reserviere die IP-Adresse des Geräts. Klipper verbindet sich bei jedem
   Druck über diese Adresse.

Die vollständige Gerätedokumentation steht im [DragonBreath-Repository](https://github.com/plastikman/DragonBreath).

## Konfigurationsdatei {#configuration-file}

Beim Aktivieren wird eine Verbindungskonfiguration angelegt, die du selbst bearbeiten kannst:

```
/home/lava/printer_data/config/extended/klipper/dragonbreath.cfg
```

Ändere die IP-Adresse oder den Port in Fluidd, Mainsail oder per SSH und starte danach Klipper neu:

```ini
[dragonbreath]
host: 192.168.1.100
#port: 80
#token: web
```

- `token` wird nur benötigt, wenn du am Gerät ein **Steuerungstoken** eingerichtet hast, das
  im NVS des Geräts liegt. Klipper sendet es als Header `X-DragonBreath-Auth`. Lass die Zeile auskommentiert, wenn du kein Token eingerichtet hast.
- Die Heizung selbst ist in einer **von der Firmware verwalteten** Datei
  (`dragonbreath_heater.cfg`) definiert, die automatisch eingebunden wird. **Bearbeite sie nicht.** Firmware-Updates überschreiben die Datei. Sie begrenzt die einstellbare Bauraum-Solltemperatur auf **70 °C**. Die DragonBreath-Firmware erzwingt diese Obergrenze.

## Verwendung {#usage}

DragonBreath erscheint in Fluidd und Mainsail als Bauraumheizung (`heater_generic dragonbreath`) mit einem Schalter für die Filterung. Verwende die üblichen G-Code-Befehle:

| Befehl | Wirkung |
|---------|--------|
| `M141 S45` | Bauraum-Solltemperatur auf 45 °C setzen |
| `M191 S45` | Bauraum-Solltemperatur auf 45 °C setzen und warten, bis sie erreicht ist |
| `M141 S0` | Bauraumheizung ausschalten |

Stelle die Bauraumtemperatur im Filamentprofil deines Slicers wie gewohnt ein. Die Befehle `M141`/`M191` im Start-G-Code werden automatisch verarbeitet. Beispiele für Startmakros, die Reihenfolge für Bett und Bauraum sowie eine Besonderheit der Befehlsreihenfolge in OrcaSlicer findest du unter [Bauraumheizung verwenden](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md).

**Filtergebläse.** Das Gebläse hat einen einfachen Ein-/Aus-Ausgang (`output_pin dragonbreath_filter`). Schalte es mit `SET_PIN PIN=dragonbreath_filter VALUE=1` ein und mit `VALUE=0` aus. Aus Sicherheitsgründen lehnt das Gerät das **Einschalten** beim Heizen oder Abkühlen ab. Das **Ausschalten** ist immer möglich.

**Funktionsweise der Steuerung.** Es gibt keinen getrennten Automatik- oder Handbetrieb. Klipper sendet den Sollwert und hält durch regelmäßige Lebenszeichen die Freigabe am Gerät aufrecht. DragonBreath hält den Sollwert selbstständig am eigenen Controller und **sperrt die Heizung, wenn Klipper stoppt oder abstürzt**. Dafür sorgt die Kommunikationsüberwachung. Der Bauraum folgt den Befehlen deines Slicers oder deiner Makros. Das Gerät übernimmt die Sicherheitsabschaltung.

### Gerätespezifischer Befehl {#native-command}

| Befehl | Beschreibung |
|---------|-------------|
| `DRAGONBREATH_RESET` | Gespeicherten DragonBreath-Gerätefehler zurücksetzen |

## Deaktivieren {#disabling}

Wähle **Integrationen → PandaBreath-/DragonBreath-Bauraumheizung → Deaktiviert**. Die Klipper-Konfiguration wird entfernt und Klipper startet neu. Die Gerätefirmware wird dabei nicht zurückgesetzt. Unter [Von Panda Breath umstellen](#migrating-from-panda-breath-no-usb) steht, wie du die Platine wieder mit der Originalfirmware startest.

## Fehlerbehebung {#troubleshooting}

**Klipper meldet einen Heizungsfehler oder `verify_heater` schlägt fehl.** DragonBreath heizt langsam und meldet Temperaturen in Schritten von 1 °C. Die verwaltete Konfiguration verwendet bereits großzügigere `verify_heater`-Toleranzen. Wenn die Heizung trotzdem abschaltet, prüfe die WLAN-Verbindung zwischen Drucker und Gerät.

**Gerät nicht erreichbar.** Richte eine feste DHCP-Zuordnung ein und verwende in `dragonbreath.cfg` die IP-Adresse. mDNS kann unzuverlässig sein.

**Heizung während des Drucks gesperrt.** Das Gerät schaltet die Heizung ab, wenn keine Daten mehr von Klipper eintreffen. Prüfe die WLAN-Stabilität und setze den gespeicherten Fehler danach mit `DRAGONBREATH_RESET` zurück.

**Zugriff gesperrt oder Netzwerkverbindung verloren.** Halte am Gerät **Power + Auto 5 Sekunden lang** gedrückt. Das Gerät löscht die Netzwerkeinstellungen und die Konfiguration und kehrt zum Einrichtungs-Access-Point zurück. Die Firmware bleibt erhalten und die Heizung wird abgeschaltet.

**Der Druck bricht ab oder der Drucker startet bei langen Drucken mit hoher Temperatur neu.** Das deutet auf eine Überhitzung der Hauptplatine hin. Siehe [Überhitzung der Hauptplatine](#motherboard-overheating).

---

# Panda Breath {#panda-breath}

Bindet den [BIQU Panda Breath](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation) mit seiner **Originalfirmware** ein. Diese Firmware nutzt die durch Reverse Engineering erschlossene WebSocket-API des Panda Breath und stellt das Gerät als standardmäßigen Klipper-`heater_generic` bereit. Damit funktionieren die Slicer-Befehle für die Bauraumtemperatur (`M141`/`M191`) direkt.

> Wenn du ein neues Gerät einrichtest oder die gepflegte Variante nutzen willst, verwende
> [DragonBreath](#dragonbreath).

## Voraussetzungen {#prerequisites-1}

1. **Kühlung für die Hauptplatine einbauen.** Siehe [Risiken und Garantie](#risks-and-warranty).
2. Panda Breath mit Firmware **v1.0.3 oder v1.0.4**. (v1.0.4 ergänzt nur eine
   optionale MQTT-Schnittstelle für Home Assistant. Die WebSocket-Steuerung dieser Integration bleibt gleich, daher verhalten sich beide Versionen hier identisch.)
3. **Feste DHCP-Reservierungen** für den Drucker und den Panda Breath auf deinem
   Router. Bei der Einrichtung wird die IP-Adresse des Druckers im Panda Breath hinterlegt. Sie darf sich beim Neustart nicht ändern. Klipper verbindet sich bei jedem Druck über die IP-Adresse mit dem Panda Breath.
4. Trenne den Panda Breath vom Strom, schalte ihn wieder ein und warte vor dem Aktivieren mindestens 5 Sekunden.

## Aktivieren {#enabling-1}

Aktiviere die Integration in der Weboberfläche von Firmware Config unter **Integrationen → PandaBreath- / DragonBreath-Bauraumheizung → Panda Breath**.

Bei der Einrichtung fragt die Weboberfläche nach der IP-Adresse des Panda Breath und koppelt das Gerät automatisch mit dem Drucker.

Im Panda-Automatikmodus heizt Klipper den Bauraum auf die Solltemperatur auf. Danach übernimmt die geräteeigene Automatik das Halten der Temperatur und das Abkühlen. Dafür braucht das Gerät Firmware v1.0.3 oder v1.0.4. Es gibt auch einen ausgeblendeten älteren **manuellen Modus**, der nur `heater_generic` verwendet. Bei einem Geräte- oder Netzwerkausfall während des Drucks bietet er weniger Sicherheit und wird daher nicht empfohlen.

## Konfigurationsdatei {#configuration-file-1}

Beim Aktivieren wird hier eine Konfigurationsdatei angelegt:

```
/home/lava/printer_data/config/extended/klipper/panda_breath.cfg
```

Um IP-Adresse oder Port zu ändern, bearbeite diese Datei direkt in Fluidd oder Mainsail oder über SSH:

```ini
[panda_breath]
host: 192.168.1.100
port: 80
```

Starte Klipper nach dem Speichern neu.

## Verwendung {#usage-1}

Nach dem Aktivieren erscheint der Panda Breath in Fluidd oder Mainsail als Bauraumheizung. Steuere ihn mit den üblichen G-Code-Befehlen:

| Befehl | Wirkung |
|---------|--------|
| `M141 S45` | Bauraum-Solltemperatur auf 45 °C setzen |
| `M191 S45` | Bauraum-Solltemperatur auf 45 °C setzen und warten, bis sie erreicht ist |
| `M141 S0` | Bauraumheizung ausschalten |

Stelle im Slicer wie gewohnt die Bauraumtemperatur im Filamentprofil ein. Die Firmware verarbeitet `M141`/`M191` im Start-G-Code automatisch.

### Druckbett und Bauraum gleichzeitig aufheizen {#heating-the-bed-and-chamber-together}

Damit sich das Druckbett schon während des Aufheizens des Bauraums erwärmt, starte im Maschinen-Start-G-Code zuerst die Bettheizung. Setze dann die Bauraum-Solltemperatur mit `M141`. Dieser Befehl wartet nicht:

```gcode
M140 S{bed_temperature_initial_layer_single}
M141 S{overall_chamber_temperature}
```

`overall_chamber_temperature` ist der OrcaSlicer-Platzhalter für die Bauraumtemperatur. `M191` wartet, bis der Bauraum heiß ist, bevor der restliche Code ausgeführt wird. Steht vor diesen Zeilen ein `M191`, hat der Slicer ihn eingefügt. Schalte in diesem Fall die Regelung der Bauraumtemperatur im Filamentprofil aus. Sonst bleibt die Bettheizung aus, bis der Bauraum heiß ist.

### Auf das Abkühlen warten {#waiting-for-cool-down}

Ist der Bauraum beim Druckstart wärmer als die Solltemperatur, wartet `M191`, bis er abgekühlt ist. Soll der Druck sofort beginnen, setze in Firmware Config **Integrationen → Auf Abkühlen des Panda Breath warten** auf **Deaktiviert**. Die Einstellung erscheint, wenn Panda Breath aktiviert ist. Beim Aufheizen wartet der Drucker weiterhin.

Filamente wie PLA können im heißen Bauraum weich werden und den Druckkopf verstopfen. Lass die Wartezeit daher aktiv, wenn du sie nach einem Druck mit Bauraumheizung verwendest.

### Geräteeigene Befehle {#native-commands}

Mit diesen zusätzlichen Befehlen kannst du das Gerät direkt steuern:

| Befehl | Parameter | Beschreibung |
|---------|-----------|-------------|
| `PANDA_BREATH_AUTO` | `ENABLE=1/0 TARGET=<°C>` | Geräteeigene Panda-Automatik ein- oder ausschalten |
| `PANDA_BREATH_DRY_RUN` | `TARGET=<°C> DURATION=<min>` | Geräteeigenen Filament-Trocknungszyklus starten |
| `PANDA_BREATH_DRY_STOP` | — | Laufenden Trocknungszyklus beenden |

## Deaktivieren {#disabling-1}

Deaktiviere die Integration unter **Integrationen → PandaBreath- / DragonBreath-Bauraumheizung → Deaktiviert**. Die Firmware löst die Kopplung mit dem Drucker automatisch und entfernt die Konfigurationsdatei.

## Fehlerbehebung {#troubleshooting-1}

**Klipper meldet einen Heizungsfehler oder einen Fehler von verify_heater**

Der Panda Breath ist eine externe Heizung, die langsam aufheizt und die Temperatur nur in Schritten von 1 °C meldet. In der Standardkonfiguration von `verify_heater` sind die Zeitfenster für die Prüfung des Temperaturanstiegs und die Fehlererkennung länger, damit Klipper nicht voreilig einen Fehler meldet. Treten weiterhin Fehler auf, prüfe die WLAN-Verbindung zwischen Drucker und Panda Breath.

**Gerät unter `PandaBreath.local` nicht erreichbar**

Die Namensauflösung per mDNS kann unzuverlässig sein. Lege eine feste DHCP-Reservierung an und trage die IP-Adresse direkt in `panda_breath.cfg` ein.

**Der Druck bricht ab oder der Drucker startet bei langen Drucken mit hoher Temperatur neu**

Das deutet auf eine Überhitzung der Hauptplatine hin. Unter [Überhitzung der Hauptplatine](#motherboard-overheating) findest du Möglichkeiten zur Kühlung.

---

## Weiterführende Dokumentation {#related-documentation}

- [Firmware-Konfiguration](firmware_config.md): Bauraumheizung über die Weboberfläche unter Integrationen aktivieren
- [Eigene Includes für Klipper und Moonraker](klipper_includes.md): Die erzeugten Dateien `dragonbreath.cfg` / `panda_breath.cfg` weiter anpassen
- [DragonBreath](https://github.com/plastikman/DragonBreath): Gerätefirmware, Sicherheitskonzept und Einrichtung
- [Bauraumheizung verwenden](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md): Bedienung und Hinweise zum Start-G-Code im Slicer
