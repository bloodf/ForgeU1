---
title: "Spoolman-Integration"
---

# Spoolman-Integration {#spoolman-integration}

Filamentdaten automatisch synchronisieren und Spulen mit [Spoolman](https://github.com/Donkie/Spoolman) verwalten.

> Wenn du die Integration zum ersten Mal einrichtest, folge der Anleitung
> [NFC-Tags und Spoolman einrichten](nfc_spoolman_setup.md).

## Funktionen {#what-it-provides}

- Findet eine Spoolman-Spule anhand ihrer ID oder der UID ihres RFID-Tags und übernimmt
  Hersteller, Material, Variante und Farbe für den Extruderkanal.
- Ordnet RFID-UIDs automatisch den Spulen zu. Liest der Drucker einen
  bekannten Tag, übernimmt er die Filamentdaten automatisch.
- Entfernt eine per Tag geladene Spule, wenn ein späterer Lesevorgang auf demselben Kanal
  keinen Tag findet. So bleiben weder die Anzeige noch die aktive Spulenzuordnung auf der entfernten Spule stehen. Eine Spule, die du ohne Tag auf dem Kanal mit `SET_SPOOL_ID` zugeordnet hast, bleibt erhalten. Das gilt auch, wenn ein Tag antwortet, sich aber nicht lesen lässt. Dafür gibt es die Einstellung **Spule bei fehlendem Tag entfernen** (`clear_missing_card` unter `[spoolman]` in `extended2.cfg`, standardmäßig aktiviert).
- Verfolgt die aktive Spule in Moonraker, damit Spoolman das verbleibende
  Filamentgewicht während des Drucks aktualisieren kann.
- Erfasst den Verbrauch in Millimetern pro Spulen-ID im Auftragsverlauf von Moonraker (`spool_usage` in `auxiliary_data`). Kanäle ohne zugewiesene Spule bleiben unberücksichtigt. Dieser Eintrag zieht in Spoolman kein zweites Mal Filament ab.

## Bildschirmfotos {#screenshots}

Der **Filament-Manager** (`/filament/`) gleicht je Kanal die offiziellen Tag-Daten, das manuell eingestellte Filament, die aktive Spoolman-Spule und die RFID-Rohdaten ab:

![Filament-Manager](screenshots/filament-manager.png)

## Aktivieren {#enabling}

Aktiviere die Integration in [Firmware Config](firmware_config.md) unter **Einstellungen > Integrationen > Spoolman-Integration**. Gib die Spoolman-URL einschließlich Schema und Port ein, etwa `http://192.168.1.100:7912`. Zum Ausschalten wähle dort **Deaktiviert**.

## Spule anlegen {#creating-a-spool}

Im Dialog **Spoolman** kannst du im Reiter **Anlegen** eine neue Spule für den erkannten Tag anlegen und direkt zuweisen. Der Reiter ist verfügbar, wenn dem Kanal noch keine Spule zugeordnet ist und der Tag eine UID meldet. Wechsle bei einem Kanal mit zugeordneter Spule zur Spulenzuweisung. Das Formular übernimmt Hersteller, Material, Farbe und weitere vorhandene Tag-Daten. Bei einem leeren Tag oder einem Tag eines Drittanbieters beginnt es mit den Standardwerten der Palette. Fülle das Formular dann von Hand aus. Die Firmware verknüpft den Tag über seine UID mit der neuen Spule. Filamentname und Dichte folgen dem ausgewählten Material, Untertyp und der Farbe, bis du die Werte selbst änderst. Das Formular verwendet dieselben Paletten wie **Benutzerdefiniert**. Durchmesser, Dichte und Temperaturen findest du unter **Erweitert**.

![Reiter „Anlegen“ mit den Daten des erkannten Tags](screenshots/filament-manager-spoolman-create-spool.png)

Beim Speichern prüft die Firmware die UID-Zuordnung erneut. Gehört der Tag inzwischen zu einer Spule, weist sie die vorhandene Spule zu und legt keine zweite an. Mit [nativen Tags](#card-uid-storage) verknüpft sie den Tag direkt nach dem Anlegen mit der neuen Spule. Andernfalls speichert sie ihn in `card_uids`.

## Spule zuweisen {#assigning-a-spool}

Die Schaltfläche **Spoolman** auf der Karte öffnet den Reiter **Zuweisen**. Dort siehst du die gespeicherten Tag-UIDs jeder Spule. Zuerst erscheint die bereits dem Extruder zugeordnete Spule. Unter **Vorgeschlagene Spulen** folgen Spulen mit demselben Hersteller, Material, derselben Variante und Farbe wie auf dem erkannten Tag. Hier kannst du einen zweiten Tag für eine Spule hinterlegen oder einen leeren Tag mit einer vorhandenen Spule verknüpfen. Wenn du mit dem Mauszeiger über die Spoolman-Kennzeichnung der Karte fährst, siehst du die gespeicherten UIDs der Spule.

![Reiter „Zuweisen“ mit der vorgeschlagenen Spule an erster Stelle](screenshots/filament-manager-spoolman-suggested-spools.png)

## Speicherort für Tag-UIDs {#card-uid-storage}

SpoolLink hält in einem von zwei Speichern fest, welcher RFID-Tag zu welcher Spule gehört. Die Einstellung **Spoolman-Tag-Speicher** findest du in Firmware Config, sobald die Spoolman-Integration aktiv ist. Native Tags sind experimentell.

- **Tag-UIDs** (Standard): Zusatzfeld `card_uids` der Spule. Funktioniert mit jeder
  Spoolman-Version und allen [unten](#apps) aufgeführten Apps.
- **Native Spoolman-Tags**: NFC-/RFID-Tags von Spoolman, sichtbar im Bereich
  **Tags** der Spule. Erfordert Spoolman ab v0.27.0 und eine App, die native Tags unterstützt. [Nicht unterstützte Apps](#not-supported-apps) finden die Spulen dann nicht mehr.

Beim Wechsel verschiebt die Firmware alle vorhandenen Verknüpfungen in den neuen Speicher und entfernt sie aus dem alten. Moonraker ist währenddessen angehalten. Tags, die bei mehreren Spulen hinterlegt sind oder sich nicht verschieben lassen, bleiben am bisherigen Speicherort und werden gemeldet. Korrigiere die Zuordnungen in Spoolman und wähle dann in Firmware Config unter Fehlerbehebung **Migration der Spoolman-Tags erneut ausführen**. Beim Wechsel zu nativen Tags entfällt ein `card_uids`-Eintrag, wenn der Tag bereits als nativer Tag bei einer anderen Spule hinterlegt ist. In diesem Fall ist der native Tag die neuere Zuordnung. Der Filament-Manager verwendet denselben Speicher.

Die Einstellung steht als `tag_store` (`card_uids` oder `native`) im Abschnitt `[spoolman]` von `extended2.cfg`. Wenn du sie von Hand änderst, wechselt der Speicher, ohne die Verknüpfungen zu verschieben.

## Tag-Zwischenspeicher {#card-cache}

SpoolLink speichert in `/oem/printer_data/config/extended/spoollink/<UID>.json` für jeden gelesenen Tag die zuletzt gefundene Spule. Es verwendet den Zwischenspeicher nur, wenn beim Lesen eines Tags keine Verbindung zu Spoolman besteht.

Einträge laufen ab, damit nicht mehr verwendete Tags nicht dauerhaft im Zwischenspeicher bleiben. Ein Eintrag wird entfernt, wenn er 14 Tage lang nicht geschrieben wurde.

**Für das Alter zählt die Uhr von Spoolman.** Die Druckeruhr kann falsch oder unsynchronisiert sein, etwa wenn NTP nicht erreichbar ist oder der Drucker keine batteriegepufferte Uhr hat. Dadurch würden Einträge zu früh oder gar nicht entfernt. Spoolman übermittelt seine Uhrzeit in jeder Antwort im Header `Date`. SpoolLink verwendet diese Zeit:

- Bei jedem erfolgreichen Lesevorgang überschreibt SpoolLink den Eintrag des Tags und setzt
  die Änderungszeit der Datei (`mtime`) auf die Zeit aus der Spoolman-Antwort. Schlägt das Setzen der Zeit fehl, schreibt SpoolLink den Eintrag trotzdem.
- Die erste Spoolman-Antwort eines neuen Tages nach der UTC-Zeit von Spoolman startet
  einen Bereinigungslauf. Dabei entfernt SpoolLink Einträge, die älter als 14 Tage sind. Sobald Klippy bereit ist, fragt SpoolLink die Zeit bei Spoolman ab (`GET /api/v1/info`), damit der erste Lauf nicht auf einen Lesevorgang warten muss. Danach startet der erste Lesevorgang mit Spoolman-Verbindung nach Mitternacht den nächsten Lauf. So wird auch ein Drucker bereinigt, der tagelang eingeschaltet bleibt.
- Ein laufender Bereinigungsvorgang wartet weder auf Spoolman noch auf einen Lesevorgang und läuft
  nie gleichzeitig mit dem Schreiben eines Zwischenspeichereintrags. Solange Spoolman nicht erreichbar ist, wird nichts entfernt. Ist Spoolman beim Start von Klippy nicht verfügbar, beginnt der erste Lauf beim ersten Lesevorgang, der Spoolman erreicht.
- Beim ersten Lauf nach einem Update setzt SpoolLink nur die `mtime` der vorhandenen Einträge auf
  die Spoolman-Zeit. Ihre 14 Tage beginnen damit neu. Die Markierungsdatei `.spoolman-time` im Zwischenspeicherverzeichnis hält das fest. Kann SpoolLink `mtime` eines Eintrags nicht setzen, überspringt es den Eintrag mit einer Warnung und fährt mit den übrigen fort.
- Fehlt in den Antworten ein verwendbarer `Date`-Header, weil ihn zum Beispiel ein Proxy
  entfernt, läuft kein Eintrag ab und der Zwischenspeicher bleibt erhalten.

Ist **Spoolman-Tag-Zwischenspeicher bereinigen** aktiviert (Standard), gleicht SpoolLink den Zwischenspeicher außerdem bei jeder Betriebsbereitschaft von Klipper mit Spoolman ab. Einträge mit geänderter Spule werden neu geschrieben. Einträge für Tags, die keiner aktiven Spule mehr zugeordnet sind, werden entfernt. Das kann etwa durch Archivieren der Spule oder Neuzuordnung des Tags passieren. So kann SpoolLink den Tag bei einem Spoolman-Ausfall nicht fälschlich einer alten Spule zuordnen. Tags, die bei mehreren Spulen hinterlegt sind, bleiben erhalten. Der Zwischenspeicher bleibt unverändert, wenn Spoolman nicht gelesen werden kann oder 1000 Spulen oder mehr zurückgibt. Die Einstellung heißt `cache_reconcile` und steht im Abschnitt `[spoolman]` von `extended2.cfg`.

Wurde ein Tag 14 Tage lang nicht gelesen, ist er nicht mehr im Zwischenspeicher. Ist Spoolman beim nächsten Lesen nicht erreichbar, kann SpoolLink den Tag offline nicht zuordnen.

## Filamentdaten {#filament-data}

SpoolLink übernimmt Hersteller, Material, Variante und Farben des Spoolman-Filaments für den Extruderkanal.

### Variante {#variant}

Das Filament-Zusatzfeld `variant` legt den Untertyp fest. Bei leerem Feld verwendet SpoolLink für Snapmaker-Filamente `Basic`. Bei anderen Herstellern bleibt der Untertyp leer. Mit `-` oder `none` bleibt der Untertyp auch bei Snapmaker-Filamenten leer.

Ist **Untertyp des Tags beibehalten** aktiviert (Standard), übernimmt SpoolLink bei leerem `variant` den Untertyp des gelesenen Tags, falls vorhanden. `variant`, `-` und `none` haben weiterhin Vorrang. Die Einstellung heißt `keep_tag_subtype` und steht im Abschnitt `[spoolman]` von `extended2.cfg`.

### Farben {#colors}

Der Drucker speichert bis zu 5 Farben. Weitere Farben eines Spoolman-Filaments lässt er weg.

Ist **Spoolman-Transparenz und Farbverläufe** aktiviert (Standard), übernimmt SpoolLink zwei weitere Werte:

- **Transparenz.** Spoolman speichert eine Farbe als `RRGGBB` oder `RRGGBBAA`, wobei
  die letzten beiden Stellen den Alphawert angeben. Dieser wird als `ALPHA` übernommen. Eine Farbe mit 6 Stellen ist deckend (`0xFF`). Da der Drucker nur einen Alphawert pro Filament speichert, verwendet er bei mehrfarbigem Filament den Alphawert der ersten Farbe.
- **Richtung bei mehrfarbigem Filament.** Das Spoolman-Feld `multi_color_direction` bestimmt
  `MULTI_MODE`: `1` (Farbverlauf) für `coaxial`, `0` (Segmente) für `longitudinal` oder wenn das Feld leer ist.

Ist die Funktion deaktiviert, ist `ALPHA` gleich `0xFF` und `MULTI_MODE` gleich `0`. Die Einstellung heißt `extended_colors` und steht im Abschnitt `[spoolman]` von `extended2.cfg`.

## Schutz vor doppelter Tag-Zuordnung {#duplicate-tag-guard}

Ein RFID-Leser kann den Tag der Spule im benachbarten Schacht erfassen. Ist **Schutz vor doppelten Spoolman-Tags** aktiviert (Standard), ignoriert SpoolLink einen Tag, der bereits einem anderen Druckkopf zugeordnet ist, und protokolliert eine Warnung. So wird die Spule des ersten Druckkopfs nicht zweimal zugewiesen. Nach einem Spulenwechsel wird der Tag wieder zugeordnet, sobald die Zuordnung am bisherigen Druckkopf aufgehoben ist. Die manuelle Spulenzuweisung bleibt möglich.

Der Schutz gilt für Zuordnungen durch SpoolLink. Klipper übernimmt die auf dem Tag selbst gespeicherten Filamentdaten ohne Filter.

Schalte den Schutz aus, wenn du dieselbe Spule per Tag mehreren Druckköpfen zuweisen willst. Die Einstellung heißt `duplicate_uid_guard` und steht im Abschnitt `[spoolman]` von `extended2.cfg`.

## Spule in Fluidd auswählen {#selecting-a-spool-in-fluidd}

Wenn du im Spoolman-Bereich von Fluidd oder Mainsail eine Spule auswählst, ändert sich die aktive Spule in Moonraker. Standardmäßig setzt SpoolLink sie auf die Spule des aktiven Druckkopfs zurück.

Mit **In Fluidd ausgewählte Spule zuweisen** (standardmäßig aus) weist SpoolLink die ausgewählte Spule wie bei `SET_SPOOL_ID` dem aktiven Druckkopf zu. Es übernimmt die Filamentdaten und verknüpft den Tag dieses Druckkopfs mit der Spule.

- Eine bereits einem Druckkopf zugewiesene Spule wird keinem weiteren Druckkopf zugewiesen.
- Das Entfernen der aktiven Spule hebt die Zuweisung am Druckkopf nicht auf. Verwende dafür
  `SET_SPOOL_ID SPOOL_ID=0` oder den Filament-Manager.
- Schlägt die Zuweisung fehl, wird wieder die Spule des Druckkopfs zur aktiven
  Spule. Die Fehlermeldung steht in `moonraker.log`.

Die Einstellung heißt `fluidd_assign` und steht im Abschnitt `[spoolman]` von `extended2.cfg`.

## Spoolman-Lagerort abgleichen {#location-mirroring}

Ist **Spoolman-Lagerort abgleichen** unter **Einstellungen > Integrationen** aktiviert (standardmäßig aus), hält SpoolLink den Lagerort jeder Spule in Spoolman mit dem Druckkopf synchron, an dem sie geladen ist:

- Beim Laden einer Spule in Extruder `T<n>` setzt SpoolLink ihren Lagerort in Spoolman auf
  `<printer> T<n>`. Das ersetzt auch einen zuvor manuell gesetzten Lagerort. Die Lagerortspalte in Spoolman und in Spoolman-Apps zeigt dann, wo die Spule steckt, selbst wenn OrcaSlicer geschlossen ist und der Drucker den Tag direkt liest.
- Beim Entladen löscht SpoolLink den Lagerort nur, wenn er noch diesen
  Druckkopf bezeichnet (`<printer> T<n>`). Manuell eingetragene Lagerorte wie „Schublade“, ein Regal oder der Schacht eines anderen Druckers bleiben beim Entladen erhalten.
- Aus `print_task_config.filament_spool_id` geht weiterhin verbindlich hervor,
  welche Spule zu welchem Druckkopf gehört. Der Abgleich schreibt nur in die Lagerortspalte von Spoolman. Schreibfehler werden protokolliert und unterbrechen die Zuweisung nicht.
- Sobald Spoolman wieder erreichbar ist, schreibt SpoolLink die Lagerorte der aktuell geladenen Spulen
  erneut. Eine inzwischen entladene Spule behält ihren alten Lagerort.

Standardmäßig dient der Hostname als Druckername. Gib beim Aktivieren einen anderen Namen ein oder lass das Feld leer, um wieder den Hostnamen zu verwenden. Der Name steht als `printer_name` unter `[spoolman]` in `extended2.cfg`. Der Abgleich läuft in Moonraker auf dem Drucker und erfasst daher RFID-Lesevorgänge, `SET_SPOOL_ID` und Zuweisungen aus OrcaSlicer. Das OrcaSlicer-Plugin u1control bietet dieselbe optionale Funktion ([bloodf/u1control#254](https://github.com/bloodf/u1control/pull/254)), führt sie aber nur aus, solange OrcaSlicer geöffnet ist.

## Apps {#apps}

ForgeU1 und Spoolman arbeiten mit mehreren OrcaSlicer-Plugins und ergänzenden Geräten zusammen (`u1control`, `spooler`, `orca_print_calculator`, `spoolancer`). Siehe [Begleit-Plugins und Werkzeuge](plugins.md).

Die folgenden Community-Apps unterstützen SpoolLink. Liest der Drucker einen Tag beim Laden des Filaments, kann er die zugehörige Spule automatisch ermitteln. Apps ohne native Spoolman-Tags stehen separat unter [Nicht unterstützte Apps](#not-supported-apps).

| App | Autor | Plattform | Liest | SpoolLink-Unterstützung | Ältere Spulen | Spoolman-Tags | Quellcode | Autor unterstützen |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolLink (Android)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | Android ([Releases](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest) oder aus dem Quellcode bauen) | OpenSpool, beliebige Tags per UID (NTAG, Mifare Classic) | Referenzimplementierung. Verknüpft Tags per UID mit Spulen und übernimmt Daten von OpenSpool-Tags. | ✅ (siehe Hinweise) | ✅ (siehe Hinweise) | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps) (GPL-3.0) | — |
| [SpoolLink (iOS)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | iOS (IPA unter [Releases](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest), Installation über AltStore oder ähnlich. Zum Bauen aus dem Quellcode brauchst du ein kostenpflichtiges Apple-Developer-Konto für die NFC-Berechtigung.) | OpenSpool, Tags per UID (nur NTAG, kein Mifare Classic unter iOS) | Referenzimplementierung. Verknüpft Tags per UID mit Spulen und übernimmt Daten von OpenSpool-Tags. | ✅ (siehe Hinweise) | ✅ (siehe Hinweise) | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps) (GPL-3.0) | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)) | OpenSpool, Bambu Lab, Snapmaker, QIDI, Anycubic, Elegoo, Creality (Hersteller-Tags lesen und Daten übernehmen, Bambu Lab und Creality brauchen je einen Schlüssel), beliebige Tags per UID zur Zuordnung | Verknüpft Tags mit Spulen. Legt Spulen an und verknüpft sie in einem Schritt. Unterstützt mehrere Tags pro Spule und die Zuordnung von Hersteller-Tags. | ✅ (siehe Hinweise) | ✅ (siehe Hinweise) | [GitHub](https://github.com/ni4223/SpoolPainter) (GPL-3.0) | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![USA](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![EU](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![Weltweit](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Snapmaker-Empfehlungscode: `ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS ([TestFlight-Beta](https://testflight.apple.com/join/Y4BmejQk) oder aus dem Quellcode bauen) | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE, andere Tags per UID (auch Mifare Classic) | Verknüpft Tag-UIDs mit Spulen. Bei Mifare Classic und anderen Tags, deren Inhalt die App nicht lesen kann, genügt die UID. | – | ✅ (siehe Hinweise) | [GitHub](https://github.com/marko-p/SpoolKid) (AGPL-3.0, siehe Hinweise) | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) |
| [Spool Studio](https://github.com/GeorgHo/SpoolStudio) | [GeorgHo](https://github.com/GeorgHo) | Android ([Releases](https://github.com/GeorgHo/SpoolStudio/releases/latest)) | OpenSpool, Bambu Lab (mit eigenem Schlüssel), ältere Spool-Studio-Tags (zur Konvertierung), beliebige Tags per UID | Verknüpft Tags über die NFC-UID mit Spulen. Schreibt Paxx12-kompatible OpenSpool-Tags und zeigt den vom Drucker gemeldeten Druckkopfstatus. | ✅ (siehe Hinweise) | ✅ (siehe Hinweise) | [GitHub](https://github.com/GeorgHo/SpoolStudio) (MIT) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/georgho) |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS ([App Store](https://apps.apple.com/us/app/filaspool/id6762657898)), Android ([Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)) | OpenSpool, OpenPrintTag, OpenTag3D | Verknüpft Tags beim Schreiben und Lesen per UID mit Spulen, in `card_uids` und ab Spoolman 0.27.0 auch als native Spoolman-Tags. Schreibt Paxx12-kompatible OpenSpool-Tags. Unterstützt mehrere Tags pro Spule. Bei Wiederverwendung für eine andere Spule wird die UID verschoben. | ✅ (siehe Hinweise) | ✅ laut Autor (siehe Hinweise) | Geschlossener Quellcode | — |

### Nicht unterstützte Apps {#not-supported-apps}

Diese Apps unterstützen keine nativen Spoolman-Tags und speichern die Verknüpfungen nur in `card_uids`. Sie funktionieren nur, solange der [Speicherort für Tag-UIDs](#card-uid-storage) auf **Tag-UIDs** (Standard) steht. Nach dem Wechsel zu **Native Spoolman-Tags** finden sie die Spulen nicht mehr.

| App | Autor | Plattform | Liest | SpoolLink-Unterstützung | Ältere Spulen | Spoolman-Tags | Quellcode | Autor unterstützen |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolTagger](https://codeberg.org/NiftyBits/SpoolTagger) | [NiftyBits](https://codeberg.org/NiftyBits) | Windows, Linux (Desktop, USB-NFC-Leser ACR122U, [Releases](https://codeberg.org/NiftyBits/SpoolTagger/releases/latest)) | OpenSpool (NTAG), Mifare Classic nur per UID | Verknüpft Tags mit Spulen (bis zu 2 Tags pro Spule) | ✅ (siehe Hinweise) | **Nicht unterstützt**, nur `card_uids` | [Codeberg](https://codeberg.org/NiftyBits/SpoolTagger) (MIT) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/NiftyBits) |
| [3DMRP](https://github.com/MKloberg/3dmrp) | [MKloberg](https://github.com/MKloberg) | Selbst gehostet (Windows, [Releases](https://github.com/MKloberg/3dmrp/releases/latest)), mobil über Chrome auf Android | Beliebige Tags per UID (Auswahl per Web NFC, ohne Auswertung des Inhalts) | Druckfarmverwaltung. Verknüpft Tags mit Spulen und erlaubt die Auswahl per NFC. Steuert auch AFC-Kanäle und spiegelt den U1-Touchscreen. | – (siehe Hinweise) | **Nicht unterstützt**, nur `card_uids` | [GitHub](https://github.com/MKloberg/3dmrp) (Quellcode ohne Lizenz) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/mkloberg) |

### Hinweise zu den Apps {#app-notes}

- **Ältere Spulen** bedeutet, dass die App ältere Tags in SpoolLink-Verknüpfungen überführt,
  damit Spulen mit Tags aus der Zeit vor SpoolLink weiterhin erkannt werden:
  - **SpoolLink-Apps** (Android und iOS): Enthält ein gelesener Tag ein
    OpenSpool-Feld `spool_id`, wird er automatisch mit dieser Spule verknüpft.
  - **SpoolPainter**: Enthält ein gelesener Tag ein OpenSpool-Feld `spool_id`,
    findet die App seine Spule und bietet an, ihn erneut zuzuordnen.
  - **SpoolTagger**: Migriert beim Start die gesamte Spoolman-Bibliothek
    in einem Durchgang.
  - **FilaSpool**: Liest OpenSpool-, OpenPrintTag- und OpenTag3D-Tags. Enthält
    ein gelesener Tag ein Feld `spool_id`, das zu einer der mit Spoolman
    verknüpften Spulen gehört, hinterlegt die App seine UID bei dieser Spule. Ältere Tags
    müssen daher nicht neu beschrieben werden. Bei Tags ohne `spool_id`
    (auch OpenTag3D) liest die App die Filamentdaten, erstellt aber keine Verknüpfung.
  - **3DMRP**: Verwendet seit v0.8.1 das aktuelle Speicherformat. Ältere Verknüpfungen
    werden beim nächsten Lesen aktualisiert.
  - **Spool Studio**: V3 konvertiert nach Bestätigung Tags, die die App noch im eigenen
    Spulen-ID-Format aus der Zeit vor SpoolLink beschrieben hat. Die stabile V2 bleibt
    für ältere Firmware ohne SpoolLink verfügbar.
- **Spoolman-Tags** bedeutet, dass die App native NFC-/RFID-Tags von Spoolman
  ab v0.27.0 lesen und schreiben kann. Sie funktioniert damit auch, wenn der [Speicherort für Tag-UIDs](#card-uid-storage) auf **Native Spoolman-Tags** steht. Verwende in der App und am Drucker denselben Speicher, sofern unten nichts anderes steht. Der Drucker liest nur aus einem Speicher.
  - **SpoolLink-Apps** (Android und iOS): Ab v0.2.0 wählst du unter **Einstellungen →
    Tag-Speicher** zwischen **Tag-UIDs** (Standard) und **Native Spoolman-Tags**.
    Die App liest und schreibt nur im ausgewählten Speicher.
  - **SpoolPainter**: Ab v2.5.0 wählst du unter **Einstellungen → Spoolman-Tag-Speicher**
    zwischen **Tag-UIDs** (Standard) und **Native Spoolman-Tags**. Die App liest und
    schreibt nur im ausgewählten Speicher. Beim Wechsel kopiert sie die Verknüpfungen
    in den neuen Speicher und lässt die alten bestehen.
  - **SpoolKid**: Ab v0.24 hat jeder Speicher einen eigenen Schalter. Beim Lesen
    hat ein nativer Tag Vorrang. In den Einstellungen kannst du Verknüpfungen zwischen den Speichern kopieren.
    Ab v0.37 aktiviert die App den Speicher, aus dem der Drucker liest, und kopiert Verknüpfungen dorthin.
  - **Spool Studio**: Ab v3.1.0 verfügbar. Ab v3.1.3 kannst du pro Server
    beide Speicher (Standard, native Tags haben beim Lesen Vorrang), nur
    `card_uids` oder nur native Tags wählen. In den Einstellungen kannst du auch Verknüpfungen aus `card_uids`
    in native Tags kopieren.
  - **FilaSpool**: Schreibt ab Spoolman v0.27.0 in beide Speicher und
    funktioniert somit mit beiden Druckereinstellungen. Das gibt der Autor an.
    Der Quellcode ist geschlossen, daher ließ sich die Angabe nicht überprüfen.
- **Quellcode**: Außer bei FilaSpool ist der Quellcode der jeweils aktuellen
  Version öffentlich.
  - **SpoolKid**: Bis v0.9 unter MIT quelloffen, danach privat weiterentwickelt.
    Seit v0.34 (November 2026) ist der Quellcode wieder öffentlich, jetzt unter AGPL-3.0.
  - **3DMRP**: Das Repository ist öffentlich, enthält aber keine Lizenzdatei.
- Auf Android bietet 3DMRP einen mobilen NFC-Client für Chrome (Web-NFC-API).
  Der Druckfarmserver selbst läuft nur unter Windows.
- Apps, die Filamentdaten wie Material, Farbe und Temperaturen auf Tags schreiben,
  findest du unter [RFID-Formate und Aufbau des Lesers](design/rfid.md#apps).

## Externe Leser {#external-readers}

Externe Leser aus der Community melden erkannte Tags über denselben Webhook `filament_detect/set` wie die eingebauten Leser. Damit Spoolman eine Spule anhand der UID findet, muss der Leser die UID für jeden erkannten Tag melden, auch wenn er dessen Inhalt nicht lesen kann. [OpenRFID](design/rfid.md#enabling-openrfid) meldet in diesem Fall ebenfalls nur die UID. Ein Aufruf ohne `info` behält den Tag des Schachts bei. Um den Schacht zu leeren, sende leere Werte für `info` und `"clear": 1`. Siehe [Verhalten beim Setzen](design/filament_detect.md#set-semantics).

| Projekt | Autor | SpoolLink-Unterstützung | Quellcode | Autor unterstützen |
|---------|--------|--------------------|--------|---------------------|
| Extern, wasikuss: [snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | Teilweise. Meldet einen Tag nur, wenn seine Nutzdaten gültiges OpenSpool-JSON sind. Unlesbare oder leere Tags und Tags im Herstellerformat werden nicht gemeldet. Ihre Spulen lassen sich daher nicht anhand der UID finden. | [GitHub](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) (MIT) | — |
| Extern, baze: [snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | Vollständig. Meldet standardmäßig die UID jedes erkannten Tags (Modus „nur UID“). Optional liest und sendet er auch OpenSpool-Metadaten. In diesem Modus überspringt er Tags ohne gültige OpenSpool-Daten. | [GitLab](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) (CC BY-NC 4.0) | — |

Hardware und Einrichtung beider Leser sind unter [RFID-Formate und Aufbau des Lesers](design/rfid.md#readers) beschrieben.

## G-Code-Befehle {#gcode-commands}

### `SET_SPOOL_ID` {#set_spool_id}

Weist einem Extruderkanal eine Spoolman-Spule zu. Der Befehl liest die RFID-UID des Kanals, verknüpft den Tag mit der Spule, damit der nächste Lesevorgang sie automatisch findet, und übernimmt die Filamentdaten für den Kanal:

```
SET_SPOOL_ID LANE=E0 SPOOL_ID=5
```

| Parameter | Standard | Beschreibung |
|-----------|---------|-------------|
| `LANE` | — | Kanalname, etwa `E0`. Ist [AFC-Lite](afc-lite.md) aktiv, löst es den Namen auf. Andernfalls wird der Kanal aus dem Namen selbst abgeleitet. |
| `CHANNEL` | — | Index des Extruderkanals (`0`–`3`), anstelle von `LANE` |
| `SPOOL_ID` | `0` | Spoolman-Spulen-ID. `0` hebt die Zuweisung und die Verknüpfung des Tags mit Spoolman auf, damit der nächste Lesevorgang die Spule nicht erneut zuweist. |

Das Makro gehört zur Spoolman-Integration und steht damit bei aktivem Spoolman mit oder ohne AFC-Lite zur Verfügung. Ist AFC-Klipper-Add-On installiert (`AFC_utils.py` in Klippers `extras`), wird das Makro ausgelassen, weil dieses Add-on sein eigenes `SET_SPOOL_ID` mitbringt.

Der G-Code-Befehl wartet auf laufende Befehle, etwa das Laden von Filament. Der [Endpunkt für die Zuweisung](#assign-endpoint) wartet nicht.

## Endpunkt für die Zuweisung {#assign-endpoint}

`POST /server/spoollink/assign` (JSON-RPC `server.spoollink.assign`) hat dieselbe Funktion wie `SET_SPOOL_ID` und kommt ohne G-Code aus. Der Endpunkt funktioniert daher auch, während ein Extruder Filament lädt. Der Filament-Manager verwendet ihn.

```bash
curl -s http://<host>/server/spoollink/assign \
  -H 'Content-Type: application/json' \
  -d '{"channel": 0, "spool_id": 5}'
```

| Parameter | Standard | Beschreibung |
|-----------|---------|-------------|
| `channel` | — | Index des Extruderkanals (`0`–`3`) |
| `spool_id` | — | Spoolman-Spulen-ID. `0` hebt die Zuweisung und die Verknüpfung des Tags auf. |
| `card_uid` | `""` | RFID-UID in Hexadezimaldarstellung. Ist das Feld leer, verwendet der Endpunkt den Tag des Kanals. |

Nach der Zuweisung antwortet der Endpunkt mit `channel`, `spool_id` und dem verwendeten `card_uid` oder mit einem Fehler. Anders als `SET_SPOOL_ID SPOOL_ID=0` setzt das Aufheben der Zuweisung die Flusskalibrierung des Extruders nicht zurück.

Die Spule muss vorhanden sein. Gibt Spoolman die angeforderte Spule nicht zurück, übernimmt der Endpunkt nichts, auch wenn der Tag mit einer anderen Spule verknüpft ist.

## Protokoll für verlorene Spulenzuweisungen {#spool-drop-log}

Aktiviere **Verlorene Spoolman-Spulenzuweisungen protokollieren** (`log_spool_drops` im Abschnitt `[spoolman]` von `extended2.cfg`, standardmäßig aus), um die Ursache einer verlorenen Zuweisung zu finden. Wechselt die Spulen-ID eines Druckkopfs zu `0`, auch über einen Klipper-Neustart hinweg, schreibt die Firmware eine Zeile nach `moonraker.log`:

```
[spoollink] spool drop: {"ch": 0, "spool_id": 5, "CARD_UID": "04A1B2C3", "SKU": 0, "CARD_EVENT_TIME": 812.4, "klippy_ready": true, "spoolman_connected": true}
```

`ch` ist der Kanal (`0`–`3`) und `spool_id` die zuvor zugewiesene Spule. Die übrigen Werte stammen vom Zeitpunkt, zu dem die Zuweisung verloren ging.

## Fehlerbehebung {#troubleshooting}

### Live-Aktualisierungen von Spoolman funktionieren in Fluidd nicht {#live-updates-from-spoolman-do-not-work-in-fluidd}

Fluidd meldet „Live updates from Spoolman aren't working“ und Spoolman protokolliert `Refused a websocket handshake from an untrusted origin`. Für Live-Aktualisierungen verbindet sich der Browser direkt mit Spoolman. Spoolman verweigert dabei Anfragen von Seiten, die unter einer anderen Adresse bereitgestellt werden.

Setze in der Umgebung von Spoolman `SPOOLMAN_CORS_ORIGIN` auf die Adresse, unter der du Fluidd oder Mainsail öffnest, einschließlich `http://`. Starte Spoolman danach neu. Trenne mehrere Adressen durch Kommas:

```yaml
environment:
  - SPOOLMAN_CORS_ORIGIN=http://u1.local,http://192.168.1.50
```

`SPOOLMAN_CORS_ORIGIN=*` erlaubt jede Adresse. So kann jede besuchte Website deine Spoolman-Daten lesen und ändern. Verwende diese Einstellung nur in einem vertrauenswürdigen Netzwerk. Siehe [#703](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/703).

## Bekannte Konflikte {#known-conflicts}

- **Übrig gebliebene Spoolman-Makros aus der Zeit vor SpoolLink.** Wenn du Spoolman vor dem Wechsel
  zu SpoolLink von Hand eingebunden hattest, etwa mit einem Klipper-Include aus der Community nach Art von `spoolman_multi_tool` mit `CHANGE_SPOOL` und verwandten Makros, steht diese Datei mit der Integration in Konflikt. Klipper kann dann mit einer Fehlermeldung wie dieser beim Start abbrechen:

  ```
  [Errno 2] No such file or directory: '/printer_data/config/variables.cfg'
  ```

  Benenne das alte Include um, etwa mit der Endung `.bak`, oder entferne es, bevor du Spoolman hier aktivierst. Ein gemeldeter Fall samt Abhilfe steht in [#567](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/567#issuecomment-5118303479).

## Einschränkungen {#limitations}

- Spoolman muss vom Drucker aus über HTTP erreichbar sein.
- Zum Anlegen von Spulen und zur RFID-Zuweisung braucht die Integration die aktuelle v1-API von Spoolman.
- Die Prüfung der UID-Zuordnung verwendet wie SpoolLink höchstens 1000 Spulen.
- Ein gelesener Tag ohne Spulenzuordnung wird nur in
  `moonraker.log` vermerkt. In der Klipper-Konsole erscheint kein Hinweis.

Datenformat, Zusatzfelder und Zusammenspiel der Komponenten findest du in den [Entwurfsnotizen](design/spoolman.md). Wie der AFC-Kanalstatus `spool_id` anzeigt, steht unter [AFC-Lite](afc-lite.md).
