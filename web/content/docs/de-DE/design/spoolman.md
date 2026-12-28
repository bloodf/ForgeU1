---
title: "Aufbau der Spoolman-Integration"
---

# Aufbau der Spoolman-Integration {#spoolman-integration-design}

# Benutzerdefinierte Spoolman-Felder {#spoolman-custom-fields}

| Entität | Schlüssel | Zweck |
|--------|-----|---------|
| `spool` | `card_uids` | Der Spule zugeordnete NFC-UIDs als kommagetrennte Hexadezimalwerte in Großbuchstaben |
| `filament` | `variant` | Filamentuntertyp oder -variante (z. B. „Silk“, „Matte“) |

Beide Felder folgen der Spoolman-Konvention für doppelt serialisierte Zeichenfolgen. Der innere Wert wird vor dem Speichern als JSON kodiert. So wird eine einzelne UID `"AABBCCDD"` als `"\"AABBCCDD\""` gespeichert. `spoollink` dekodiert die Werte beim Lesen und kodiert sie beim Schreiben erneut.

## Benutzerdefiniertes Feld `card_uids` {#card_uids-custom-field}

Die UIDs der NFC-Tags werden im benutzerdefinierten Feld `card_uids` der Spulenentität in Spoolman gespeichert.

### Felddefinition (beim ersten Verbindungstest angelegt) {#field-definition-created-on-first-connection-test}

```json
{
  "key": "card_uids",
  "name": "Card UIDs",
  "entity_type": "spool",
  "field_type": "text",
  "order": 1,
  "default_value": "\"\""
}
```

### Übertragungsformat {#wire-format}

Der Wert `extra.card_uids` ist eine **JSON-kodierte Zeichenfolge**. Der Client setzt den Zeichenfolgenwert vor dem Senden in JSON-Anführungszeichen. Er kommt damit als JSON-Zeichenfolge an, die eine weitere JSON-Zeichenfolge enthält:

```
extra.card_uids = "\"AABBCCDD,11223344\""
```

Nach dem Dekodieren enthält die innere Zeichenfolge eine kommagetrennte Liste von UIDs in hexadezimaler Großschreibung:

```
AABBCCDD,11223344
```

### Kodierregel {#encoding-rule}

Kodiere die kommagetrennte UID-Zeichenfolge vor dem Schreiben als JSON:

```
jsonEncode("AABBCCDD,11223344") → "\"AABBCCDD,11223344\""
```

### Dekodierregel {#decoding-rule}

Entferne beim Lesen die äußeren JSON-Anführungszeichen, wenn sie vorhanden sind. Unterstütze die kodierte und die rohe Form:

```
raw = "\"AABBCCDD,11223344\""
decoded = AABBCCDD,11223344
uids = ["AABBCCDD", "11223344"]
```

### PATCH-Anfragetext für `card_uids` {#patch-body-for-card_uids}

```json
{
  "extra": {
    "card_uids": "\"AABBCCDD,11223344\""
  }
}
```

---

## UID-Format {#uid-format}

NFC-Tag-UIDs werden **hexadezimal in Großbuchstaben und ohne Trennzeichen** formatiert:

```
AABBCCDD        (4-byte UID)
04A1B2C3D4E5F6  (7-byte UID)
```

---

## Synchronisierung („Zur aktuellen Spule hinzufügen, von anderen entfernen“) {#sync-logic-add-to-current-remove-from-others}

Wenn ein NFC-Tag gescannt oder einer Spule zugewiesen wird:

1. **Rufe** die Zielspule über `GET api/v1/spool/{id}` **ab**.
2. **Hänge** die UID des Tags an `extra.card_uids` **an**, falls sie noch fehlt.
3. **Schreibe** die aktualisierte UID-Liste über `PATCH api/v1/spool/{id}`.
4. **Suche** nach anderen aktiven Spulen, die dieselbe UID enthalten. Rufe die Spulen
   mit `limit` und `offset` in Seiten mit je 1.000 Einträgen ab und filtere dann nach `card_uids`. Eine Seite mit weniger Einträgen beendet die Suche. Eine wiederholte Spulen-ID macht das Ergebnis ungültig.
5. **Entferne** die UID aus `card_uids` jeder anderen Spule und schreibe die Änderungen über `PATCH` zurück.

Der Cache-Abgleich nutzt dieselbe seitenweise erfasste Momentaufnahme und aktualisiert den Cache nur, wenn alle Seiten erfolgreich abgerufen werden. Filament Manager ruft aktive Spulen ebenfalls seitenweise ab und zeigt jede Spulen-ID einmal an. Das Migrationswerkzeug berücksichtigt auch archivierte Spulen.

---

## Benutzerdefiniertes Feld `variant` (Filament) {#variant-custom-field-filament}

Die Filamentvariante (z. B. „Silk“, „Matte“) wird im benutzerdefinierten Feld `variant` der Filamententität in Spoolman gespeichert.

### Felddefinition (beim ersten Verbindungstest angelegt) {#field-definition-created-on-first-connection-test-1}

```json
{
  "key": "variant",
  "name": "Variant",
  "entity_type": "filament",
  "field_type": "text",
  "order": 1,
  "default_value": "\"\""
}
```

