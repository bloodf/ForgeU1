---
title: "Aus dem Quellcode bauen"
---

# Aus dem Quellcode bauen {#building-from-source}

## Aufbau der Overlays {#understanding-overlays}

ForgeU1 ändert die Originalfirmware von Snapmaker mit Overlays. Jedes Overlay kann eine oder mehrere dieser Aufgaben übernehmen.

- Patches hinzufügen, die vorhandene Firmware-Dateien ändern
- Zusätzliche Dateien in das Root-Dateisystem der Firmware kopieren
- Skripte beim Bauen ausführen, um Komponenten zu installieren
- Funktionen aktivieren, ohne den Quellcode der Basis-Firmware zu ändern

Jedes Overlay ist eigenständig und legt mit seiner Nummer die Reihenfolge fest. So kannst du:
- Funktionen durch Ein- oder Ausschließen von Overlays aktivieren oder deaktivieren
- Eigene Änderungen ohne Konflikte hinzufügen

Für externe Komponenten siehe [Einbindung von Drittanbieter-Komponenten](design/third_party.md).

API und Kanalzuordnung für externe RFID-Leser findest du unter [Externe RFID-Leser](design/filament_detect.md).

Funktionen, die von der Hauptplatine abhängen, stehen unter [Druckerversionen](design/printer_versions.md).

## Voraussetzungen {#prerequisites}

- Git mit Submodul-Unterstützung
- Docker mit laufendem Daemon

Das Skript `./dev.sh` baut und startet einen Debian-Trixie-Container mit den nativen Build-Werkzeugen und ARM64-Cross-Compilern für den Firmware-Build. Es startet kein ARM64-Debian-System.

Verwende unter Windows WSL2 mit Docker-Desktop-Integration und lege die Arbeitskopie im Linux-Dateisystem von WSL ab, etwa unter `~/src`. Der Launcher `./dev.sh` prüft das Dateisystem der Arbeitskopie. Liegt es auf einem in WSL eingebundenen Windows-Dateisystem (`drvfs` oder `9p`), hält er vor dem Docker-Start an. Verschiebe das Repository in das Linux-Dateisystem von WSL und führe den Befehl erneut aus. Git checkt Textdateien mit LF-Zeilenenden aus, auch Skripte ohne Dateiendung. Vor dem Erzeugen des SquashFS-Images bricht der Build ab, wenn ein für das Image vorbereitetes Skript eine Shebang mit CRLF hat oder sich das Dateisystem nicht vollständig prüfen lässt.

## Quellcode-Repository {#source-repository}

