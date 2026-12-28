---
title: "Bespok3d-Plugins"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Bespok3d-Plugins {#bespok3d-plugins}

ForgeU1 enthält `bespok3d-pkg`, eine unabhängig entwickelte Paketverwaltung unter GPL-3.0. Damit kannst du kompatible Community-Plugins im Format `.b3` im Katalog von [Bespok3d](https://github.com/Bespok3d) suchen und installieren, ohne Firmware Config zu verlassen.

Die Bespok3d-Mitwirkenden pflegen das Format `.b3` und den Katalog unter `AGPL-3.0-or-later`. ForgeU1 enthält weder Bespok3d-Quellcode noch Archive im Format `.b3`. Der Drucker lädt Pakete bei Bedarf über HTTPS herunter.

## Ablauf auf ForgeU1 {#how-it-works-on-forgeu1}

Öffne in [Firmware Config](firmware_config.md) **Updates und Plugins** und wähle den Bereich **Bespok3d**:

1. Klicke auf **Katalog aktualisieren**, um `index.json` von `Bespok3d/main-index` abzurufen.
2. Sieh dir Einträge mit der Kennzeichnung **Kompatibel** an, etwa `panda-pwr`, `u1-audio` oder `layer-intervalometer`.
3. Installiere, aktualisiere oder deinstalliere Plugins und steuere ihre Dienste (`start`, `stop`, `restart`) direkt in der Weboberfläche.

ForgeU1 lässt das originale `S90lmd` unangetastet und führt Plugin-Hintergrunddienste unter `S99bespok3d-plugins` mit einem cgroup-Speicherlimit von `96M` und optionaler Überwachung durch `fake-service` aus.

## Konfliktschutz und Prüfung {#conflict-guards-and-verification}

Vor der Installation eines Archivs im Format `.b3` prüft `bespok3d-pkg` Folgendes:

- Lehnt Plugins ab, die bereits in ForgeU1 integriert sind, darunter `fluidd`, `mainsail`, `camera-hw-accel`, `remote-screen`, `spoolman`, `tailscale`, `octoeverywhere`, `pushraker`, `moonraker-auth`, `afc-lite`, `panda-breath`, `timelapse`, `u1-base-*` und `rfid-*`.
- Lehnt `install.instrument`-Diffs, Dateien unter `kernel-module` und Dateikonflikte mit Pfaden ab, die das Plugin nicht verwaltet.
- Lehnt URLs ohne HTTPS, zu große Archive (`> 48 MB`), absolute Pfade, Pfadausbrüche über `..`, symbolische Links in ZIP-Dateien und nicht in `manifest.json["files"]` aufgeführte Dateien ab (außer `manifest.json` und `manifest.json.sig`).
- Prüft die Katalogprüfsumme `fingerprint` zur Änderungserkennung, sofern vorhanden, sowie jeden Eintrag `sha256` in `manifest.json["files"]`. Separate GPG-Signaturen (`manifest.json.sig`) werden noch nicht geprüft.

Jede installierte Datei und jede Dienstbeschreibung wird in `/oem/bespok3d/installed/<name>.json` erfasst, damit bei der Deinstallation alle angelegten symbolischen Links und Dienstbeschreibungen entfernt werden.

## Aktive modulare Schicht und nginx-Prüfungen {#active-modular-layer-requirement-and-nginx-checks}

- **Schreibbare Root-Dateisystem-Overlays:** Dateien unter `/etc/nginx/fluidd.d` (`web-location`), `/home/lava/klipper/klippy/extras` (`klipper-extra`) oder `/home/lava/moonraker/moonraker/components` (`moonraker-component`) erfordern eine aktive [modulare Extended-Schicht](modular_updates.md), damit `extended-module boot-activate` diese Verzeichnisse mit einem schreibbaren, tmpfs-gestützten `overlayfs` einbindet. Beim Start aus dem SquashFS-Basisimage ohne aktive modulare Schicht bleiben die Verzeichnisse schreibgeschützt. `bespok3d-pkg` lehnt die Installation bereits bei der Prüfung des Schreibzugriffs ab.
- **nginx-Prüfung:** `bespok3d-pkg` prüft die nginx-Konfiguration mit `nginx -t` bei Installation und Update und setzt die Änderungen bei Fehlern zurück. Beim Start prüft es sie während `S49zbespok3d-relink`, legt `/var/log/nginx` und `/var/cache/nginx` bei Bedarf an und entfernt bei fehlgeschlagener Prüfung die Verknüpfungen zu `bespok3d-*`-Snippets, damit `S50nginx` starten kann. Ein laufendes `nginx` wird nach Installation oder Deinstallation nicht automatisch neu geladen. Lade `S50nginx` neu oder starte den Drucker neu, damit neue oder entfernte Routen wirksam werden.

## Konfiguration {#configuration}

Schalte Bespok3d-Plugins unter **Einstellungen → Integrationen → Bespok3d-Plugins (.b3)** oder in `extended2.cfg` ein oder aus:

```ini
[components]
bespok3d_plugins: true
```

Befehle auf dem Drucker:

```sh
bespok3d-pkg refresh
bespok3d-pkg status --json
bespok3d-pkg install panda-pwr
bespok3d-pkg service restart panda-pwr
bespok3d-pkg uninstall panda-pwr
```
