---
title: "Unterstützung für externes RFID"
---

# Unterstützung für externes RFID {#external-rfid-support}

Dieses Dokument legt die Schnittstelle zur externen RFID-Integration in ForgeU1 fest. Informationen zum Build und zur Arbeit mit Overlays findest du unter [Aus dem Quellcode bauen](../development.md).

## Felder von `filament_detect` {#filament_detect-fields}

Das Objekt `filament_detect` enthält den Filamentstatus je Kanal in `FILAMENT_INFO_STRUCT`. Dieselben Feldnamen werden:

- von `GET /printer/objects/query?filament_detect` unter `result.status.filament_detect.info[channel]` zurückgegeben
- von `POST /printer/filament_detect/set` im Objekt `info` angenommen (beschreibbare Teilmenge, unbekannte Schlüssel werden abgelehnt)

Beschreibbare Felder:

| Feld | Typ | Zulässige Werte oder Format | Hinweise |
|---|---|---|---|
| `VENDOR` | `string` | Beliebige Zeichenfolge | |
| `MAIN_TYPE` | `string` | `PLA`, `PETG`, `ABS`, `TPU`, `PVA`, `ASA`, `PA`, `PA-CF`, `PA-GF`, `PC`, `PETG-CF`, `PLA-CF`, `PEBA`, `TPE`, `PAHT-CF`, `PA6-CF`, `PA6-GF`, `ASA-CF` | Andere Werte werden akzeptiert, sind aber keinem RFID-Protokoll zugeordnet |
| `SUB_TYPE` | `string` | `Basic`, `Matte`, `SnapSpeed`, `Silk`, `Support`, `HF`, `95A`, `95A HF` | Andere Werte werden akzeptiert, sind aber keinem RFID-Protokoll zugeordnet |
| `RGB_1` | `int` | RGB-Wert als Ganzzahl | |
| `RGB_2` | `int` | RGB-Wert als Ganzzahl | Beim Lesen muss `COLOR_NUMS` >= 2 sein |
| `RGB_3` | `int` | RGB-Wert als Ganzzahl | Beim Lesen muss `COLOR_NUMS` >= 3 sein |
| `RGB_4` | `int` | RGB-Wert als Ganzzahl | Beim Lesen muss `COLOR_NUMS` >= 4 sein |
| `RGB_5` | `int` | RGB-Wert als Ganzzahl | Beim Lesen muss `COLOR_NUMS` >= 5 sein |
| `MULTI_MODE` | `int` | `0` = Segmente, `1` = Verlauf | Anzeigemodus für mehrfarbiges Filament (Snapmaker-Werte), gemeldet als `filament_color_multi[channel].mode` |
| `ALPHA` | `int` | Ganzzahl von 0 bis 255 | |
| `HOTEND_MIN_TEMP` | `int` | Ganzzahl | |
| `HOTEND_MAX_TEMP` | `int` | Ganzzahl | |
| `BED_TEMP` | `int` | Ganzzahl | |
| `CARD_UID` | `list[int]` | Array von Bytewerten als Ganzzahlen | Zeigt unabhängig von den Filamentdaten an, ob ein physischer Tag vorhanden ist |
| `CARD_TYPE` | `string` | `NTAG`, `M1` | Hardwaretyp des Tags, unabhängig von den Filamentdaten |
| `SKU` | `int` | Ganzzahl | |

Schreibgeschützte Felder (werden bei Abfragen zurückgegeben, aber von `set` nicht angenommen):

