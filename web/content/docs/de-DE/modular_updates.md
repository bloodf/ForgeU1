---
title: "Getrennte modulare Firmware-Updates"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Getrennte modulare Firmware-Updates {#split-modular-firmware-updates}

ForgeU1 teilt Updates in drei Schichten auf. Nach dem Flashen der Basis `.bin` kannst du Extended-Funktionen und mitgelieferte Apps getrennt über die [ForgeU1-Releases](https://github.com/bloodf/ForgeU1/releases) aktualisieren.

## Schichten {#layers}

| Schicht | Release-Datei | Typische Größe | Wann sie aktualisiert wird |
|---|---|---|---|
| Basis `.bin` | `U1_<profile>_<version>_upgrade.bin` | ca. 260 MB | Neue Snapmaker-OS-Version, Kernel- oder Modul-Updates, Flashen von MCUs oder Änderungen an frühen Start- und Wiederherstellungsskripten |
| Extended-Schicht | `U1_layer_<profile>_<version>.tar.gz` | ca. 8–15 MB | Oberfläche und Backend von Firmware Config, SpoolLink, Filamentverwaltung, OpenRFID-Konfigurationen, Fluidd/Mainsail, nginx-Snippets, Hooks sowie gepatchte Python-Dateien für Klipper und Moonraker |
| Eigenständige Apps | `U1_apps_manifest_<version>.json` + `extended-pkg` | je 2–25 MB | `helixscreen`, `octoeverywhere`, `tailscale`, `multiace`, `syncthing` (`v2.2.0`) |

Das Manifest aktualisiert nur Apps, die im installierten Basisimage definiert sind. [Syncthing](syncthing.md) erfordert ForgeU1 Base ab `v1.1.0`, MultiACE das Profil `extended-multiace`.

Zentrale Startfunktionen, SSH (`S50dropbear`), `S49extended-config`, `S49modular-layer`, `extended-module`, `fake-service`, `limits-helper.sh` und Wiederherstellungsskripte bleiben stets im schreibgeschützten SquashFS-Basisimage. Eine modulare Schicht kann sie nicht überschreiben.

## Ablauf {#how-it-works}

1. Klicke in Firmware Config unter **Übersicht** oder **Updates und Sicherung** auf **Nach modularem Update suchen** (verwendet `[components] fork_upgrade`, Standard `auto`).
   - Enthält das Release `U1_apps_manifest_<version>.json`, prüft `extended-module` dessen Repository-URL-Präfix, Dateigröße in Byte und SHA256-Prüfsumme. Für jeden Eintrag prüft es den HTTPS-Hostnamen anhand der Definition des Basispakets und schreibt reine Datenüberschreibungen nach `/oem/modules/extended-pkg/<name>.override`.
   - Enthält das Release `U1_layer_<profile>_<version>.tar.gz` passend zu `/etc/BUILD_PROFILE` und in einer neueren Version, schreibt `extended-module` die Datei `/run/modular-upgrade/pending-layer.json`.
2. Klicke auf **Modulare Extended-Schicht installieren**. Die Funktion lädt die Schicht herunter, prüft Größe und SHA256-Prüfsumme, entpackt sie sicher nach `/oem/modules/extended/layer-<version>`, prüft `manifest.json` (`profile` und `base_version`), ändert atomar die symbolischen Links `active`/`previous` und startet neu.
3. Beim Start führt `S49modular-layer` den Schritt `extended-module boot-activate` nach `S49extended-config` und vor `S49nginx_conf`, `S50dropbear`, `S60klipper`, `S61moonraker` und `S90lmd` aus.
   - Schreibgeschützte Bind-Mounts ersetzen `bind_dirs` und `bind_files`. Die Ausnahme ist `etc/nginx/fluidd.d`, das zuerst ein schreibbares, tmpfs-gestütztes `overlayfs` versucht, damit `bespok3d-pkg` symbolische Links `web-location` anlegen kann. Falls `overlayfs` nicht verfügbar ist, wird ein schreibgeschützter Bind-Mount verwendet.
   - `overlay_dirs` (`klippy`, `moonraker`, `origin_printer_data/config`) versuchen zuerst ein schreibbares, tmpfs-gestütztes `overlayfs`, dann ein schreibgeschütztes `overlayfs`. Wenn `overlayfs` nicht verfügbar ist, verwenden sie schreibgeschützte Bind-Mounts pro Datei.
4. `S99modular-confirm` prüft im Hintergrund bis zu 30-mal im Abstand von 3 s (insgesamt ca. 90 s) und führt `extended-module confirm-boot` aus, sobald Moonraker mit HTTP `200` oder `401` auf `http://127.0.0.1:7125/server/info` antwortet, Firmware Config mit HTTP `200` auf `http://127.0.0.1:9091/api/enabled` antwortet (wenn `[web] firmware_config` auf `true` steht und `/oem/printer_data/.fluidd` existiert) und Klipper (`klippy.py`) läuft. Klipper muss dafür nicht `ready` melden. `S50nginx` und `S90lmd` werden nicht geprüft. Wenn ein anderer Dienst trotz bestandener Prüfungen ausfällt, nutze **Modulare Schicht zurücksetzen** oder führe `extended-module rollback` von Hand aus.

## Sicherheit und Wiederherstellung {#safety-and-recovery}

- **Bindung an die Basisversion:** Schichten erfordern eine exakte Übereinstimmung bei `/etc/BASE_VERSION`. Flashst du eine neuere vollständige Datei `.bin` mit anderer Basisversion, deaktiviert `boot-activate` die veraltete Schicht und startet sauber mit der Basis.
- **Schutz vor Neustartschleifen:** Wenn zwei aufeinanderfolgende Starts `confirm-boot` nicht erreichen, setzt `S49modular-layer` automatisch `active` auf `previous` zurück. Wenn `previous` fehlt, deaktiviert es die Schicht und startet mit der Basis.
- **Manuell zurücksetzen:** Klicke in Firmware Config auf **Modulare Schicht zurücksetzen** oder führe `extended-module rollback` per SSH aus.
- **USB-Wiederherstellung:** `extended-recover.txt` löscht `active`, `.boot-pending` und `/oem/modules/extended-pkg/*.override`. `full-recover.txt` entfernt `/oem/modules` vollständig.
- **Sicherheit der Überschreibungen:** `extended-pkg` führt niemals `source` auf Dateien vom Typ `.override` aus. Es liest nur `PKG_VERSION`, `PKG_URL` (`https://`), `PKG_SHA256` (64 Hexadezimalzeichen) und `PKG_STRIP_COMPONENTS` (`0` oder `1`).

## Modulare Pakete lokal erstellen {#building-modular-artifacts-locally}

```bash
BUILD_MODULAR_LAYER=1 ./dev.sh make build PROFILE=extended OUTPUT_FILE=U1_extended_local_upgrade.bin
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_apps_manifest.py \
  --version local \
  --source-url https://github.com/bloodf/ForgeU1 \
  --output U1_apps_manifest_local.json
```

## Modulare Updates deaktivieren {#disabling-modular-updates}

Setze **Integrationen → Modulare Updates (Schicht und Apps)** auf **Deaktiviert** (`[components] modular_updates: false` in `extended2.cfg`).
