---
title: "RFID-Formate und Aufbau des Lesers"
---

# RFID-Formate und Aufbau des Lesers {#rfid-format--reader-design}

Der Snapmaker U1 erkennt Filamenteigenschaften automatisch anhand der RFID-Tags an den Spulen. Beim Laden des Filaments in den Vorschub liest er den Tag. Beim Entfernen des Filaments löscht er die Daten.

**Unterstützung durch die Firmware:**
- **Original:** Mifare Classic 1K mit proprietärem Snapmaker-Format
- **Extended:** Eigene Tags über OpenSpool, OpenRFID oder externe Leser

Das OpenSpool-Datenformat und seine Felder sind unter [Aufbau des OpenSpool-Formats](openspool.md) beschrieben.

## Leser {#readers}

Welche Tags die einzelnen Erkennungssysteme und Leser identifizieren können.

| Leser | Autor | Hardware | Snapmaker | OpenSpool | Bambu | Creality | Anycubic | Elegoo | Qidi | OpenTag3D | TigerTag | SpoolEase | SpoolLink | Unterstützung |
|--------|--------|----------|-----------|-----------|-------|----------|----------|--------|------|-----------|----------|-----------|-----------|---------|
| Snapmaker (eingebaut, Standard) | [Snapmaker](https://github.com/Snapmaker) | Intern | ✅ | ✅ | – | – | – | – | – | - | – | – | ✅ | — |
| [OpenRFID](https://github.com/suchmememanyskill/OpenRFID) | [suchmememanyskill](https://github.com/suchmememanyskill) | Intern | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| Extern, wasikuss: [snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | Extern, ESP32-C3 + PN532 | – | ✅ | – | – | – | - | – | – | – | – | – | — |
| Extern, baze: [snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | Extern, ESP32-C3 + PN532, im Browser flashbar, [druckbares Gehäuse](https://www.printables.com/model/1637071-remote-nfc-rfid-reader-for-snapmaker-u1) | – | ✅ | – | – | - | – | – | – | – | – | ✅ | — |

**Hinweise:**

- **SpoolLink** bedeutet, dass der Leser dem Drucker die UID eines Tags auch dann meldet,
  wenn er dessen Inhalt nicht auswerten kann, etwa bei unbekanntem Format, Verschlüsselung oder leerem Tag. [SpoolLink](../spoolman.md#apps) kann die Spule dann anhand der UID-Zuordnung finden.
- Bambu und Creality benötigen Verschlüsselungsschlüssel. Siehe unten
  [Spulen von Bambu und Creality einrichten](#enabling-openrfid).
- Externe Leser sitzen außerhalb des Druckers, zum Beispiel an einer Trockenbox. Sie
  melden Tags über das Netzwerk an den U1. Stelle dazu die RFID-Erkennung auf **Extern**. Lizenzen: wasikuss MIT, baze CC BY-NC 4.0.

## Apps {#apps}

Mit diesen Community-Apps kannst du Filament-Tags anlegen und beschreiben. Am schnellsten geht es mit PrintTag-Web. Öffne die App in Chrome auf Android, gib die Filamentdaten ein und halte einen NTAG215- oder NTAG216-Tag ans Smartphone. Jede App, die NDEF mit JSON schreiben kann (MIME-Typ `application/json`), funktioniert ebenfalls.

| App | Autor | Plattform | Liest | Schreibt | Hersteller-Tags | Quellcode | Autor unterstützen |
|-----|--------|----------|-------|--------|--------------|--------|---------|
| [U1-RFID](https://github.com/DnG-Crafts/U1-RFID) | [DnG-Crafts](https://github.com/DnG-Crafts) | Android ([Google Play](https://play.google.com/store/apps/details?id=dngsoftware.u1rfid)) | OpenSpool | OpenSpool mit allen erweiterten U1-Feldern | – | [GitHub](https://github.com/DnG-Crafts/U1-RFID) (Quellcode) | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)) | OpenSpool | OpenSpool | Bambu, Snapmaker, QIDI, Anycubic, Elegoo, Creality | [GitHub](https://github.com/ni4223/SpoolPainter) (GPL-3.0) | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![USA](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![EU](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![Weltweit](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Snapmaker-Empfehlungscode: `ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS ([TestFlight-Beta](https://testflight.apple.com/join/Y4BmejQk) oder aus dem Quellcode bauen) | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE. Bei Mifare Classic und unbekannten Tags nur die UID. | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE | ELEGOO, OpenTag3D, Anycubic ACE | [GitHub](https://github.com/marko-p/SpoolKid) (AGPL-3.0) | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) [![Sponsor](https://img.shields.io/badge/Sponsor-EA4AAA?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/marko-p) |
| [OpenSpool-App](https://github.com/spuder/OpenSpoolMobile) | [spuder](https://github.com/spuder) | Android, iOS | OpenSpool (Grundfelder) | OpenSpool (Grundfelder) | – | [GitHub](https://github.com/spuder/OpenSpoolMobile) (Quellcode) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://www.buymeacoffee.com/openspool) |
| [PrintTag-Web](https://printtag-web.pages.dev) | [paxx12](https://github.com/paxx12) | Android (Chrome, Web NFC) | OpenSpool, OpenPrintTag | OpenSpool, OpenPrintTag | – | [GitHub](https://github.com/paxx12/PrintTag-Web) (Quellcode) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/paxx12) |
| [NFC Tools](https://www.wakdev.com/en/apps/nfc-tools.html) | [wakdev](https://github.com/wakdev) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.wakdev.wdnfc)), iOS ([App Store](https://apps.apple.com/us/app/nfc-tools/id1252962749)) | OpenPrintTag, OpenTag3D, OpenSpool, beliebige NDEF-Daten | OpenPrintTag, OpenTag3D, OpenSpool, beliebige NDEF-Daten | – | Geschlossener Quellcode | — |
| [TigerTag Studio Manager](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) | TigerSystem | Windows, macOS, Linux (Desktop, USB-NFC-Leser ACR122U empfohlen) | TigerTag | TigerTag | – | [GitHub](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) (MIT) | — |
| [TigerTag Connect](https://tigertag.io/) | TigerSystem | Android ([Google Play](https://play.google.com/store/apps/details?id=com.tigertag.connect)), iOS ([App Store](https://apps.apple.com/us/app/tigertag-rfid-connect/id6745437963)) | TigerTag | TigerTag | – | Geschlossener Quellcode | — |
| [SpoolSense für iOS](https://spoolsense.org/) | SpoolSense | iOS ([App Store](https://apps.apple.com/us/app/spoolsense-nfc-filament-tags/id6789256550)) | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag | - | Geschlossener Quellcode | - |
| [SpoolFlux](https://spoolflux.dingdongclick.de/) | SpoolFlux | iOS ([App Store](https://spoolflux.dingdongclick.de/)) | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag, Anycubic ACE | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag, Anycubic ACE | - | Geschlossener Quellcode | - |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS ([App Store](https://apps.apple.com/us/app/filaspool/id6762657898)), Android ([Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)) | OpenSpool, OpenPrintTag, OpenTag3D | OpenSpool (einschließlich `spool_id` und `subtype`) | – | Geschlossener Quellcode | — |

**Hinweise:**

- Der U1 kann eigene Tags nur mit ForgeU1 oder der Upstream-Extended-Firmware lesen.
- PrintTag-Web benötigt Chrome auf Android mit der Web-NFC-API. Unter iOS, mit Chrome für Desktop
  und in anderen Browsern kann die App keine Tags lesen oder schreiben.
- Mit **NFC Tools** kannst du den Typ und die NDEF-Datensätze eines vorhandenen Tags prüfen.
- Apps, die Tags auch mit Spoolman-Spulen verknüpfen, findest du unter
  [Spoolman-Integration](../spoolman.md#apps).

## OpenRFID aktivieren {#enabling-openrfid}

Die OpenRFID-Erkennung ist eine Alternative zur eingebauten Filamenterkennung von Snapmaker und basiert auf dem Projekt [OpenRFID](https://github.com/suchmememanyskill/OpenRFID). Sie unterstützt Spulen mit Tags verschiedener Hersteller.

Öffne zum Aktivieren [Firmware Config](../firmware_config.md). Wähle unter **Snapmaker-Komponenten > Filamenterkennung** **OpenRFID** oder **OpenRFID (generischen Hersteller erzwingen)**.

- **OpenRFID**: Erkennt Filament anhand von Marke und Typ. Snapmaker Orca blendet Spulen aus, die es nicht kennt.
- **OpenRFID (generischen Hersteller erzwingen)**: Funktioniert wie OpenRFID, kennzeichnet die Spulen aber als generisch, damit sie in Snapmaker Orca immer erscheinen.
- **Extern**: Schaltet die eingebauten Leser vollständig aus. Wähle diese Option für [externe Leser](#readers).

| System | Standardmäßig aktiviert | Hinweise |
|--------|-------------------|---------|
| Bambu | Nein | Zusätzliche Einrichtung erforderlich (siehe unten) |
| Creality | Nein | Zusätzliche Einrichtung erforderlich (siehe unten) |
| Anycubic | Ja | - |
| Snapmaker | Ja | - |
| Elegoo | Nein | Spulen mit Elegoo-RFID-Tags werden unzuverlässig erkannt |
| [OpenSpool](https://openspool.io/) | Ja | - |
| [OpenTag3D](https://opentag3d.info/) | Ja | - |
| TigerTag | Ja | Funktioniert vollständig offline |
| Qidi | Ja | - |
| [SpoolEase](https://spoolease.io/) | Nein | NTAG-NDEF-Tags. Zum Verwenden den Prozessor aktivieren. |

**Spulen von Bambu und Creality einrichten**

Spulen mit Tags von Bambu und Creality benötigen Authentifizierungsschlüssel. Füge sie der OpenRFID-Benutzerkonfiguration hinzu:

```
/oem/printer_data/config/extended/openrfid_user.cfg
```

Für **Bambu**-Spulen:
```ini
[bambu_lab_tag_processor]
key = <your 32 hex character key>
```

Bei Bambu-Spulen mit „Support“ übernimmt der Drucker das auf dem Tag genannte Basismaterial (`PETG`, `ABS`, `PA` oder `PLA`) und den Untertyp `Support`. Fehlt die Materialangabe, verwendet er `PLA`.

Für **Creality**-Spulen:
```ini
[creality_tag_processor]
key = <your 32 hex character key>
encryption_key = <your 32 hex character key>
```

Starte den Drucker nach der Änderung neu.

**Standardmäßig deaktivierte Tag-Systeme aktivieren**

Manche Tag-Formate sind standardmäßig deaktiviert, etwa weil sie sich unzuverlässig lesen lassen. Um ein Format zu aktivieren, entferne in `/oem/printer_data/config/extended/openrfid_user.cfg` das Präfix `#` des zugehörigen Tag-Prozessors:

```
# [elegoo_tag_processor]
```

[SpoolEase](https://spoolease.io/)-Tags (NTAG NDEF) werden ebenfalls unterstützt, sind aber standardmäßig deaktiviert. Füge den Prozessor derselben Datei hinzu, um sie zu verwenden:

```ini
[spoolease_tag_processor]
```

## RFID-Halterzuordnung {#rfid-holder-mapping}

Unter **Filamenterkennung** zeigen vier Kacheln die physischen Spulenhalter aus Sicht der Vorderseite mit dem Touchscreen und die ihnen zugeordneten Druckköpfe. Wähle zwei Halter, um die neue Zuordnung als Vorschau zu sehen, und dann **Tausch anwenden**. Jeder Druckkopf ist genau einem Halter zugeordnet. Die Bedienelemente bleiben deaktiviert, bis die Seite die Zuordnung erneut gelesen hat. Meldet das Protokoll, dass die Einstellung gespeichert wurde, aber ein Dienst nicht neu gestartet werden konnte, lade die Seite neu und starte den Drucker vor dem Drucken neu. Ein erneuter Tausch würde die Änderung rückgängig machen.

Die Zuordnung ist in `extended2.cfg` gespeichert und gilt unabhängig vom gewählten Erkennungssystem und vom multiACE-Modus.

- **Snapmaker:** Bei einer Anfrage für einen Druckkopf liest die Firmware am zugeordneten physischen Halter und
  speichert das Ergebnis unter diesem Druckkopf.
- **OpenRFID:** Die erzeugten Einstellungen für die Leserkanäle leiten Daten von der gewählten physischen
  Antenne an den zugeordneten Druckkopf weiter. Die Firmware lädt diese Einstellungen nach `openrfid_user.cfg`. Die Zuordnung aus Firmware Config hat daher Vorrang vor eigenen Abschnitten `slot_0_reader` bis `slot_3_reader` in dieser Datei. Andere OpenRFID-Einstellungen bleiben wirksam, etwa Schlüssel für Tag-Prozessoren.
- **Extern:** Die Option **Kanäle des externen Lesers** erscheint nur bei
  externer Erkennung. Externe Leser senden normalerweise den Zieldruckkopf im API-Feld `channel` und behalten dieses Verhalten standardmäßig bei. Wähle **Physischer Halter (Zuordnung anwenden)** nur, wenn der externe Leser den Index des Halters sendet.

Beim Ändern der Zuordnung speichert die Firmware sie und startet Klipper neu. Ist OpenRFID aktiv, startet es ebenfalls neu. Ändere die Zuordnung nur, wenn kein Druck läuft.

## Sendeleistung des RFID-Lesers {#rfid-reader-power}

Welche Einstellung passt, steht in den [Hinweisen](../firmware_config.md#rfid-reader-power-slots-3-and-4).

Die Plätze 3 und 4 teilen sich einen Leserchip, ebenso die Plätze 1 und 2. Nur die Auswahl der Spule unterscheidet sich. Ist Platz 3 ausgewählt, kann die Antennenspule von Platz 4 trotzdem dessen Tag wecken. Dieser stört dann die Antwort des richtigen Tags oder antwortet an seiner Stelle. In [#792](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/792) störte eine Spule mit Tag auf Platz 4 den Platz 3. Betroffen waren NTAG-, Mifare-Classic- (Bambu Lab) und Snapmaker-Tags. In Gegenrichtung wurde der Effekt bei einem Tag auf der Nabenseite der Spule nicht beobachtet. Mit einer Snapmaker-Spule auf Platz 3 konnte Platz 4 jedoch nicht mehr lesen, sobald nur die Leistung von Platz 3 gesenkt wurde. Deshalb wird sie für beide Plätze gemeinsam gesenkt. Gemeldet wurden nur die Plätze 3 und 4.

`reduced` setzt die Originaloption `rf_power` für die Plätze 3 und 4 auf `low` (etwa ein Viertel der vollen Sendeleistung: CWGsP 0x10, CWGsN 0x4, laut Hardwarebericht funktionsfähig). `stock` ändert nichts. Die Einstellung gilt für Snapmaker und OpenRFID und steht in `extended2.cfg`:

```ini
[rfid_power]
slot34: reduced
```

Ist der Wert nicht gesetzt oder ungültig, gilt `stock`. Bei einem ungültigen Wert erscheint eine Warnung. Bei jedem Klipper-Start wird `extended/klipper/rfid_slot34_reduced.cfg` mit der gespeicherten Konfiguration für verringerte Sendeleistung verknüpft (nur Snapmaker-Erkennung) oder entfernt. Bei reduzierter Sendeleistung wendet OpenRFID die Einstellung auf die Druckköpfe an, die den physischen Haltern 3 und 4 zugeordnet sind, auch nach einem seitenübergreifenden Tausch. OpenRFID lädt die Einstellung vor `openrfid_user.cfg`. Eigene Leistungswerte haben daher weiterhin Vorrang.

Seit Firmware 2.2.0 hat Klippers `[fm175xx_reader]` die Option `rf_power` pro Kanal (`max`, `high`, `medium`, `low`). `reduced` setzt `soc_ch_2_rf_power` (Platz 3) und `soc_ch_1_rf_power` (Platz 4) auf `low`. Die Originalkonfigurationen setzen alle Kanäle auf `max`. Die Ausnahme ist `printer_v2.cfg`, wo Platz 3 auf `medium` steht. Auf diesen Platinen entspricht `stock` bei Snapmaker-Erkennung daher `medium` für Platz 3. OpenRFID liest diese Optionen nicht und verwendet für `stock` die volle Sendeleistung.

**Erweitert:** Für die Snapmaker-Erkennung kannst du einzelne Werte in einer eigenen Datei in `extended/klipper/` überschreiben, deren Name in der Sortierung auf `rfid_slot34_reduced.cfg` folgt, etwa `soc_ch_2_rf_power: medium` unter `[fm175xx_reader]`. Für OpenRFID setze `cw_gsp` / `cw_gsn` an `[gpio_enabled_rfid_reader slot_N_reader]` in `openrfid_user.cfg`.

## Manuelle Befehle {#manual-commands}

- Tag lesen: `FILAMENT_DT_UPDATE CHANNEL=<n>`
- Tag-Daten löschen: `FILAMENT_DT_CLEAR CHANNEL=<n>`
- Aktuellen Tag prüfen: `FILAMENT_DT_QUERY CHANNEL=<n>`
- Tag identifizieren oder beschreiben: siehe [Tags beschreiben](#writing-tags)

## Spulenzuweisung ohne Tag aufheben {#clearing-a-spool-without-a-tag}

Lädt der Drucker Filament und findet keinen Tag, behält der Platz seine bisherige Spule aus einem früheren Lesevorgang oder aus Spoolman. Soll die Zuordnung entfallen, setze unter **Snapmaker-Komponenten > Filamenterkennung** die Option **Spule ohne Tag entfernen** auf **Aktiviert**. Die Einstellung heißt `rfid_clear_stale` und steht unter `[components]` in `extended2.cfg`. Sie ist standardmäßig aus.

- Bei der Snapmaker-Erkennung greift die Einstellung beim Laden von Filament und bei jedem Klipper-Start.
  Eine über Spoolman zugewiesene Spule ohne Tag wird daher bei jedem Klipper-Start entfernt.
- Antwortet ein Tag, lässt sich aber nicht lesen, bleibt die Zuordnung erhalten.
- Manuell gesetztes Filament bleibt erhalten.

## Tags beschreiben {#writing-tags}

Die folgenden Befehle sind standardmäßig aus. Setze in [Firmware Config](../firmware_config.md) unter **Snapmaker-Komponenten > Filamenterkennung** die Option **RFID-Tags beschreiben** auf **Aktiviert**. Klipper startet neu. Die Einstellung heißt `rfid_tag_writer` und steht unter `[components]` in `extended2.cfg`.

Mit der Snapmaker-Erkennung schreibt der Drucker OpenSpool-Daten über seinen eigenen Leser auf NTAG215 und NTAG216. Bei OpenRFID und externer Erkennung ist der Klipper-Leser deaktiviert und die Befehle antworten mit `built-in RFID reader is disabled`. `CHANNEL` reicht von `0` bis `3` und bezeichnet denselben Kanal wie `FILAMENT_DT_UPDATE`.

```text
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_TAG_WRITE CHANNEL=0 UID=04A1B2C3D4E5F6 TYPE=PLA COLOR=FF0000 BRAND=Generic SUBTYPE=Basic MIN_TEMP=190 MAX_TEMP=220 BED_MIN_TEMP=50 BED_MAX_TEMP=60
; wait for "channel 0: tag 04A1B2C3D4E5F6 written" in the console
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_DT_UPDATE CHANNEL=0
```

- `FILAMENT_TAG_PEEK CHANNEL=<n>` meldet `UID` und Typ des Tags, seinen
  Inhalt (`empty`, `OpenSpool <brand> <type> <subtype> #<colour>` oder `other data`) und ob er beschreibbar ist. Der Leser beendet den Vorgang nach 60 s. Liegt am Kanal kein Tag an, antwortet der Befehl mit `channel <n>: no tag`. Fehlende Tags, Lesefehler und das Zeitlimit meldet er in der Konsole und nicht als Befehlsfehler. Ein Befehlsfehler würde einen Maschinenfehler auf dem U1-Bildschirm auslösen. Nur ein abgelehnter Befehl gilt als Befehlsfehler, etwa wenn der Leser beschäftigt ist oder ein Druck läuft.
- `FILAMENT_TAG_WRITE CHANNEL=<n> UID=<hex> TYPE=<type> COLOR=<RRGGBB>` schreibt
  einen OpenSpool-Datensatz. Optional sind `BRAND` (Standard `Generic`), `SUBTYPE`, `MIN_TEMP`, `MAX_TEMP`, `BED_MIN_TEMP`, `BED_MAX_TEMP`, `ALPHA` (0 bis 255), `WEIGHT` (g), `DIAMETER` (mm), `ADDITIONAL_COLORS` (bis zu 4, kommagetrennte `RRGGBB`), `OVERWRITE=1`. `UID` und Farben akzeptieren nur Hexadezimalziffern, Farben optional mit `#`, `UID` optional mit `:` als Trennzeichen. Sobald der Tag geprüft ist und das Schreiben der Speicherseiten beginnt, antwortet der Befehl mit `writing tag <UID> (<n> pages)`. Bei Ablehnung meldet er den Grund. Das Ergebnis erscheint am Ende einmal in der Konsole. Dauern die Prüfungen länger als 30 s, antwortet der Befehl mit `checking tag <UID>` und gibt das Ergebnis später ebenso aus. Nach 120 s bricht der Leser den Schreibvorgang beim nächsten Schritt ab und meldet einen Fehler. War die letzte Seite bereits geschrieben, gilt der Vorgang weiterhin als erfolgreich. Eine durch das Zeitlimit abgebrochene Prüfung oder ein abgebrochener Schreibvorgang endet mit `state` `failed`.
- `FILAMENT_TAG_CANCEL` stoppt einen laufenden Schreibvorgang vor der nächsten Seite. Eine Prüfung
  lässt sich nicht abbrechen. Sie belegt die G-Code-Warteschlange bis zum Ende.

Der Leser lehnt neue Befehle ab, bis der vorherige Auftrag beendet ist. Das gilt auch nach Ablauf des Zeitlimits.

Den Fortschritt findest du im Druckerobjekt `filament_tag_writer`: `state` (`idle`, `peek`, `writing`, `done`, `failed`, `cancelled`), `channel`, `uid`, `progress`, `total` und `message`.

Die Daten des beschriebenen Tags werden nicht in den Filamentkanal übernommen. Lies ihn mit `FILAMENT_DT_UPDATE CHANNEL=<n>` wie einen gewöhnlichen Tag.

Regeln:

- Die Firmware lehnt Befehle ab, sofern `print_stats` keinen der Zustände `standby`, `complete`,
  `cancelled` oder `error` meldet. Sie prüft den Zustand, das Zeitlimit und `FILAMENT_TAG_CANCEL` bei der Befehlsausführung, vor jeder Tag-Auswahl und jedem Lesevorgang der Prüfung sowie unmittelbar vor jedem Schreiben einer Seite. Es gibt keine Druckstartsperre. Beginnt ein Druck während des Schreibens einer Seite, erkennt die Firmware ihn vor der nächsten Seite. Daher kann sich das Schreiben einer einzelnen Seite, einschließlich des letzten Schreibens auf Seite 4, mit dem Druckstart überschneiden.
- `UID` muss mit dem von `FILAMENT_TAG_PEEK` gemeldeten Wert übereinstimmen. Nur wenn beim Wecken
  der Timer des Leserchips ohne Antwort oder Fehler abläuft, gilt der Tag als nicht vorhanden. Eine Kollision beendet den Auftrag ohne Wiederholung, auch wenn der Timer zugleich als abgelaufen gemeldet wird. Dasselbe gilt bei Ablauf des Host-Zeitlimits beim Wecken, bei einer Zeitüberschreitung nach der Antwort eines Tags oder bei jedem anderen Fehler.
- Das Schreiben oder Rücklesen einer Seite wird nach einem NAK, einer fehlenden Antwort oder
  falschen zurückgelesenen Daten wiederholt. Bei einer Kollision oder einem anderen Fehler endet der Auftrag ohne Wiederholung. Der Zustand des Tags ist unten beschrieben.
- Die Kanäle `0` und `1` teilen sich einen Leserchip, ebenso `2` und `3`. Der jeweils
  andere Kanal darf nicht antworten oder muss `UID` eines anderen Tags melden. Derselbe Tag, eine Kollision oder ein Fehler führen zur Ablehnung.
- Nur NTAG215 und NTAG216 werden beschrieben. `GET_VERSION` muss
  `0004040201001103` oder `0004040201001303` sein und der Capability Container `E1 10 3E 00` oder `E1 10 6D 00`. Der Leser lehnt NTAG213, andere NTAG-ähnliche Tags, MIFARE Classic und Tags mit gesetzten Sperrbits ab. Er lehnt sie auch ab, wenn der Passwortschutz im Datenbereich des Capability Containers beginnt (vor Seite 128 bei NTAG215 oder vor Seite 222 bei NTAG216), die UID- oder Zählerspiegelung aktiv ist, Konfigurationsseiten nicht lesbar sind oder `UID` mit `E1` beginnt.
- Bei einer Schreibwiederholung wählt der Leser den Tag erneut aus und prüft den anderen Kanal
  erneut. `GET_VERSION`, Seiten 0 bis 3, Sperrseiten und Konfigurationsseiten müssen der ersten Prüfung entsprechen. Der Datenbereich muss die geprüften Daten mit den bisher geschriebenen Seiten enthalten. Die zu wiederholende Seite muss ihre alten oder ihre neuen Daten enthalten. Andernfalls gilt der Tag als ein anderer.
- Der Leser beschreibt nur Seiten 4 bis 127. Damit ist der Datensatz bei beiden Typen auf 496 Byte begrenzt.
  Seiten 0 bis 3, Sperrbytes, Konfigurationsseiten und Passwortseiten werden nie beschrieben.
- Ohne `OVERWRITE=1` lehnt der Leser Tags mit vorhandenen Daten ab. Leer bedeutet,
  dass bis zum Abschluss-TLV nur NULL-TLVs, Sperr- und Speichersteuerungs-TLVs mit einem ein Byte breiten Längenfeld mit dem Wert 3 oder leere NDEF-Nachrichten-TLVs vorkommen. Außerdem darf sich der Tag nicht als OpenSpool auswerten lassen. Die Prüfung liest den gesamten im Capability Container angegebenen Datenbereich, 496 Byte bei NTAG215 und 872 Byte bei NTAG216, obwohl sie nur Seiten 4 bis 127 beschreibt.
- Vor dem ersten Schreiben wertet der Leser den neuen Datensatz zusammen mit den
  Seiten 0 bis 3 und den nachfolgenden Daten aus. Er leert zuerst Seite 4, schreibt dann Seiten 5 und folgende und zuletzt Seite 4. Für jeden geplanten Seitenschreibvorgang muss jede Mischung aus alten und neuen Bytes der Seite beim Auswerten wie bei einem normalen Lesevorgang (Seiten 0 bis 134) den alten Inhalt, keinen Inhalt oder den neuen Datensatz ergeben. Um Seite 4 zu leeren, verwendet der Leser die erste gültige Variante aus `03 00 FE 00`, `FE 00 00 00` oder `FE FE FE FE`. Besteht keine, lässt er die Seite bis zum Ende unverändert. Lässt sich der neue Datensatz nicht auswerten oder besteht keine Variante zum Leeren, endet der Auftrag mit unverändertem Tag.
- Der Leser liest jede geschriebene Seite zurück und prüft am Ende
  den gesamten Datensatz. Bricht ein Schreibvorgang mittendrin ab, auch mit einer teilweise geschriebenen Seite, lässt sich der Tag wie zuvor, als leer oder mit dem neuen Datensatz lesen. `filament_protocol_ndef` liest den Capability Container auf Seite 3 eines vollständigen Tag-Abbilds. Daher überspringt es ähnlich aussehende Bytes in `UID`. Es hält bei einem reservierten TLV-Typ sowie bei einem Sperr- oder Speichersteuerungs-TLV mit einer Länge ungleich 3 an. Es lehnt NDEF-Nachrichten ab, die über den Datenbereich des Capability Containers hinausreichen. Liegt die Nachricht innerhalb des Bereichs, reicht aber über die gelesenen Daten hinaus, liefert sie ihre vollständigen Datensätze. Bei einem normalen NTAG216-Lesevorgang passiert das bei mehr als 520 Byte.
- Ein WRITE-Frame wartet 25 ms auf die Antwort des Tags. Ein EEPROM-Schreibvorgang
  auf einem NTAG kann bis zu 10 ms dauern.
- Der Tag-Zugriff läuft im Leser-Thread zwischen normalen Lesevorgängen. Er ändert
  weder den Filamentkanal noch `CARD_EVENT_TIME`.

## Fehlerbehebung {#troubleshooting}

**Tag wird nicht erkannt:**
- Prüfe, ob es ein NTAG213/215/216 oder Mifare Classic 1K ist. Die U1-Hardware
  unterstützt keine ISO15693-Tags (OpenPrintTag).
- Platziere den Tag 1–3 cm von der Leserantenne entfernt.
- Bringe den Tag auf der Seite zum U1-Gehäuse an. Welche Seite das ist, hängt davon ab, auf welcher Druckerseite du die Spule einsetzt.
- Ein vorhandener Hersteller-Tag, etwa von Bambu Lab, stört meist das Lesen eines eigenen Tags. Du kannst den Hersteller-Tag mit Metallfolien-Klebeband abdecken.
- Tag manuell lesen: erst `FILAMENT_DT_UPDATE CHANNEL=<n>`, dann `FILAMENT_DT_QUERY CHANNEL=<n>`.
- Öffne bei OpenRFID-Problemen **Protokolle** in Fluidd und lade `openrfid.log` herunter.

**NTAG-Tags werden nicht gelesen:**
- Für NTAG213/215/216 brauchst du ForgeU1. Die Originalfirmware unterstützt
  nur Mifare Classic 1K im proprietären Snapmaker-Format.
- Ein NTAG213 hat einen Datenbereich von 144 Byte. Enthält er keinen lesbaren Datensatz,
  meldet der Tag trotzdem `CARD_UID`.