| Feld | Hinweise |
|---|---|
| `ARGB_COLOR` | Abgeleitet: `(ALPHA << 24) \| RGB_1` |
| `OFFICIAL` | `true`, wenn `info` mindestens ein anderes Filamentfeld als `CARD_UID` enthält |
| `CARD_EVENT_TIME` | `float`, `self.reactor.monotonic()` zum Zeitpunkt, zu dem `filament_detect/set` oder ein nativer M1/NTAG-Lesevorgang den Kanaleintrag zuletzt geschrieben hat |
| `MANUFACTURER` | |
| `VERSION` | |
| `TRAY` | |
| `COLOR_NUMS` | Abgeleitet: Anzahl der übergebenen `RGB_x`-Felder (mindestens 1) |
| `DIAMETER` | |
| `WEIGHT` | |
| `LENGTH` | |
| `DRYING_TEMP` | |
| `DRYING_TIME` | |
| `BED_TYPE` | |
| `FIRST_LAYER_TEMP` | |
| `OTHER_LAYER_TEMP` | |
| `MF_DATE` | |
| `RSA_KEY_VERSION` | |

## API-Vertrag: `filament_detect/set` {#api-contract-filament_detectset}

Endpunkt:

- `POST /printer/filament_detect/set`

Aufbau der Anfrage:

```json
{
  "channel": 0,
  "info": {
    "VENDOR": "Generic",
    "MAIN_TYPE": "PLA",
    "SUB_TYPE": "Basic",
    "RGB_1": 16737792,
    "ALPHA": 255,
    "HOTEND_MIN_TEMP": 200,
    "HOTEND_MAX_TEMP": 220,
    "BED_TEMP": 55,
    "CARD_UID": [161, 178, 195, 212],
    "SKU": 12345
  }
}
```

| Feld | Pflicht | Typ | Zulässige Werte |
|---|---|---|---|
| `channel` | Ja | `int` | `0..3` |
| `info` | Nein | `object` | Siehe Verhalten beim Setzen weiter unten |
| `clear` | Nein | `int` oder `bool` | `0` (Standard) oder `1`. Mit `1` und ohne Filamentfelder wird der Schacht auch in `print_task_config` geleert |

Antwort:

- Erfolg: `{"state": "success"}`
- Fehler: `{"state": "error", "message": "..."}`

### Verhalten beim Setzen {#set-semantics}

Der Endpunkt hat vier Modi, abhängig von den Filamentfeldern in `info`. `CARD_UID` ist davon unabhängig und kann in jedem Modus angeben, dass ein physischer Tag vorhanden ist, auch wenn er keine Filamentdaten enthält:

| Modus | Inhalt von `info` | `OFFICIAL` | Aktualisierung |
|---|---|---|---|
| Vollständige Aktualisierung | Mindestens ein Filamentfeld (± `CARD_UID`) | `true` | Ruft `_filament_info_update` auf und spiegelt `print_task_config` |
| Tag vorhanden, keine Daten | Nur `CARD_UID` | `false` | Direkte Zuweisung, `print_task_config` bleibt unverändert |
| Keine Filamentdaten | Leer (`{}`) | `false` | Direkte Zuweisung. Filamentfelder werden auf die Standardwerte von `FILAMENT_INFO_STRUCT` zurückgesetzt. `print_task_config` bleibt unverändert |
| Kein Tag gelesen | Fehlt | unverändert oder `false` | Solange der Schacht einen Wert ungleich null für `CARD_UID` enthält, wird nur `state` auf Leerlauf gesetzt. Der Eintrag bleibt erhalten. Sonst gilt dasselbe wie bei leerem `info` |

`clear: 1` ändert die letzten drei Modi. Ist der Schacht in `print_task_config` als offiziell markiert, wird `_filament_info_update` aufgerufen, um ihn auch dort zu leeren. Manuell gesetztes Filament gilt nicht als offiziell und wird nie entfernt. Mit `clear: 1` und ohne `info` wird der Eintrag selbst dann gelöscht, wenn er `CARD_UID` enthält.

Um einen Schacht zu leeren, muss ein Lesegerät `clear: 1` senden:

```json
{"channel": 0, "info": {}, "clear": 1}
```

Findet ein Lesegerät keinen Tag, lässt es `info` weg. Ein fehlgeschlagener Lesevorgang entfernt keinen zuvor gelesenen Tag. Der Eintrag wird beim Entfernen des Filaments mit `FILAMENT_DT_CLEAR` oder durch einen Aufruf mit leerem `info` oder `clear: 1` gelöscht.

