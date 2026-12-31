---
title: "ForgeU1"
---

# ForgeU1 {#forgeu1}

[![Aktuelle Version](https://img.shields.io/github/v/release/bloodf/ForgeU1)](https://github.com/bloodf/ForgeU1/releases/latest) [![Vorabversion](https://img.shields.io/github/v/release/bloodf/ForgeU1?include_prereleases&label=pre-release)](https://github.com/bloodf/ForgeU1/releases)

[ForgeU1](https://github.com/bloodf/ForgeU1) ist eine quelloffene, modulare Custom-Firmware für den 3D-Drucker Snapmaker U1 mit vier Druckköpfen. Sie basiert auf der Originalfirmware `2.2.0.262`. Die Dokumentation findest du unter [forgeu1.vercel.app](https://forgeu1.vercel.app).

ForgeU1 ist ein Fork von [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware) und steht unter der Lizenz `GPL-3.0-or-later`. ForgeU1 ist unabhängig und steht in keiner Verbindung zu Snapmaker.

![ForgeU1 Firmware Config Studio](screenshots/firmware-config.png)

> **Warnung**: Die Installation einer Custom-Firmware führt nicht automatisch zum Erlöschen der Produktgarantie. Schäden, die durch die Installation oder Nutzung einer Custom-Firmware entstehen oder darauf zurückzuführen sind, fallen jedoch nicht unter die Garantie. Die Nutzung erfolgt auf eigenes Risiko. Einzelheiten findest du in den [Nutzungsbedingungen von Snapmaker](https://www.snapmaker.com/terms-of-use).
>
> Custom-Firmware richtet sich an Personen mit den nötigen technischen Kenntnissen. Mach dich mit den Folgen vertraut, bevor du fortfährst.

## Erste Schritte {#getting-started}

### Installation {#installation}

Lade die Firmware aus den [ForgeU1-Releases](https://github.com/bloodf/ForgeU1/releases) herunter. Lies die [Versionshinweise](https://github.com/bloodf/ForgeU1/releases/latest) und folge der [Installationsanleitung](install.md).

Öffne **Hilfe und Dokumentation** in [Firmware Config](firmware_config.md), um die englischen Anleitungen offline zu lesen. Die Website, Firmware Config und Filament Manager unterstützen 15 Sprachen.

### Begleit-Plugins {#companion-plugins}

Nutze ForgeU1 zusammen mit [U1 Control (`u1control`)](https://github.com/bloodf/u1control), [Spooler](https://github.com/bloodf/spooler), [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator), [Embedder](https://github.com/bloodf/embedder), [Orca Organizer](https://github.com/bloodf/orca_organizer), [Spoolancer](https://github.com/bloodf/spoolancer) und [PeekForge](https://github.com/bloodf/peekforge). Siehe [Begleit-Plugins und Werkzeuge](plugins.md).

### Aus Quellcode erstellen {#building-from-source}

Die [Build-Anleitung](development.md) beschreibt das Erstellen mit Docker. Die Next.js-Dokumentationswebsite für Vercel verwendet `web/`.

## Community {#community}

Tritt dem [Snapmaker-Discord](https://discord.com/invite/snapmaker-official-1086575708903571536) bei und öffne den Kanal **#u1-printer**, um dich mit anderen ForgeU1-Nutzern auszutauschen und Hilfe zu erhalten.

## Funktionen {#features}

**Web, APIs und Konfiguration:**

- [Firmwarekonfiguration](firmware_config.md): Passe ForgeU1 über die U1-Studio-Weboberfläche, die Offline-Dokumentation oder `extended2.cfg` an
- [ForgeU1-APIs und Schnittstellenverträge](u1_apis.md): Funktionsabgleich, RFID-, Kamera-, Zustands- und KI-APIs, Druckplanung, Durchwärmen, Leisemodus und Vorabprüfungen
- [Getrennte modulare Updates](modular_updates.md): Aktualisiere Extended-Schichten (ca. 8–15 MB) und eigenständige Apps, ohne die Basis `.bin` neu zu flashen
- [Fluidd oder Mainsail](firmware_config.md#web) (wählbar): Wähle deine bevorzugte Weboberfläche mit Snapmaker-U1-Studio-Designs
- [Firmware-Updatekanäle](firmware_upgrade.md): Aktualisiere direkt aus den ForgeU1-Releases auf GitHub mit SHA-256-Prüfung
- [Druckerhostname](hostname.md): Verwende den Druckernamen oder einen eigenen Wert als Hostnamen für DHCP und lokales DNS
- [Begleit-Plugins und Werkzeuge](plugins.md): OrcaSlicer-Plugins sowie ergänzende Hardware und Desktop-Programme für ForgeU1

**Kamera und Medien:**

- [Kameraunterstützung](camera_support.md): Hardwarebeschleunigte Kameraanbindung mit WebRTC-Streaming für die interne Kamera und USB-Kameras
- [Bildschirmfernzugriff](remote_screen.md): Druckerbildschirm aus der Ferne ansehen und bedienen, optional im reinen Anzeigemodus
- [HelixScreen-Touchscreen-Oberfläche](helixscreen.md): Ersetze die originale Touchscreen-Oberfläche durch die Klipper-Oberfläche HelixScreen
- [Touchscreen-Übersetzungen](touchscreen_translations.md) – Wähle Polnisch, Italienisch oder Portugiesisch oder lade eine eigene Übersetzung hoch
- [HTTPS](https.md) – Richte Serverzertifikate und bei Bedarf die Clientauthentifizierung ein
- [Syncthing](syncthing.md) – Synchronisiere ausgewählte Ordner mit vertrauenswürdigen Geräten
- [KI fragen](assistant.md) – Prüfe den Druckerstatus und finde lokale Anleitungen, bei Bedarf mit einem Modell im Browser
- Zeitraffer: Zeichne Drucke als Zeitraffer auf. Alte Aufnahmen werden automatisch bereinigt
- [Werkzeug zur Zeitraffer-Wiederherstellung](https://github.com/horzadome/snapmaker-u1-timelapse-recovery): Stelle nicht abspielbare Zeitraffervideos wieder her

**Klipper-Anpassungen:**

- [Eigene Konfigurationsdateien für Klipper und Moonraker einbinden](klipper_includes.md): Füge über Fluidd oder Mainsail eigene Konfigurationsdateien hinzu
- [Klipper-Druck-Hooks](klipper_hooks.md): Reagiere auf `PRINT_START`, `PRINT_END` und `CANCEL_PRINT`, ohne Originalmakros zu ändern
- [Schiefstellung korrigieren](skew_correction.md): Korrigiere einen nicht rechtwinkligen XY-Rahmen mit Klippers `skew_correction` und einem Druck-Hook
- [Klipper-Anpassungen](tweaks.md): Experimentelle [TMC-Treiberoptimierungen](tweaks.md#tmc-autotune), [reduzierter Motorstrom](tweaks.md#tmc-reduced-current), [Heizbettauswahl](tweaks.md#heated-bed-type) und [Objektverarbeitung für adaptives Bettnetz](tweaks.md#object-processing-for-adaptive-mesh)
- [AFC-Lite-Stub](afc-lite.md): Experimentelle Kompatibilitätsschicht für die AFC-Oberfläche in Fluidd und Mainsail
- [Anycubic ACE über multiACE](multiace.md): Experimentelle Unterstützung für Anycubic ACE im Release-Profil `extended-multiace`
- [Panda-Breath-Bauraumheizung](panda_breath.md): Anbindung der 300-W-Bauraumheizung mit Luftfilter BIQU Panda Breath über Klipper `heater_generic`
- [Filamentzuführungen](filament_feeders.md): Wähle die Zuführungskonfiguration einschließlich größerer Vorladelänge für die [BIQU PopStation mini](filament_feeders.md#biqu-popstation-mini), ohne `filament_feed.py` oder `printer.cfg` von Hand zu bearbeiten
- [Defekten Druckkopf überbrücken](faulty_toolhead.md): Überbrücke vorübergehend einen defekten Druckkopfthermistor, um die übrigen Druckköpfe weiterzuverwenden
- [Druckkopf im laufenden Druck wechseln](switch_print_extruder.md): Verlege einen laufenden Druck mit `SWITCH_PRINT_EXTRUDER` von Hand auf einen anderen Druckkopf
- [Reserve-Druckkopf](backup_toolhead.md): Setze einen Druck auf einem anderen Druckkopf fort, wenn eine Spule klemmt oder leer ist
- [RFID-Tags für Filament](design/rfid.md): Unterstützung für NTAG213/215/216 im [OpenSpool-Format](design/openspool.md)
- [Alternative Filamenterkennung](design/rfid.md#enabling-openrfid): Alternative Erkennungsverfahren mit Unterstützung für weitere Spulen und Tags von Bambu, Creality, Anycubic und anderen
- [Spoolman-Integration](spoolman.md): Synchronisiere Filamentmetadaten automatisch und verfolge Spulen in Spoolman anhand ihrer ID oder der UID ihrer RFID-Karte. Mit [Community-Apps](spoolman.md#apps) kannst du Tags beschreiben und mit Spulen verknüpfen
- [Einrichtung von NFC-Tags und Spoolman](nfc_spoolman_setup.md): Schritt-für-Schritt-Anleitung zum Markieren und Verfolgen von Spulen in Spoolman

**Überwachung und Benachrichtigungen:**

- [Überwachung](monitoring.md): Anbindung an Prometheus, Home Assistant, DataDog und andere Überwachungssysteme
- [Push-Benachrichtigungen](notifications.md): Druck-, Fortschritts- und Fehlermeldungen mit Kamerabildern und Fehlercodes über [ntfy](https://ntfy.sh), Gotify, [Pushover](https://pushover.net), Telegram, Discord, E-Mail oder einen Webhook. Einrichtung über Firmware Config
- Moonraker-Apprise-Benachrichtigungen: Sende Druckmeldungen an Discord, Telegram, Slack und über 90 weitere Dienste ([eigene Benachrichtigungskanäle](https://github.com/noon92/pushraker/blob/main/docs/guide.md#configuration-file))

**Fernzugriff:**

- [Fernzugriff per VPN](vpn.md): Sicherer Fernzugriff über Tailscale
- [Fernzugriff über die Cloud](cloud.md): Cloudbasierter Fernzugriffsdienst für 3D-Drucker

## Hilfe {#support}

Melde [Probleme mit ForgeU1](https://github.com/bloodf/ForgeU1/issues) auf GitHub. Die Mitwirkenden an den jeweiligen Versionen findest du unter [`HEROES.md`](https://github.com/bloodf/ForgeU1/blob/develop/HEROES.md).
