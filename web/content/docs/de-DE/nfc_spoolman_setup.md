---
title: "NFC-Tags und Spoolman einrichten"
---

# NFC-Tags und Spoolman einrichten {#nfc-tags--spoolman-setup-guide}

<sub>von [ni4223](https://github.com/ni4223)</sub>

Bringst du einen NFC-Tag an einer Spule an, erkennt der Drucker sie beim Laden. Er übernimmt Marke, Material und Farbe, während [Spoolman](https://github.com/Donkie/Spoolman) den Verbrauch von der verbleibenden Filamentmenge abzieht.

**Soll der Drucker nur deine Spulen erkennen?** Dann brauchst du Spoolman nicht. Folge Abschnitt 1. Stelle dann in Abschnitt 3 die Filamenterkennung auf OpenRFID und lass die Spoolman-Integration aus. Fahre anschließend direkt mit [Abschnitt 5](#5-writing-tags-without-spoolman) fort.

## Inhalt {#contents}

- [1. ForgeU1](#1-forgeu1)
- [2. Spoolman](#2-spoolman)
- [3. Spoolman und Filamenterkennung aktivieren](#3-enable-spoolman-and-filament-detection)
- [4. Tags mit der App beschreiben](#4-writing-tags-with-the-app)
- [5. Tags ohne Spoolman beschreiben](#5-writing-tags-without-spoolman)
- [6. Filament-Manager](#6-filament-manager)

## 1. ForgeU1 {#1-forgeu1}

Lade die Firmware von der [ForgeU1-Release-Seite](https://github.com/bloodf/ForgeU1/releases) herunter. Öffne dort **Assets** und lade die etwa 260 MB große Datei mit der Endung `_upgrade.bin` herunter. Die Quellcode-Dateien brauchst du nicht.

Hinweise zur OrcaSlicer-Integration mit RFID-Profilen und Spoolman findest du unter [Ergänzende Plugins und Werkzeuge](plugins.md) (`u1control`, `spooler`, `spoolancer`).

***Für diese Anleitung brauchst du ForgeU1 oder die Upstream-Firmware ab v1.6.0.***

![Dateien eines GitHub-Releases](screenshots/github-releases.png)

### Firmware installieren {#installing-the-firmware}

Folge der [Installationsanleitung](install.md).

Aktiviere am Drucker auch den erweiterten Modus. Er ist standardmäßig aus und du brauchst ihn später für die Einstellungsseite. Öffne am Touchscreen **Einstellungen** und dann **Wartung**:

![Einstellungen mit hervorgehobener Option „Wartung“](screenshots/advanced-mode-1-maintenance.png)

Aktiviere dann **Erweiterter Modus** und starte den Drucker neu:

![Wartung mit hervorgehobener Option „Erweiterter Modus“](screenshots/advanced-mode-2-advanced-mode.png)

## 2. Spoolman {#2-spoolman}

Überspringe diesen Abschnitt, wenn der Drucker nur deine Spulen erkennen soll. Beachte dazu den Hinweis oben.

Spoolman verwaltet dein Filament in einer Datenbank. Du betreibst den Dienst selbst, denn er ist nicht Teil der Firmware. Ich lasse ihn auf einem Raspberry Pi laufen. Ein NAS, ein alter Laptop, ein Mini-PC oder dein Desktop-Rechner geht genauso. Das Gerät muss beim Drucken eingeschaltet sein, damit der Drucker die Daten abrufen kann.

Richte Spoolman zuerst nach der [Spoolman-Installationsanleitung](https://github.com/Donkie/Spoolman/wiki/Installation) ein. Am Ende erreichst du die Weboberfläche unter `http://<server-ip>:7912`. Fahre dann hier fort.

Der Drucker verbindet sich über dein Netzwerk mit Spoolman. Der Dienst muss also auch vom Drucker aus erreichbar sein. Vergib für das Gerät eine feste IP-Adresse oder reserviere sie im Router. Ändert sich die Adresse, findet der Drucker deine Spulen nicht mehr und meldet das nicht.

## 3. Spoolman und Filamenterkennung aktivieren {#3-enable-spoolman-and-filament-detection}

Öffne `http://<printer-ip>/firmware-config/` im Browser. Die IP-Adresse des Druckers findest du in den Netzwerkeinstellungen am Touchscreen. Sie sieht etwa so aus: `192.168.1.50`. Lädt die Seite nicht, ist der erweiterte Modus noch aus. Geh zurück zu Abschnitt 1.

![IP-Adresse des Druckers finden](screenshots/printer-ip.png)

Öffne in Firmware Config **Einstellungen** > **Integrationen**.

![Einstellungen in Firmware Config](screenshots/snapmaker-components.png)

**Filamenterkennung.** Wähle **OpenRFID**. Damit liest der Drucker deutlich mehr Tag-Formate als mit der Originalfirmware, darunter werkseitige Tags von Bambu, Elegoo, Creality und anderen Herstellern. Mehr dazu unter [RFID-Formate und Aufbau des Lesers](design/rfid.md).

**AFC Lite über Fluidd/Mainsail.** Wähle **Aktiviert**. Fluidd oder Mainsail zeigt dann die vier Filamentkanäle und die jeweils geladene Spule an. Siehe [AFC-Lite](afc-lite.md).

**Spoolman-Integration.** Wähle **Aktiviert** und gib die Spoolman-Adresse aus Abschnitt 2 einschließlich `http://` und Port ein:

```
http://192.168.1.100:7912
```

Vor dem Speichern prüft der Drucker, ob er Spoolman erreicht. Bei einem Fehler stimmt die Adresse nicht oder Spoolman läuft nicht. Nach erfolgreicher Prüfung starten Klipper und Moonraker automatisch neu und sind nach wenigen Sekunden wieder erreichbar. Der Drucker muss nicht neu starten.

## 4. Tags mit der App beschreiben {#4-writing-tags-with-the-app}

Besorge dir **NTAG215**- oder **NTAG216**-Tags.

***Die mit dem U1 gelieferte SnapSpeed-Spule hat bereits einen Snapmaker-Tag. Damit kannst du das Lesen und Zuordnen ausprobieren, bevor deine Tags ankommen.***

Für die folgenden Schritte verwende ich meine App [SpoolPainter](https://play.google.com/store/apps/details?id=com.spoolpainter.app).

Weitere Apps mit ähnlichen Funktionen findest du auf der [Seite mit Community-Apps](spoolman.md#apps).

### App mit Spoolman verbinden {#point-the-app-at-spoolman}

Öffne **Einstellungen**, füge die Spoolman-Adresse ein und tippe auf **Speichern**.

### Neue Spule mit einem Tag versehen {#tag-a-new-spool}

1. Gib **Marke**, **Material** und **Farbe** ein.
2. Halte einen leeren Tag an das Smartphone.

In einem Schritt legt die App die Spule in Spoolman an und beschreibt den Tag.

### Vorhandene Spoolman-Spule mit einem Tag versehen {#tag-a-spool-thats-already-in-spoolman}

1. Öffne die Spulenauswahl und nutze das Suchfeld. Du kannst nach Material, Marke
   und Farbe suchen.
2. Wähle die Spule aus und halte den Tag an das Smartphone.

| Einstellungen | Neue Spule | Suche |
|---|---|---|
| ![Spoolman-URL in den Einstellungen von SpoolPainter](screenshots/spoolpainter-settings.png) | ![Hauptansicht von SpoolPainter](screenshots/spoolpainter-main.png) | ![Suche in der Spulenauswahl](screenshots/spoolpainter-search.png) |

### Auf jeder Seite einen Tag anbringen {#put-a-tag-on-each-side}

Der Leser sitzt innen am Druckergehäuse. Er kann einen Tag nur lesen, wenn dieser ihm zugewandt ist. Nach dem ersten Schreiben bietet die App an, einen weiteren Tag zuzuordnen.

*Tags lassen sich wiederverwenden, ohne die alte Zuordnung vorher zu löschen. Gehört der Tag bereits zu einer anderen Spule, fragt die App beim Schreiben nach und ordnet ihn für dich neu zu.*

### Hersteller-Tags {#vendor-tags}

Die App liest Tags von Bambu, Snapmaker, QIDI, Anycubic, Elegoo und Creality und füllt das Formular für dich aus. Sie ordnet diese Tags anhand der UID zu und schreibt dabei nichts auf den Chip.

Für Bambu und Creality musst du die App zuvor einmal pro Marke unter **Einstellungen** einrichten.

<img src="screenshots/spoolpainter-vendor-tag.png" width="330" alt="Formular mit den Daten eines gelesenen Hersteller-Tags">

## 5. Tags ohne Spoolman beschreiben {#5-writing-tags-without-spoolman}

Der Drucker erkennt Spulen auch ohne Spoolman. Lass die Spoolman-Adresse unter **Einstellungen** leer. Die Auswahl für Spulen und Filamente verschwindet. Übrig bleiben die Felder für die Filamentdaten.

Fülle die Felder aus, tippe auf **Auf NFC schreiben** und halte einen Tag an das Smartphone. Der Drucker liest die Filamentdaten direkt vom Tag. Bestandsverwaltung und Nachverfolgung des Restgewichts stehen ohne Spoolman nicht zur Verfügung.

<img src="screenshots/spoolpainter-no-spoolman.png" width="330" alt="SpoolPainter ohne eingerichtete Spoolman-Verbindung">

## 6. Filamentverwaltung {#6-filament-manager}

Öffne `http://<printer-ip>/filament/`. Für jeden Extruder siehst du eine Karte mit der erkannten Marke, dem Material und der Farbe. Eine Kennzeichnung zeigt, ob die Daten vom Tag, aus Spoolman oder aus einer manuellen Eingabe stammen.

![Filament-Manager](screenshots/filament-manager.png)

**Spulen-Tags lesen** liest alle vier Kanäle erneut. Damit kannst du nach einem Spulenwechsel prüfen, ob der Tag erkannt wurde. Ist Spoolman verbunden, kannst du über **⊕ Spule** auf jeder Karte auch selbst eine Spule auswählen.