`CARD_UID` und `CARD_TYPE` werden entfernt, bevor `has_params` berechnet wird. Sie fließen daher nie in `OFFICIAL` ein. `CARD_TYPE` wird beim Lesen der Hardware automatisch gesetzt (`NTAG` über `filament_protocol_ndef`, `M1` über `filament_protocol`).

`channel` bezeichnet normalerweise den Zieldruckkopf. Wenn die optionale RFID-Halterzuordnung für einen externen Leser aktiv ist, bezeichnet das Feld den physischen Halter. Vor der Aktualisierung des Filamentstatus wird es dem konfigurierten Druckkopf zugeordnet. Der externe Standardmodus bleibt für bestehende API-Clients unverändert.

## OpenRFID-Integration {#openrfid-integration}

OpenRFID ruft `filament_detect/set` über Moonraker auf. Den Transport wählst du mit `[components] openrfid_transport` in `extended2.cfg` oder unter **OpenRFID-Moonraker-Transport** in [Firmware Config](../firmware_config.md):

| Wert | Exporter | Konfigurationsdateien | Mit Moonrakers `force_logins` |
|---|---|---|---|
| `socket` (Standard) | `moonraker_socket_exporter`, JSON-RPC `printer.filament_detect.set` auf `/oem/printer_data/comms/moonraker.sock` | `openrfid_u1_socket.cfg`, `openrfid_u1_{vendor,generic}_socket.cfg` | Funktioniert, der Socket erfordert keine Anmeldung |
| `http` (veraltet) | `webhook_exporter`, `POST http://localhost/printer/filament_detect/set` | `openrfid_u1_http.cfg`, `openrfid_u1_{vendor,generic}_http.cfg` | Wird mit 401 abgelehnt |

Beide Wege senden dieselben Daten. Wenn ein Exporter-Abschnitt in `openrfid_user.cfg` nur einzelne Schlüssel eines obigen Abschnitts überschreibt, muss er den Abschnittsnamen des gewählten Transports verwenden, etwa `[moonraker_socket_exporter success_exporter]`.

Exporter:

| Exporter | Ereignis | Nutzdaten | Wirkung |
|---|---|---|---|
| `parse_error_exporter` | `tag_parse_error` | `{"channel": N, "info": {"CARD_UID": [...]}}` | Setzt nur die UID. Erfasst die Hardware-UID auch dann, wenn sich die Nutzdaten des Tags nicht dekodieren lassen |
| `not_present_exporter` | `tag_not_present` | `{"channel": N}` | Kein Tag gelesen. Beendet die Erkennung und behält den bereits für den Schacht gespeicherten Tag bei |
| `success_exporter` | `tag_read` | `{"channel": N, "info": {...}}` | Vollständige Aktualisierung mit den Filamentdaten des Tags |

Beim Lesen auf Anfrage zählt eine leere UID als Versuch ohne erkannten Tag. Sind alle Versuche aufgebraucht, meldet OpenRFID `TAG_NOT_PRESENT`.

`success_exporter` sendet `MULTI_MODE` `1`, wenn der Prozessor `color_mode` `gradient` meldet, sonst `0`. Patch `05-openspool-gradient-color-mode.patch` ergänzt `color_mode` und das Lesen von `color_type` und `additional_color_hexes` im OpenSpool-Prozessor von OpenRFID. Patch `19-snapmaker-color-mode.patch` ergänzt `color_mode` im Snapmaker-Prozessor: Bei Snapmaker-M1-Tags ergibt `MULTI_MODE` `0` den Wert `segment`, jeder andere Wert `gradient`. Die anderen Prozessoren melden `0`.

## Eingabe im OpenSpool U1 Extended Format {#openspool-u1-extended-format-input}

Diese Firmware verwendet die OpenSpool-Variante **OpenSpool U1 Extended Format**.