Baue aus dem [ForgeU1-Repository](https://github.com/bloodf/ForgeU1). Die Next.js-Website für Vercel nutzt `web/` und wird unter [forgeu1.vercel.app](https://forgeu1.vercel.app) bereitgestellt. Die Offline-Pakete für **Hilfe und Dokumentation** auf dem Drucker stammen aus `docs/` und werden über `scripts/build_docs_bundle.py` erstellt.

### Codeberg-Spiegel verwenden {#using-codeberg-mirror}

Um `paxx12`-Abhängigkeiten für Kamera und Bildschirm von [Codeberg](https://codeberg.org/paxx12-snapmaker-u1) zu beziehen, richte in Git eine Umschreibung für das URL-Präfix `paxx12` ein.

```bash
git config --global url."https://codeberg.org/paxx12-snapmaker-u1/".insteadOf "https://github.com/paxx12/"
```

Diese globale Einstellung wirkt auf alle Repositorys, die das angegebene Präfix verwenden.

## Schnellstart {#quick-start}

Werkzeuge bauen und Firmware herunterladen:

```bash
./dev.sh make tools
./dev.sh make firmware
```

Der Build prüft Downloads anhand festgelegter SHA256-Werte. Er ersetzt einen zwischengespeicherten Download erst, wenn die neue Datei die Prüfung besteht.

Baue das ForgeU1-Profil `extended`.

```bash
./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin
```

Die Release-Workflows setzen `FIRMWARE_SOURCE_URL` auf die URL des Repositorys, in dem sie laufen. Das Image speichert die URL in `/etc/FIRMWARE_SOURCE_URL`. Andere Builds enthalten diese Datei nicht.

Eine Shell in der Entwicklungsumgebung öffnen:

```bash
./dev.sh bash
```

## Tests {#tests}

Download- und Cache-Tests ohne Download der Originalfirmware ausführen:

```bash
./dev.sh make test-downloads
```

Alle Tests ausführen:

```bash
./dev.sh make test
```

Das vollständige Testziel führt die Regressionstests für Download, Cache und Build-Prüfungen aus, baut die Firmware-Werkzeuge und prüft, ob das festgelegte Originalimage nach Entpacken und erneutem Packen bytegenau identisch ist. Falls noch nicht im Cache vorhanden, lädt es das Originalimage herunter. Die Build-Regressionstests prüfen, ob ein Windows-Dateisystem unter WSL abgelehnt und CRLF in Shebangs vorbereiteter Skripte erkannt wird.

Die Pull-Request-CI führt diese Tests aus, bevor sie die aktuellen Rolling-Profile baut. Ein neuer Lauf für denselben Pull Request bricht den älteren Lauf ab. Verschiedene Pull Requests laufen unabhängig.

## Mods {#mods}

Das Argument `PROFILE` hat die Form `<firmware>[-<mod>]*`: Ein Pflichtname für die Firmware, gefolgt von beliebig vielen optionalen Mod-Namen, jeweils mit `-` verbunden. Der Firmware-Name wählt Overlays aus `overlays/firmware-<firmware>/`. Jeder Mod-Name ergänzt Overlays aus `overlays/mods/<mod>/`. Du kannst Mods frei kombinieren, zum Beispiel `extended-devel`, `extended-qemu` oder `extended-devel-qemu`.

Führe `make mods` aus, um die aktuell verfügbaren Firmware-Varianten und Mods aufzulisten.

Unter [Mods](mods.md) findest du Namensregeln und Hinweise zum Beitragen eigener Mods.

## Overlays {#overlays}

Overlays sind nach Geltungsbereich und Build-Mods gruppiert. Die Nummer eines Overlays gibt seine Reihenfolge innerhalb der Gruppe an.

### Overlay-Gruppen {#overlay-categories}

- **common/**: Grundlegende Änderungen für alle Firmware-Builds
- **firmware-\<name\>/**: Änderungen für eine bestimmte Firmware, etwa `firmware-extended/`
- **mods/\<name\>/**: Optionale, kombinierbare Overlays. Füge zur Aktivierung `-<name>` zu `PROFILE` hinzu, etwa `mods/devel/`.

## Build-Optionen {#build-options}

- `extended-devel`: Fügt die Mod-Overlays für `devel` aus `overlays/mods/devel/` hinzu
  - zum Beispiel `./dev.sh make build PROFILE=extended-devel`
- `extended-qemu`: Fügt die Mod-Overlays für `qemu` aus `overlays/mods/qemu/` hinzu (eth0-Hotplug und hwdb-Zuordnung für virtio-touch in der QEMU-Entwicklungsumgebung)
  - zum Beispiel `./dev.sh make build PROFILE=extended-qemu`
  - QEMU-Profile verwenden gzip für SquashFS, weil der festgelegte Emulator-Kernel keine Zstandard-Dateisystemabbilder einbinden kann. Druckerprofile verwenden weiterhin Zstandard.
  - QEMU übernimmt die Uhrzeit des Hosts von der virtuellen Uhr, damit der Browser neue Anmeldesitzungen akzeptiert.
- `extended-afc`: **Experimentell, in ForgeU1-Releases enthalten.** Fügt die Mod-Overlays für `afc` aus `overlays/mods/afc/` hinzu. Sie binden das vollständige [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On) für physische AFC-Hardware wie Hubs, Puffer und Kanalsteuerung über den CAN-Bus ein. Siehe unten [Experimenteller AFC-Mod](#experimental-afc-mod).
  - zum Beispiel `./dev.sh make build PROFILE=extended-afc`
- `extended-multiace`: **Experimentell, in ForgeU1-Releases enthalten.** Fügt den gepflegten Mod `multiace` aus `overlays/mods/multiace/` für Anycubic ACE hinzu. Das Profil ist von `extended-afc` getrennt.
  - zum Beispiel `./dev.sh make build PROFILE=extended-multiace`

### Funktionen des Devel-Mods {#devel-mod-features}

Eine mit dem Mod `devel` gebaute Firmware enthält zusätzliche Entwicklungswerkzeuge:

**Entware-Paketverwaltung**

> Entware gilt als wenig vertrauenswürdig
> und kann künftig jederzeit ohne Ankündigung entfallen.

Mit dem Devel-Mod kannst du über Entware zusätzliche Pakete installieren. Initialisiere Entware nach dem Start der Devel-Firmware:

```bash
entware-ctrl init
```

Das richtet die Entware-Umgebung in `/userdata/extended/entware` ein und installiert die Startpakete.

Weitere Befehle von entware-ctrl:

- `entware-ctrl start`: Entware aktivieren (/opt einhängen)
- `entware-ctrl stop`: Entware deaktivieren (/opt aushängen)
- `entware-ctrl nuke`: Entware-Installation vollständig entfernen

Nach der Initialisierung kannst du mit `opkg` Pakete aus dem Entware-Repository installieren.

### Experimenteller AFC-Mod {#experimental-afc-mod}

> **Experimentell:** ForgeU1 pflegt den Mod `afc` nicht. Siehe
> [Mods](mods.md#rules). Der Mod kann jederzeit ohne Ankündigung ausfallen oder
> entfallen. ForgeU1-Releases enthalten ihn als optionales Profil.
> In Firmware Config bleibt er aus, bis du ihn ausdrücklich aktivierst.

Die [AFC-Lite-Kompatibilitätsschicht](afc-lite.md) im regulären Build `extended` meldet nur den Status. Der Mod `afc` ergänzt das vollständige [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On) zum Steuern tatsächlicher AFC-Hardware wie Hubs, Puffer und Kanäle über den CAN-Bus. Der Mod:

- Klont `AFC-Klipper-Add-On` beim Bauen aus Upstream nach
  `/home/lava/AFC-Klipper-Add-On`.
- Fügt udev-Regeln hinzu, die den eingebauten CAN-Bus-Chip mit 1 Mbit/s starten.
  So sind externe AFC-MCUs erreichbar. Verdrahtung und Flashen der MCU sind in [`overlays/mods/afc/docs/canbus.md`](https://github.com/bloodf/ForgeU1/blob/develop/overlays/mods/afc/docs/canbus.md) beschrieben.
- Patcht den G-Code-Metadatenparser von Moonraker und die Extruderverwaltung von Klipper
  für die virtuellen Kanalextruder von AFC.
- Bietet den Schalter **AFC-Klipper-Add-On-Plugin aktivieren** unter
  **Integrationen** in Firmware Config für Fluidd oder Mainsail. Er startet das Installationsprogramm des AFC-Klipper-Add-Ons, um es in Klipper einzubinden. Der Schalter ist auch in `extended-afc`-Builds standardmäßig aus. AFC Lite und das vollständige Add-on können nicht gleichzeitig aktiv sein. Beim Aktivieren des vollständigen Add-ons entfernt die Firmware die Konfiguration von AFC Lite. Um AFC Lite wieder zu aktivieren, deaktiviere zuerst das vollständige Add-on.

### Verzeichnisstruktur {#directory-structure}

```text
├── common/                          Core overlays applied to all builds
├── firmware-${firmware}/            Firmware-specific overlays
└── mods/${mod}/                     Optional overlays enabled by `-${mod}` in PROFILE
```

### Aufbau eines Overlays {#overlay-structure}

Jedes Overlay-Verzeichnis kann Folgendes enthalten:

- `patches/`: Patch-Dateien, die auf die entpackte Firmware angewendet werden
- `root/`: Dateien, die in das Root-Dateisystem der Firmware kopiert werden
- `scripts/`: Skripte, die während des Firmware-Builds laufen
- `pre-scripts/`: Skripte, die vor dem Haupt-Build laufen

### Reihenfolge {#application-order}

Der Build wendet Overlays in dieser Reihenfolge an:

1. Alle Overlays aus `common/` in numerischer Reihenfolge
1. Firmwarespezifische Overlays aus `firmware-${firmware}/` in numerischer Reihenfolge
1. Modspezifische Overlays aus `mods/${mod}/` in numerischer Reihenfolge für jedes `-${mod}` in `PROFILE` in der angegebenen Reihenfolge

### Funktionen in Firmware Config {#firmware-config-functions}

Overlays fügen der Firmware-Config-Seite über YAML-Dateien in `/usr/local/share/firmware-config/functions/` Einträge hinzu. Bei jedem Laden der Seite werden `get_cmd` und `if` aller Einträge ausgewertet, und Firmware Config läuft mit einem Speicherlimit von 96 MB. Bevorzuge deshalb Formen, die keinen Prozess starten:

- Ein `get_cmd`, das genau `[/usr/local/bin/extended-config.py, get, <file>, <section>, <key>, <default>]` entspricht, wird im eigenen Prozess gelesen (gleicher Parser und gleiche Standardwerte wie das Skript).
- Ein `if` mit `config` vergleicht einen Wert aus `extended2.cfg`, ohne einen Befehl auszuführen.

Statusbereiche, Einstellungen, Aktionen, Schnellaktionen und Links werden nur angezeigt, wenn ihre optionale `if`-Bedingung erfüllt ist. Eine Bedingung hat eine der folgenden Formen:

```yaml
# Ein Shell-Befehl; wahr, wenn er mit 0 endet
if: test -e /var/run/printer-v1

# Ein Konfigurationswert. `default` gilt, wenn der Schlüssel nicht gesetzt ist (ohne Angabe leer),
# `file` liest eine andere Konfigurationsdatei als extended2.cfg und muss ein absoluter Pfad sein
if: {config: [components, upgrade], default: none, is: stable}

# `is` passt auf jeden Wert einer Liste, `not` auf keinen davon
if: {config: [components, upgrade], default: none, not: [none, beta]}

# UND: Jede Bedingung der Liste ist erfüllt. `all:` wirkt wie eine einfache Liste
if:
  - test -e /etc/FIRMWARE_UPGRADE_URL
  - {config: [components, upgrade], default: none, is: [stable, beta]}

# ODER: Mindestens eine Bedingung ist erfüllt. `any` und `all` lassen sich verschachteln
if:
  any:
    - all:
        - test -e /var/run/printer-v1
        - {config: [camera, usb], default: none, is: paxx12}
    - {config: [camera, internal], default: paxx12, is: paxx12}
```

`any` und `all` brechen bei der ersten Bedingung ab, die das Ergebnis festlegt. Setze deshalb Konfigurationsprüfungen vor Befehle. Eine einfache Liste ist nur auf der obersten Ebene erlaubt; innerhalb von `any` oder `all` verwendest du `all:`.

Werte werden als Text verglichen. YAML-Boolesche Werte werden zu `true` und `false`. Setze daher `yes`, `no`, `on` und `off` in Anführungszeichen, wenn die Konfigurationsdatei diese Wörter enthält.

Ein Eintrag wird ausgeblendet und der Grund protokolliert, wenn seine Bedingung ungültig ist oder nicht ausgewertet werden kann, zum Beispiel bei einem unbekannten Schlüssel, einer leeren Liste, einem Befehl, der länger als 5 Sekunden dauert, oder einer Konfigurationsdatei, die sich nicht parsen lässt. Ein Statusbereich mit `if` wird auch ausgeblendet, solange keines seiner Elemente einen Wert hat.

Die Bedingung wird erneut geprüft, bevor eine Einstellung oder Aktion ausgeführt wird. Eine offene Seite kann daher keinen Eintrag ausführen, der nicht mehr verfügbar ist. `if` ersetzt `if_cmd`, `if_config` und das `condition` von Links. Ein Eintrag, der noch einen dieser Schlüssel enthält, wird ausgeblendet und protokolliert.

### Klipper-Patches von Upstream einbinden {#integrating-upstream-klipper-patches}

Das Overlay `11-patch-klipper` in `firmware-extended/` übernimmt neuere Klipper-Commits aus Upstream. So fügst du Patches hinzu:

1. **Commit von GitHub als Patch herunterladen:**
   ```bash
   wget https://github.com/Klipper3d/klipper/commit/16fc46fe5.patch -O 01_16fc46fe5.patch
   ```
   Hänge `.patch` an die Commit-URL an. GitHub liefert dann den Commit als Patch.

2. **Mit Reihenfolge-Präfix und Commit-Hash benennen:**
   ```text
   01_16fc46fe5.patch
   02_6d1256ddc.patch
   03_16b4b6b30.patch
   ```

3. **Im Zielpfad des Overlays ablegen:**
   ```text
   overlays/firmware-extended/11-patch-klipper/patches/home/lava/klipper/
   ```
   Das Verzeichnis `patches/` entspricht dem Stammverzeichnis der Firmware. Deshalb wendet `patches/home/lava/klipper/` Patches auf `/home/lava/klipper/` an, wo Klipper installiert ist.

4. **Nicht benötigte Patch-Abschnitte entfernen:**
   Upstream-Commits enthalten oft Änderungen an `docs/` und an der Konfiguration, die hier nicht gelten. Entferne diese Abschnitte und behalte nur die Python-Codeänderungen in `klippy/`.

5. **In der README des Overlays dokumentieren:**
   Ergänze in `11-patch-klipper/README.md` Links zu den Upstream-Commits.

## Projektstruktur {#project-structure}

```text
.
├── .github/                     Automated release builds
├── overlays/                    Overlay directories
│   ├── common/                  Core overlays for all builds
│   ├── firmware-${firmware}/    Firmware-specific overlays
│   └── mods/${mod}/             Optional overlays enabled by `-${mod}` in PROFILE
├── firmware/                    Downloaded and generated firmware files
├── scripts/                     Build and modification scripts
├── tmp/                         Temporary build artifacts
├── tools/                       Firmware manipulation tools
│   ├── rk2918_tools/            Rockchip image tools
│   └── upfile/                  Firmware unpacking tool
├── Makefile                     Build configuration
└── vars.mk                      Firmware version and kernel configuration
```

## Konfiguration {#configuration}

Bearbeite `vars.mk`, um Basis-Firmware und Kernel festzulegen.

## Firmware entpacken {#extract-firmware}

So entpackst und untersuchst du die Basis-Firmware:

```bash
./dev.sh make extract
```

Ausgabe: `tmp/extracted-<version>/` (`FIRMWARE_VERSION` aus `vars.mk`)

## Firmware aktualisieren {#upgrade-firmware}

So baust du die Firmware und installierst sie direkt auf einem verbundenen Drucker:

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@<printer-ip> <profile>
```

Beispiel:

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

Standardmäßig verwendet das Skript `snapmaker` als SSH-Passwort. So setzt du ein anderes Passwort:

```bash
PASSWORD=mypassword ./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

## Release-Ablauf {#release-process}

Das Projekt nutzt GitHub Actions und Semantic Versioning (`vMAJOR.MINOR.PATCH`) für Releases:

1. Ergänze einen Release-Abschnitt in [CHANGELOG.md](../CHANGELOG.md) oder lass `scripts/generate_changelog.py` die Commits seit dem letzten SemVer-Tag einordnen.
2. Pushe einen Versions-Tag wie `v1.0.0` auf `main` oder starte `.github/workflows/release.yaml` manuell.
3. Die CI baut die ForgeU1-Profile (`extended`, `extended-afc`, `extended-multiace`), die modularen Schichten und das App-Manifest.
4. Die CI erzeugt nach Kategorien geordnete Versionshinweise und Prüfsummen und veröffentlicht sie in GitHub Releases.

## Werkzeuge {#tools}

### rk2918_tools {#rk2918_tools}

- `afptool`: Werkzeug für Android-Firmware-Pakete
- `img_maker`: Rockchip-Images erstellen
- `img_unpack`: Rockchip-Images entpacken
- `mkkrnlimg`: Kernel-Images erstellen

### upfile {#upfile}

Werkzeug zum Entpacken von Snapmaker-Firmware-Updates.
