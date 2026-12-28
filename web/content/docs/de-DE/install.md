---
title: "Installationsanleitung"
---

# Installationsanleitung {#installation-guide}

Installiere ForgeU1 auf deinem Snapmaker U1 von einem USB-Stick.

> **Warnung**: Die Installation einer Custom-Firmware führt nicht automatisch zum Erlöschen der Produktgarantie. Schäden, die durch die Installation oder Nutzung einer Custom-Firmware entstehen oder darauf zurückzuführen sind, fallen jedoch nicht unter die Garantie. Die Nutzung erfolgt auf eigenes Risiko. Einzelheiten findest du in den [Nutzungsbedingungen von Snapmaker](https://www.snapmaker.com/terms-of-use).
>
> Custom-Firmware richtet sich an Personen mit den nötigen technischen Kenntnissen. Mach dich mit den Folgen vertraut, bevor du fortfährst.

## Voraussetzungen {#prerequisites}

- FAT32-formatierter USB-Stick
- Heruntergeladene Firmwaredatei `.bin` aus den [ForgeU1-Releases](https://github.com/bloodf/ForgeU1/releases)

## Installation {#installation-steps}

1. **Firmware herunterladen**
   - Lade die neueste `.bin`-Datei für dein Profil aus den [ForgeU1-Releases](https://github.com/bloodf/ForgeU1/releases) herunter:
     - `U1_extended_<version>_upgrade.bin` für Standardinstallationen
     - `U1_extended-afc_<version>_upgrade.bin` für vollständige AFC-Hardware über CAN (experimentell)
     - `U1_extended-multiace_<version>_upgrade.bin` für Anycubic ACE über multiACE (experimentell)

2. **USB-Stick vorbereiten**
   - Formatiere einen USB-Stick als FAT32
   - Kopiere die heruntergeladene Datei `.bin` in das Stammverzeichnis des USB-Sticks

3. **Auf dem Drucker installieren**
   - Stecke den USB-Stick in den Drucker
   - Öffne auf dem Touchscreen `Settings` > `About` > `Firmware Version` > `Local Update`
   - Wähle die Datei `.bin` vom USB-Stick aus
   - Bestätige die Installation
   - Warte, bis das Update abgeschlossen ist. Der Drucker startet neu

## Nach der Installation {#post-installation}

Nach der Installation startet der Drucker automatisch neu.

**Nächste Schritte:**
- [SSH-Zugriff](ssh_access.md): Greife per SSH auf den Drucker zu
- [Firmwarekonfiguration](firmware_config.md): Passe ForgeU1 in U1 Studio oder `extended2.cfg` an
- [Getrennte modulare Updates](modular_updates.md): Installiere kleinere Schichtupdates, nachdem du die Basis `.bin` erstmals geflasht hast
- [Kameraunterstützung](camera_support.md): Richte Kamerastreaming per WebRTC ein
- [Bildschirmfernzugriff](remote_screen.md): Aktiviere den Bildschirmfernzugriff und den reinen Anzeigemodus
- [Einrichtung von NFC-Tags und Spoolman](nfc_spoolman_setup.md): Markiere deine Spulen mit Tags und verfolge sie in Spoolman
- [Begleit-Plugins und Werkzeuge](plugins.md): Richte `u1control`, `spooler` und weitere Begleitwerkzeuge ein

## Bestehende Installationen aktualisieren {#updating-existing-installations}

ForgeU1-Builds hinterlegen `https://github.com/bloodf/ForgeU1` in `/etc/FIRMWARE_SOURCE_URL` und blockieren OTA-Prüfungen bei Snapmaker und `paxx12`. Drucker, die noch mit der alten URL `bloodf/SnapmakerU1-Extended-Firmware` geflasht wurden, können ebenfalls Release-Dateien von `bloodf/ForgeU1` herunterladen. So aktualisierst du über Firmware Config:

1. Öffne `http://<printer-ip>/firmware-config/` und gehe zu **Übersicht** oder **Updates und Sicherung**.
2. Klicke auf **Nach modularem Update suchen** für Schichtupdates von etwa 8–15 MB auf demselben Basisbetriebssystem. Für ein vollständiges Image `.bin` klicke auf **Nach Firmware-Update suchen**. Standardmäßig gilt `auto`: `stable` für Release-Builds und `rolling` für Rolling-Builds.
3. Wenn ein Update für dein Build-Profil angezeigt wird, klicke auf **Modulare Extended-Schicht installieren** oder **Firmware-Update installieren**. Vor dem Flashen prüft die Updatefunktion Repository-Präfix, Dateigröße und SHA256-Prüfsumme.

Ein lokales Update per USB bleibt mit der passenden Datei `.bin` aus den [ForgeU1-Releases](https://github.com/bloodf/ForgeU1/releases) möglich.

## Zur Originalfirmware zurückkehren {#reverting-to-stock-firmware}

Wenn du zur Originalfirmware von Snapmaker zurückkehren musst:

1. Lade die offizielle Datei `.bin` aus dem [Snapmaker-U1-Wiki](https://wiki.snapmaker.com/en/snapmaker_u1/firmware/release_notes) herunter
2. Befolge dieselben Installationsschritte wie oben

## Firmware-Wiederherstellung {#flash-recovery}

Wenn keine der oben genannten Wiederherstellungsoptionen funktioniert und ein Fehler den Drucker unbenutzbar macht, etwa wenn er wie in [Issue #1028](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/1028) im Einrichtungsbildschirm hängen bleibt, kannst du die Firmware nach dem Verfahren zur [U1-Firmware-Wiederherstellung](https://github.com/paxx12-snapmaker-u1/u1-flash-recovery) direkt auf die Hauptplatine flashen. Nutze dieses Verfahren erst, wenn du alle anderen Möglichkeiten ausgeschöpft hast, einschließlich der Hilfe durch den Snapmaker-Kundendienst.

**Hinweis**: Bei der Firmware-Wiederherstellung besteht ein erhöhtes Risiko, den Drucker zu beschädigen, etwa durch physische Schäden an der Hauptplatine oder durch unsachgemäße Handhabung. Wer eine Datei `.bin` direkt auf die Hauptplatine flasht, handelt außerhalb der von Snapmaker dokumentierten Verfahren und Anleitungen zur Fehlerbehebung. Die Nutzung erfolgt auf eigenes Risiko.

## Fehlerbehebung {#troubleshooting}

- **Update schlägt fehl**: Prüfe, ob der USB-Stick als FAT32 formatiert ist
- **Datei nicht gefunden**: Stelle sicher, dass die Datei `.bin` im Stammverzeichnis des USB-Sticks liegt
- **Drucker startet nicht**: Versuche, die Originalfirmware wiederherzustellen
- **Klipper konnte nicht starten**: Öffne Firmware Config unter `http://IP/firmware-config`, gehe zu **Aktionen** / **Wiederherstellung** und wähle **Erweiterte Einstellungen zurücksetzen**. Dadurch werden die erweiterten Einstellungen zurückgesetzt und der Drucker neu gestartet.
- **Weboberfläche gesperrt oder Einrichtung bleibt hängen**: Lege eine leere Auslösedatei auf einem FAT32-USB-Stick ab und starte den Drucker neu. Siehe [Wiederherstellung und Zurücksetzen](firmware_config.md#recovery--reset) unter [Firmwarekonfiguration](firmware_config.md):
  - `extended-recover.txt` setzt die erweiterte Konfiguration auf Standardwerte zurück
  - `full-recover.txt` löscht zusätzlich `/oem/.printer_data` und `/oem/.debug` und startet neu, wenn `extended-recover.txt` allein nicht ausreicht
  - `enable-ssh.txt` aktiviert beim Start wieder `[remote_access]` `ssh`. Lässt sich mit `extended-recover.txt` oder `full-recover.txt` kombinieren
- **Probleme mit der Weboberfläche oder der WLAN-Verbindung**: Aktiviere in den originalen WLAN-Einstellungen des Touchscreens **Enable Maximum Compatibility** und stelle die Verbindung erneut her
- Weitere Hilfe erhältst du, indem du im [ForgeU1-GitHub-Repository](https://github.com/bloodf/ForgeU1/issues) ein Issue eröffnest