Minimale Nutzdaten:

```json
{
  "protocol": "openspool",
  "type": "PLA",
  "color_hex": "#FF6600"
}
```

Erweiterte Nutzdaten:

```json
{
  "protocol": "openspool",
  "version": "1.0",
  "brand": "Generic",
  "type": "PLA",
  "subtype": "Basic",
  "color_hex": "#FF6600",
  "additional_color_hexes": ["00FF00"],
  "alpha": 255,
  "min_temp": 200,
  "max_temp": 220,
  "bed_min_temp": 55,
  "bed_max_temp": 60,
  "diameter": 1.75,
  "weight": 1000
}
```

Feldzuordnung für OpenSpool U1 Extended:

| OpenSpool-Feld | `filament_detect/set.info` | Zielfeld in `print_task_config` | Regel |
|---|---|---|---|
| `brand` | `VENDOR` | `filament_vendor[channel]` | Zeichenfolge unverändert übernehmen |
| `type` | `MAIN_TYPE` | `filament_type[channel]` | Großbuchstaben empfohlen |
| `subtype` | `SUB_TYPE` | `filament_sub_type[channel]` | Zeichenfolge unverändert übernehmen |
| `color_hex` | `RGB_1` | `filament_color_rgba[channel]` | In `RRGGBB` normalisieren und in eine Ganzzahl umwandeln. Der Alphakanal wird später angehängt |
| `alpha` | `ALPHA` | `filament_color_rgba[channel]` | Ganzzahl unverändert übernehmen. Mit `RGB_1` zu `RRGGBBAA` kombiniert |
| `min_temp` | `HOTEND_MIN_TEMP` | `N/A` | Nur in `filament_detect` gespeichert |
| `max_temp` | `HOTEND_MAX_TEMP` | `N/A` | Nur in `filament_detect` gespeichert |
| `bed_min_temp`/`bed_max_temp` | `BED_TEMP` | `N/A` | Zu einer Druckbetttemperatur zusammengefasst |
| `protocol` | `N/A` | `N/A` | Nur zur Validierung beim Einlesen |
| `version` | `N/A` | `N/A` | Kein Feld am Endpunkt |
| `additional_color_hexes` | `RGB_2`..`RGB_N` | `N/A` | Auf `RGB_2`..`RGB_5` abgebildet. `COLOR_NUMS` wird aus der Gesamtzahl der Farben abgeleitet |
| `color_type` | `MULTI_MODE` | `filament_color_multi[channel].mode` | Werte von OrcaSlicer werden in Snapmaker-Werte umgewandelt: `0` (Verlauf) wird zu `1`, `1` oder ein fehlender Wert (Standard) wird zu `0` |
| `diameter` | `N/A` | `N/A` | Kein Feld am Endpunkt |
| `weight` | `N/A` | `N/A` | Kein Feld am Endpunkt |

### Beispiel {#example}

Ursprüngliche Nutzdaten in OpenSpool U1 Extended:

```json
{
  "protocol": "openspool",
  "version": "1.0",
  "brand": "Generic",
  "type": "PLA",
  "subtype": "Basic",
  "color_hex": "#3366CC",
  "alpha": 128,
  "min_temp": 205,
  "max_temp": 225,
  "bed_min_temp": 55,
  "bed_max_temp": 60
}
```

Aufruf 1 (Umwandlung und Schreiben durch externe Bridge oder Client):

```bash
curl -s http://<host>/printer/filament_detect/set \
  -H 'Content-Type: application/json' \
  -d '{
    "channel": 0,
    "info": {
      "VENDOR": "Generic",
      "MAIN_TYPE": "PLA",
      "SUB_TYPE": "Basic",
      "RGB_1": 3368652,
      "ALPHA": 128,
      "HOTEND_MIN_TEMP": 205,
      "HOTEND_MAX_TEMP": 225,
      "BED_TEMP": 55
    }
  }'
```

Antwort auf Aufruf 1:

