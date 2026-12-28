---
title: "Touchscreen-Übersetzungen"
---

# Touchscreen-Übersetzungen {#touchscreen-translations}

Wähle eine mitgelieferte Übersetzung oder lade eigene Texte und Fehlermeldungen für den Touchscreen hoch. Standardmäßig verwendet der Drucker seine Originalsprachen.

| Option | Sprache |
|---|---|
| `stock` | Sprachen der Originalfirmware (Standard) |
| `pl-PL` | Polski (Polnisch) |
| `it-IT` | Italiano (Italienisch) |
| `pt-PT` | Português (Portugiesisch, Portugal) |

## Sprache auswählen {#selecting-a-language}

1. Öffne [U1 Studio](firmware_config.md).
2. Wähle unter „Snapmaker-Komponenten“ bei **Touchscreen-Sprache** die gewünschte Sprache.
   Die Touchscreen-Oberfläche startet neu.
3. Wähle am Touchscreen Englisch. Er zeigt jetzt die ausgewählte Sprache an.

Alternativ kannst du die Sprache per [SSH](ssh_access.md) in `extended/extended2.cfg` setzen und neu starten:

```ini
[components]
gui_language: pl-PL
```

## Sprache hochladen {#uploading-a-language}

1. Beginne mit den werkseitigen englischen Dateien in `/home/lava/resource/locales/en-GB.json`
   und `/home/lava/resource/text/exception_en-GB.json`. Wähle vor dem Kopieren **Originalsprachen verwenden**, damit du die englischen Originaltexte erhältst.
2. Benenne deine Dateien `<code>.json` und `exception_<code>.json` und verwende in beiden denselben
   Sprachcode. Beispiele sind `cs-CZ` und `sr-Latn-RS`. Englisch (`en-GB`) und mitgelieferte Übersetzungen lassen sich nicht überschreiben. Setze `language_name` in der Touchscreen-Datei auf den Namen, den U1 Studio anzeigen soll.
3. Öffne **Touchscreen-Sprachdateien** in den Einstellungen von U1 Studio. Wähle beide Dateien
   aus, dann **Sprachdateien hochladen** und danach **Aktivieren** für die gespeicherte Sprache. Der Touchscreen startet neu. Wähle dort Englisch.

Verwende UTF-8-JSON mit eindeutigen Schlüsseln, den Originalwerttypen und derselben Anzahl an Platzhaltern `#` und `%` pro Zeichenkette. Jede Datei darf bis zu 256 KiB groß sein. Gib in jeder Datei mindestens die Hälfte der Originaltexteinträge an. Fehlende Einträge verwenden den aktuellen englischen Originaltext. Du kannst bis zu 32 hochgeladene Sprachen speichern.

Wähle eine andere Sprache oder **Originalsprachen verwenden**, bevor du eine aktive hochgeladene Sprache ersetzt. Beim Löschen einer aktiven hochgeladenen Sprache wechselt die Firmware zuerst zu den Originalsprachen. **Laufende Drucke schützen** sperrt Sprachänderungen und Löschvorgänge während eines Drucks oder einer Pause.

Kannst du U1 Studio nicht öffnen, verwende das USB-Verfahren `extended-recover.txt` oder `full-recover.txt` aus der [Installationsanleitung](install.md). Die Wiederherstellung setzt die Sprachauswahl auf die Originalsprachen zurück. Hochgeladene Dateien bleiben gespeichert und können später wieder ausgewählt werden.

## Einschränkungen {#limits}

- Die ausgewählte Sprache ersetzt nur Englisch. Die anderen Originalsprachen
  bleiben erhalten. Wähle am Touchscreen Englisch, um die Übersetzung zu sehen.
- Die Übersetzung gilt nur für Snapmakers Originaloberfläche.
  [HelixScreen](helixscreen.md), die Weboberflächen und andere Apps sind davon ausgenommen. Solange HelixScreen ausgewählt ist, ändert sich dort nichts.
- [Push-Benachrichtigungen](notifications.md) beziehen Fehlermeldungen aus derselben
  englischen Datei. Sie verwenden daher ebenfalls die ausgewählte Sprache.
- Die meisten hochgeladenen Sprachen verwenden die ursprünglichen Roboto-Schriften. Die Sprachcodes `ar-SA` und `ro-RO`
  verwenden mitgelieferte Schriften für Arabisch und Rumänisch. Andere nicht unterstützte Zeichen werden möglicherweise falsch dargestellt.

## Sprache hinzufügen {#adding-a-language}

Übersetzungen sind als Pull Requests willkommen. Wie die Funktion arbeitet und wie du eine Sprache hinzufügst oder aktualisierst, steht in der [README des Overlays](https://github.com/bloodf/ForgeU1/blob/develop/overlays/firmware-extended/43-feature-gui-i18n/README.md).

## Mitwirkende {#credits}

Der Mechanismus und die polnische Übersetzung stammen von xtronets ([#919](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/919)). Die italienische und portugiesische Übersetzung stammen von u1lab ([#931](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/931)). Upload-Funktion und zusätzliche Schriften gehen auf Upstream [#1032](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/1032) zurück.
