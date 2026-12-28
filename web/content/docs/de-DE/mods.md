---
title: "Mods"
---

# Mods {#mods}

Unter `overlays/mods/<name>/` liegen persönliche, experimentelle Overlays außerhalb des gepflegten Builds `firmware-extended`. Wer einen eigenen Fork oder eigene Funktionen betreut, kann diese Arbeit in einem kombinierbaren Overlay-Verzeichnis bündeln, ohne einen vollständigen separaten Fork pflegen zu müssen.

## Benennung {#naming}

Verwende für das Verzeichnis eines persönlichen Mods deinen GitHub-Benutzernamen. Verwende dafür keinen Funktionsnamen:

```text
overlays/mods/<username>/
```

Das verhindert Namenskonflikte zwischen persönlichen Mods und macht klar, wer sie pflegt. Gepflegte Projekt-Mods dürfen nach einer Funktion benannt sein, wenn das Projekt ein eigenes Profil dafür veröffentlicht. Dazu gehören derzeit `devel`, `qemu`, `afc` und `multiace`.

## Mod hinzufügen {#adding-a-mod}

1. Lege `overlays/mods/<username>/` mit eigenen nummerierten Overlays an
   (`patches/`, `root/`, `scripts/`, `pre-scripts/`). Verwende denselben Aufbau wie in anderen Overlay-Gruppen. Siehe [Aufbau eines Overlays](development.md#overlay-structure).
2. Baue deine eigene Firmware mit dem Mod:
   ```bash
   ./dev.sh make build PROFILE=extended-<username>
   ```
3. Der Build wendet die kombinierbaren Mods in der angegebenen Reihenfolge an. Du kannst sie untereinander
   oder mit gepflegten Mods verbinden, etwa `extended-<username>-devel`.

### Verzeichnisaufbau {#directory-layout}

Ein Mod ist wie jede andere Overlay-Gruppe ein Verzeichnis mit nummerierten Overlays, hier unter deinem Benutzernamen. Ein Mod namens `alice`, der eine eigene Anmeldemeldung hinzufügt und einen werkseitigen Dienst deaktiviert, könnte so aussehen:

```text
overlays/mods/alice/
└── 01-custom-motd/
    ├── patches/
    │   └── etc/init.d/S50motd.patch
    ├── root/
    │   └── etc/motd
    └── scripts/
        └── 01-install-motd.sh
```

Für jedes nummerierte Verzeichnis (`01-custom-motd/`) gilt diese Reihenfolge: zuerst `pre-scripts/`, dann `patches/`, dann kopiert der Build `root/` und führt zuletzt `scripts/` aus. Bei mehreren nummerierten Verzeichnissen im selben Mod wiederholt er den gesamten Ablauf in numerischer Reihenfolge.

### Patches {#patches}

Dateien unter `patches/` sind Unified Diffs im Format `diff -u` / `git diff`. Der Build wendet sie mit `patch -p1` vom Firmware-Stammverzeichnis aus an. Der Pfad innerhalb von `patches/` entspricht dem Firmware-Pfad. Deshalb patcht `patches/etc/init.d/S50motd.patch` die Datei `$ROOTFS_DIR/etc/init.d/S50motd`:

```diff
--- a/etc/init.d/S50motd
+++ b/etc/init.d/S50motd
@@ -1,4 +1,4 @@
 #!/bin/sh
-echo "Welcome to Snapmaker U1"
+echo "Welcome to Snapmaker U1 (alice's build)"
 exit 0
```

Erzeuge den Patch gegen die Originaldatei, etwa aus `./dev.sh make extract`. Siehe [Firmware entpacken](development.md#extract-firmware). Behalte dann nur die benötigten Patch-Abschnitte.

### Dateien für das Root-Dateisystem {#root-files}

Der Build kopiert Dateien aus `root/` unverändert und unter Beibehaltung von Pfad und Dateimodus in das Root-Dateisystem der Firmware. Aus `root/etc/motd` wird etwa `$ROOTFS_DIR/etc/motd`. Verwende dies für neue Dateien. Ändere Dateien der Originalfirmware mit `patches/`. Init-Skripte und Binärdateien müssen bereits vor dem Kopieren den Modus `chmod 755` haben und mit diesem Modus im Mod-Verzeichnis `root/` eingecheckt sein. Beim Kopieren werden die Berechtigungen nicht korrigiert.

### Skripte {#scripts}

Dateien unter `scripts/` und `pre-scripts/` sind ausführbare Shell-Skripte. Die Skripte aus dem zweiten Verzeichnis laufen, bevor der Build `patches/` und `root/` anwendet. Alle laufen in der Umgebung `create_firmware.sh`, die `$ROOTFS_DIR` exportiert:

```bash
#!/usr/bin/env bash
set -euo pipefail

if [[ -z "$CREATE_FIRMWARE" ]]; then
  echo "Error: This script should be run within the create_firmware.sh environment."
  exit 1
fi

echo "Custom build by alice: $(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  > "$ROOTFS_DIR/etc/alice-build-info"
```

Verwende `scripts/` für Schritte, die Kopieren oder Patchen allein nicht abdecken. Dazu gehören erst beim Build bekannte Werte, das Herunterladen und Kompilieren einer Abhängigkeit ins Root-Dateisystem und Paketinstallationen. Statische Dateien gehören nach `root/`.

## Regeln {#rules}

- Das Projekt pflegt persönliche Mods nicht.
  Der jeweilige Autor sorgt dafür, dass sein Mod mit der aktuellen Firmware funktioniert.
- Ob Mods zusammen funktionieren, ist nicht garantiert. Verursacht eine Kombination Fehler,
  müssen die beteiligten Mods diese beheben.
- Stabile Releases enthalten standardmäßig keine Mods.
  Die gepflegten Profile `afc` und `multiace` erscheinen in stabilen Releases und Rolling-Builds als getrennte experimentelle Firmware-Images.
- Ein ausreichend ausgereifter Mod kann über einen normalen Pull Request
  in `overlays/firmware-extended/` übernommen werden.