```json
{
  "state": "success"
}
```

Aufruf 2 (`filament_detect` lesen):

```bash
curl -s 'http://<host>/printer/objects/query?filament_detect'
```

Antwort auf Aufruf 2 (relevanter Ausschnitt):

```json
{
  "result": {
    "status": {
      "filament_detect": {
        "info": [
          {
            "VENDOR": "Generic",
            "MAIN_TYPE": "PLA",
            "SUB_TYPE": "Basic",
            "RGB_1": 3368652,
            "ALPHA": 128,
            "ARGB_COLOR": 2150852300,
            "HOTEND_MIN_TEMP": 205,
            "HOTEND_MAX_TEMP": 225,
            "BED_TEMP": 55,
            "OFFICIAL": true
          }
        ]
      }
    }
  }
}
```

Aufruf 3 (`print_task_config` lesen):

```bash
curl -s 'http://<host>/printer/objects/query?print_task_config'
```

Antwort auf Aufruf 3 (relevanter Ausschnitt):

```json
{
  "result": {
    "status": {
      "print_task_config": {
        "filament_vendor": ["Generic"],
        "filament_type": ["PLA"],
        "filament_sub_type": ["Basic"],
        "filament_color_rgba": ["3366CC80"],
        "filament_official": [true]
      }
    }
  }
}
```

Umwandlung in diesem Beispiel:

| Quelle | Umgewandelter Wert | Zielfeld |
|---|---|---|
| `brand = "Generic"` | `VENDOR = "Generic"` | `filament_detect.info[0].VENDOR` |
| `type = "PLA"` | `MAIN_TYPE = "PLA"` | `filament_detect.info[0].MAIN_TYPE` |
| `subtype = "Basic"` | `SUB_TYPE = "Basic"` | `filament_detect.info[0].SUB_TYPE` |
| `color_hex = "#3366CC"` | `RGB_1 = 3368652` | `filament_detect.info[0].RGB_1 = 3368652` |
| `alpha = 128` | `ALPHA = 128` | `filament_detect.info[0].ALPHA = 128` |
| abgeleitet | `ARGB_COLOR = (0x80 << 24) \| 0x3366CC` | `filament_detect.info[0].ARGB_COLOR = 2150852300` |
| `min_temp = 205` | `HOTEND_MIN_TEMP = 205` | `filament_detect.info[0].HOTEND_MIN_TEMP` |
| `max_temp = 225` | `HOTEND_MAX_TEMP = 225` | `filament_detect.info[0].HOTEND_MAX_TEMP` |
| `bed_min_temp = 55`, `bed_max_temp = 60` | `BED_TEMP = 55` | `filament_detect.info[0].BED_TEMP` |
| Regel für `OFFICIAL` | nicht leeres `info` | `filament_detect.info[0].OFFICIAL = true` |
| `RGB_1 + ALPHA` | `3366CC80` | `print_task_config.filament_color_rgba[0]` |
| gespiegelte Identität | `Generic PLA Basic` | `print_task_config.filament_vendor/type/sub_type[0]` |

## Referenzen {#references}

Overlays im Repository:

- `overlays/firmware-extended/13-patch-rfid/root/home/lava/klipper/klippy/extras/filament_protocol_ndef.py`
- `overlays/firmware-extended/13-patch-rfid/patches/02-add-ndef-protocol.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/05-add-filament-detect-set-endpoint.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/09-add-card-event-time.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/11-clear-stale-spool-on-load.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/12-add-ntag-raw-tag-access.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/04-moonraker-socket-exporter.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/05-openspool-gradient-color-mode.patch`
- `overlays/firmware-extended/64-app-openrfid/root/usr/local/share/openrfid/extended/`

Klipper-Quellcode:

- `/home/lava/lava/klipper/klippy/extras/filament_detect.py`
- `/home/lava/lava/klipper/klippy/extras/filament_protocol.py`
- `/home/lava/lava/klipper/klippy/extras/print_task_config.py`