Der Wert verwendet dieselbe JSON-Kodierung wie `card_uids`:

```
extra.variant = "\"Silk\""
```

### Anfragetext zum Anlegen eines Filaments mit Variante {#create-filament-body-with-variant}

```json
{
  "name": "Galaxy Black Silk",
  "material": "PLA",
  "extra": {
    "variant": "\"Silk\""
  }
}
```

# Native Spoolman-Tags {#spoolman-native-tags}

Spoolman v0.27.0 führte NFC- und RFID-Tags ein, die über die Hardware-UID identifiziert werden ([Donkie/Spoolman#1096](https://github.com/Donkie/Spoolman/pull/1096)). Ein Tag gehört zu genau einer Spule oder einem Filament. Seine UID wird in hexadezimale Großschreibung ohne Trennzeichen normalisiert, wie bei `card_uids`.

| Vorgang | Anfrage |
|-----------|---------|
| Suchen | `GET api/v1/spool?tag={uid}` |
| Verknüpfen | `POST api/v1/spool/{id}/tag` mit `{"uid": "{uid}"}`, oder `409` mit `spool_id`, wenn eine andere Spule den Tag hält |
| Verknüpfung lösen | `DELETE api/v1/spool/{id}/tag/{uid}` |

Antworten für Spulen führen verknüpfte Tags als `tags: [{"uid": ...}]` auf.

## Speicher auswählen {#choosing-the-store}

SpoolLink und Filament Manager verwenden genau einen Speicher. Er wird über `tag_store` im Abschnitt `[spoolman]` von `extended2.cfg` ausgewählt und in den Moonraker-Abschnitt `[spoollink]` übernommen:

- `card_uids` (Standard) – das benutzerdefinierte Feld `card_uids`, in allen Spoolman-Versionen.
- `native` (experimentell) – native Tags. SpoolLink prüft `GET api/v1/info` beim Start und vor jeder
  Auflösung einer Karte, bis der Server `0.27.0` oder neuer meldet. Bei einem älteren Server endet die Auflösung mit einem Fehler, ohne auf das benutzerdefinierte Feld zurückzugreifen.

## Speicher wechseln und Daten migrieren {#switching-and-migration}

Die Einstellung **Spoolman-Tag-Speicher** in Firmware Config wechselt den Speicher. Sie stoppt Moonraker, führt `spoollink_migrate.py --host {url} {store}` aus, setzt `tag_store` nur bei erfolgreicher Migration und startet Moonraker wieder. Das Skript listet alle Spulen auf (`limit=1000&offset=...&allow_archived=true`, über alle Ergebnisseiten) und verschiebt jede Verknüpfung in den gewählten Speicher.

Beim Wechsel zu `native` führt das Skript für jeden Eintrag in `card_uids` einen der folgenden Schritte aus:

- Es verknüpft die UID als nativen Tag und entfernt sie anschließend aus `card_uids`.
- Es entfernt die UID aus `card_uids` ohne neue Verknüpfung, wenn der native Tag bereits einer anderen Spule zugeordnet ist
  (`409`), da der Tag die neuere Verknüpfung darstellt.
- Es lässt die UID in `card_uids` und meldet sie, wenn dieselbe UID auf mehreren Spulen vorhanden ist oder
  die Verknüpfung fehlschlägt.

Beim Wechsel zu `card_uids` hängt das Skript jeden Spulen-Tag an `card_uids` an und legt das Feld bei Bedarf an. Es entfernt die UID aus `card_uids` aller anderen Spulen und löst dann die native Tag-Verknüpfung. Vor Spoolman `0.27.0` gibt es keine nativen Tags und es werden keine Daten verschoben.

Die Aktion **Spoolman-Tag-Migration wiederholen** in der Fehlerbehebung von Firmware Config führt das Skript für den aktuellen Speicher erneut aus und versucht, die verbliebenen Verknüpfungen zu übertragen.

# Ablauf der Komponente `spoollink` {#spoollink-component-flow}

`spoollink` ist eine Moonraker-Komponente (`moonraker/components/spoollink.py`), die beim Vorhandensein des Abschnitts `[spoollink]` in der Moonraker-Konfiguration geladen wird. Sie läuft in Moonrakers Ereignisschleife und verwendet die integrierten Komponenten `http_client`, `klippy_apis` und `spoolman` direkt. Eine eigene WebSocket-Verbindung benötigt sie daher nicht.

1. Bei der Initialisierung ruft `spoollink` die Funktion `server.register_remote_method("spoollink_resolve_spool", ...)` auf.
   Moonraker registriert sie bei jedem Klippy-Ereignis `ready` erneut bei Klipper. Dadurch bleibt die Bindung nach Klipper-Neustarts bestehen.
2. Beim Start (`component_init`) ruft `spoollink` sowohl `GET api/v1/field/spool` als auch
   `GET api/v1/field/filament` auf, um zu prüfen, ob die benutzerdefinierten Felder `card_uids` und `variant` vorhanden sind. Fehlende Felder werden über `POST api/v1/field/{entity}/{key}` angelegt (`card_uids` nur, wenn das Feld als [Speicher für Tag-UIDs](#choosing-the-store) dient). Mit `tag_store: native` prüft die Komponente zuerst über `GET api/v1/info`, ob der Server native Tags unterstützt.
3. Klipper oder AFC ruft `spoollink_resolve_spool` mit `channel`, `spool_id` und/oder `card_uid` auf.
   `POST /server/spoollink/assign` führt denselben Schritt direkt und ohne G-Code aus. Mit `spool_id: 0` ruft es stattdessen `spoollink/set` mit `status: "clear"` auf und löst die Kartenverknüpfung.
4. `spoollink` ermittelt die Spule in Spoolman:
   - Per ID: `GET api/v1/spool/{id}`
   - Per Karten-UID: `GET api/v1/spool?tag={uid}` bei nativen Tags, andernfalls
     `GET api/v1/spool?limit=1000` mit clientseitigem Filter nach `extra.card_uids`
     (kommagetrennte, JSON-kodierte UIDs in hexadezimaler Großschreibung).
5. Wenn `spool_id` und `card_uid` beide angegeben sind, wird zuerst bei allen anderen Spulen, die dieselbe
   UID tragen, die UID entfernt. Eine UID kann jeweils nur einer Spule gehören. Ist die Karte noch nicht mit der Spule verknüpft, verknüpft `spoollink` sie anschließend: über `POST api/v1/spool/{id}/tag` bei nativen Tags, andernfalls über `PATCH api/v1/spool/{id}` mit `{"extra": {"card_uids": "\"UID1,UID2\""}}` (eine JSON-kodierte Zeichenfolge, wie von Spoolmans API für benutzerdefinierte Felder verlangt).
6. Bei Erfolg übergibt `spoollink` die ermittelten Filamentdaten an Klipper. Dazu ruft die Komponente den
   Endpunkt `spoollink/set` auf, den der Klipper-Router `[spoollink]` registriert. Der Endpunkt führt die Daten mit `filament_protocol.FILAMENT_INFO_STRUCT` zusammen und überträgt sie auf `print_task_config`.
7. Wenn in SpoolLink `force_generic_vendor` aktiv ist, werden Filament-Metadaten für andere Hersteller als Snapmaker
   mit `Generic` als Hersteller und ohne Variante an Klipper gesendet. Das ermittelte Spoolman-Objekt, Spulen-ID, Karten-UID, Cache-Daten, die Erfassung der aktiven Spule und Verbrauchsmeldungen bleiben unverändert.
8. Klipper speichert die Metadaten in `print_task_config` und benachrichtigt Abonnenten.
   `AFC_lane.get_status()` stellt `spool_id` für Fluidd und Mainsail bereit.
9. Wenn `clear_missing_card` aktiviert ist (Standard), gilt eine Aktualisierung von `filament_detect`
   mit neuerem `CARD_EVENT_TIME`, ohne `CARD_UID` und `CARD_TYPE` und mit `OFFICIAL` auf „false“ als Lesevorgang ohne gefundene Karte. Hat `spoollink` dem Kanal die Spule nach dem Lesen einer Karte zugewiesen und enthält `print_task_config` noch dieselbe Spulen-ID, leert `spoollink` den Kanal über `spoollink/set` mit leeren Daten. Der Vorgang wird mit der Kanalsperre serialisiert und entspricht dem Verhalten von werkseitigem Klipper beim Entfernen des Filaments. Spoolman behält die Spule und die Kartenverknüpfung bei. Das nächste Lesen der Karte lädt die Spule erneut. Der Kanal wird nicht geleert, wenn die Spule ohne Karte zugewiesen wurde (`SET_SPOOL_ID` bei leerem Kanal), wenn ein Tag geantwortet hat, aber nicht gelesen werden konnte (`CARD_TYPE` gesetzt), wenn die Spule des Kanals an anderer Stelle geändert wurde, wenn der Kanal direkt über `/server/spoollink/assign` geleert wurde oder wenn es der erste Lesevorgang nach einem Klipper-Neustart ist. Die Karte, über die die Spule zugewiesen wurde, wird nur im Arbeitsspeicher von Moonraker erfasst.


# Tests {#testing}

`overlays/firmware-extended/38-feature-spoollink/test/run-spoolman.sh` führt `spoolman_test.py` für jede Version gegen einen neuen `ghcr.io/donkie/spoolman`-Container aus (standardmäßig `0.27.0` und `0.26.1` oder die angegebenen Versionen). Der Test lädt die echte Komponente `spoollink` mit Moonraker-Stubs und führt `spoollink_migrate.py` und die Firmware-Config-Befehle gegen ein temporäres `extended2.cfg` aus. Er deckt beide Speicher für Karten-UIDs, die Migration in beide Richtungen und das Ablehnen nativer Tags bei älteren Spoolman-Versionen ab. Er benötigt Docker und Python 3 sowie für die Prüfungen von Firmware Config PyYAML.

`spoollink_assign_test.py` im selben Verzeichnis testet `/server/spoollink/assign` und das Leeren mit `spoollink/set` ohne Docker gegen eine Spoolman-Nachbildung im Arbeitsspeicher.
