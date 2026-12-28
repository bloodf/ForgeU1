---
title: "HelixScreen als Touchscreen-Oberfläche (experimentell)"
---

# HelixScreen als Touchscreen-Oberfläche (experimentell) {#helixscreen-touchscreen-gui-experimental}

Ersetze die Originaloberfläche des Snapmaker-Touchscreens durch [HelixScreen](https://github.com/prestonbrown/helixscreen), eine Klipper-Touchscreen-Oberfläche eines Drittanbieters.

> **Hinweis:** Die Firmware lädt HelixScreen bei Bedarf herunter, sobald du es auswählst. Unter
> [Einbindung von Drittanbieter-Komponenten](design/third_party.md) steht, wie die Firmware
> externe Komponenten verwaltet.

> **Warnung:** Diese Funktion ist experimentell und ersetzt die Originaloberfläche vollständig.
> Snapmaker-Bildschirmfunktionen, die HelixScreen nicht anbietet, stehen bei dieser Auswahl
> nicht zur Verfügung. Eine Einstellung genügt, um zur Originaloberfläche zurückzukehren.

## Optionen {#options}

- **snapmaker**: Snapmakers Original-Touchscreen-Oberfläche (Standard)
- **helixscreen**: HelixScreen

## Über die Weboberfläche von Firmware Config (empfohlen) {#using-firmware-config-web-ui-preferred}

Öffne [Firmware Config](firmware_config.md), wechsle zu den Snapmaker-Komponenten und wähle HelixScreen als Touchscreen-Oberfläche. Die Firmware lädt HelixScreen herunter und installiert es (etwa 46 MB nach `/oem/apps/helixscreen`). Danach startet der Drucker neu. Die Oberfläche wird nur beim Start von `lmd` ausgetauscht.

Wenn du wieder Snapmaker wählst, entfernt die Firmware `/oem/apps/helixscreen` und startet neu. Bei einem erneuten Wechsel zu HelixScreen lädt sie es erneut herunter.

## Manuelle Einrichtung (erweitert) {#manual-setup-advanced}

Du brauchst [SSH-Zugriff](ssh_access.md) auf den Drucker.

**Schritt 1:** Lade HelixScreen herunter. Dafür brauchst du eine Internetverbindung:

```bash
ssh root@<printer-ip>
extended-pkg helixscreen download
```

**Schritt 2:** Bearbeite `extended/extended2.cfg` und setze `gui`:

```ini
[components]
gui: helixscreen
```

**Schritt 3:** Starte den Drucker neu.

## Ablauf {#how-it-works}

Die Originaloberfläche ist `/usr/bin/gui`. `/usr/bin/lmd` startet sie per Fork aus einem im Programm einkompilierten Pfad und überwacht sie. Es gibt kein Startskript und keinen Launcher, den die Firmware umleiten kann. Daher bindet der Hook `/etc/hooks/lmd.d/30-helixscreen.sh` die Binärdatei `helix-screen` per Bind-Mount über `/usr/bin/gui` ein, bevor `lmd` startet. So führt `lmd` HelixScreen wie die Originaloberfläche aus und überwacht es. Die Originalbinärdatei startet nie und übernimmt daher nicht die DRM-Master-Rolle. HelixScreen kann die Anzeige direkt übernehmen.

Der Bind-Mount wird bei jedem Start von `lmd` eingerichtet und existiert nur im Arbeitsspeicher. Wählst du `snapmaker` oder startest du ohne diese Einstellung neu, kehrt das Originalverhalten zurück. Auf dem Datenträger muss nichts zurückgesetzt werden.

Der [Bildschirmfernzugriff](remote_screen.md) funktioniert weiterhin. HelixScreen rendert über DRM und schreibt nicht in den Framebuffer, den `fb-http` erfasst. Daher weist die Firmware HelixScreen an, jedes gerenderte Bild nach `/dev/fb0` zu spiegeln.

## Einstellungen {#settings}

HelixScreen speichert Einstellungen, Designs und Spulenzuweisungen in `printer_data/config/extended/helixscreen/`. Dadurch überdauern sie Neustarts und Firmware-Upgrades. Standardmäßig würde HelixScreen sie im eigenen Installationsverzeichnis speichern, das bei jedem Download einer neuen Version ersetzt wird.

`extended-recover` verschiebt das Verzeichnis aus dem Weg. `full-recover` entfernt es mit der übrigen Extended-Konfiguration. Siehe [Dauerhafte Datenspeicherung](data_persistence.md).

## KI-Fehlererkennung {#ai-defect-detection}

Die eingebaute KI-Fehlererkennung (`defect_detection.py` und das Kamera-Backend `lmd`) bleibt aktiv, wenn `gui: helixscreen` ausgewählt ist. HelixScreen bietet das Originalmenü für die KI-Einstellungen nicht. Schalte die Erkennung insgesamt, die Spaghetti-Erkennung, die Druckbettprüfung und die Erkennung von Materialklumpen an der Düse in Firmware Config (**KI-Fehlererkennung**) oder über `/server/ai_detection/status` und `/server/ai_detection/config` ein oder aus. Siehe [U1-Extended-APIs und Schnittstellen](u1_apis.md).

## Bekannte Einschränkungen {#known-limitations}

- **Die Kamera darf nicht auf „Deaktiviert“ stehen.** In diesem Fall startet `lmd` gar nicht.
  Dieser Dienst startet die Oberfläche. Das gilt auch für die Originaloberfläche.
