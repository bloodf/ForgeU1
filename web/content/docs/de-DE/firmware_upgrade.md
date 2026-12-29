---
title: "Firmware-Updatekanäle"
---

# Firmware-Updatekanäle {#firmware-upgrade-channels}

ForgeU1 bezieht Updates direkt aus den GitHub-Releases von [`bloodf/ForgeU1`](https://github.com/bloodf/ForgeU1/releases) über Firmware Config und blockiert OTA-Prüfungen bei Snapmaker und `paxx12`.

## Updates über die ForgeU1-Releases auf GitHub {#forgeu1-github-releases-updates}

Jeder Build von `bloodf/ForgeU1` (lokal, Pull Request, Rolling-Build oder Release) hinterlegt `https://github.com/bloodf/ForgeU1` in `/etc/FIRMWARE_SOURCE_URL`, lässt `/etc/FIRMWARE_UPGRADE_URL` weg und lehnt Upstream-Spiegel-URLs von `paxx12` beim Build (`01_store_version.sh`) und beim Start (`10-firmware-imposter.sh`) ab. Drucker, die noch mit der alten Quell-URL `bloodf/SnapmakerU1-Extended-Firmware` geflasht wurden, können weiterhin geprüfte Release-Dateien von `bloodf/ForgeU1` herunterladen.

Stelle den Kanal in Firmware Config unter **Integrationen → Firmware-Updatekanal** ein. Die Einstellung wird in `extended/extended2.cfg` gespeichert:

```ini
[components]
fork_upgrade: auto   # or: stable, testing, rolling, none
```

- **auto** (Standard) prüft `rolling`, wenn `/etc/FULLVERSION` den Wert `-develop-` enthält, und `stable` bei Release-Builds.
- **stable** fragt `https://api.github.com/repos/<owner>/<repo>/releases/latest` nach dem neuesten Build ab, der keine Vorabversion ist.
- **testing** fragt `https://api.github.com/repos/<owner>/<repo>/releases?per_page=10` ab und wählt die neueste Version, die weder ein Entwurf noch `rolling` ist.
- **rolling** fragt `https://api.github.com/repos/<owner>/<repo>/releases/tags/rolling` nach dem Rolling-Build `develop` ab.
- **none** deaktiviert die ForgeU1-Updateprüfung und blendet **Nach Firmware-Update suchen** aus.

Die Updatefunktion läuft aus Firmware Config (`fork-firmware-upgrade.py`) mit `/usr/local/bin/curl` (sofern installiert) und `--proto =https --proto-redir =https`. Sie braucht weder Snapmaker Cloud noch einen Neustart beim Kanalwechsel:

1. **Nach Firmware-Update suchen** liest `/etc/FIRMWARE_SOURCE_URL`, `/etc/BUILD_PROFILE` (`extended`, `extended-afc` oder `extended-multiace`) und `/etc/FULLVERSION` und ermittelt die Datei `U1_<profile>_*_upgrade.bin` für das aktuelle Profil. Die Funktion prüft, ob die Download-URL mit dem zulässigen Präfix `bloodf/ForgeU1` oder dem auf dem Gerät eingestellten GitHub-Repository-Präfix beginnt. Sie liest die Dateigröße in Byte und die SHA256-Prüfsumme aus der Tabelle `## Checksums` in den Versionshinweisen, vergleicht die Release-Version mit `/etc/FULLVERSION` und schreibt bei einem verfügbaren Update `/run/fork-upgrade/pending.json` in ein Verzeichnis mit Modus `0700`.
2. **Firmware-Update installieren** erscheint, wenn `/run/fork-upgrade/pending.json` vorliegt. Die Funktion prüft, ob `pending.json` zu `/etc/BUILD_PROFILE` und zum zulässigen Repository-Präfix `releases/download/` auf `github.com` passt, lädt die passende Datei `.bin` ausschließlich über HTTPS herunter und prüft die exakte Dateigröße in Byte sowie die SHA256-Prüfsumme anhand der geprüften Release-Metadaten. Bei Abweichungen löscht sie die temporäre Datei und bricht ab. Stimmen die Werte überein, führt sie `/home/lava/bin/systemUpgrade.sh upgrade all /userdata/firmware_upgrade.bin` aus.

Firmware Config und die Update-API des Touchscreens zeigen die Absätze und Listenpunkte aus `## Notice` vor den Änderungen der Version an. Lesen Sie diese Warnungen, bevor Sie ein Basisimage oder eine modulare Schicht installieren.

Bei Builds mit der älteren Aktion **Firmware-Update installieren** prüft der Drucker die gespeicherte Download-URL, bevor er `curl` ausführt. Er akzeptiert nur Release-Dateien aus dem in `/etc/FIRMWARE_SOURCE_URL` angegebenen GitHub-Repository und lädt sie ausschließlich über HTTPS herunter. Fehlt die Datei, verwendet er `bloodf/ForgeU1`.

Sowohl `firmware-upgrade-install` als auch `fork-firmware-upgrade-install` setzen `block_while_printing: true`, damit Firmware Config während eines aktiven Drucks kein Update startet.

Die Implementierung steht in [`overlays/firmware-extended/40-feature-upgrade-firmware`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/40-feature-upgrade-firmware).

Für kleinere Updates von etwa 8–15 MB ohne erneutes Flashen des vollständigen Images `.bin` siehe [Getrennte modulare Firmware-Updates](modular_updates.md).

## MCU-Firmware {#mcu-firmware}

Die Originalfirmware flasht bei jedem Update die Haupt-MCU und alle Druckkopf-MCUs. Ist **Integrationen → Flashen aktueller MCUs überspringen** aktiv (`[components] skip_current_mcu_flash: true` in `extended/extended2.cfg`), liest `systemUpgrade.sh` zuerst die laufende Version jeder MCU und überspringt alle, auf denen bereits die Version aus der Update-Datei läuft. Dadurch gehen Updates zwischen Builds mit derselben Originalbasis schneller. MCUs mit abweichender oder nicht lesbarer Version werden weiterhin geflasht.

Standardmäßig (`skip_current_mcu_flash: false`) flasht `systemUpgrade.sh` wie die Originalfirmware alle MCUs.

```ini
[components]
skip_current_mcu_flash: false   # or: true
```

Die bisherige Firmware führt das Update durch. Deshalb greift die Einstellung erst ab dem nächsten Firmware-Update.

Die Implementierung steht in [`overlays/firmware-extended/45-feature-skip-current-mcu`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/45-feature-skip-current-mcu).

## OTA-Endpunkt der Touchscreen-Oberfläche {#touchscreen-gui-ota-endpoint}

Solange du bei Snapmaker Cloud angemeldet bist, fragt die Originalfirmware regelmäßig bei `https://id.snapmaker.com/api/device/firmware/latest` nach einem neuen Build.

ForgeU1 leitet Updateabfragen an `unisrv` über `libfirmware-imposter.so` (`10-firmware-imposter.sh`) an `https://forgeu1.vercel.app/api/device/firmware/latest` um, sofern `[components] fork_upgrade` nicht auf `none` steht. Es übermittelt nur nicht personenbezogene Build-Parameter: `channel`, `version`, `fullversion` (Basis `/etc/FULLVERSION`), `build_version` und `build_profile`. `libfirmware-imposter.so` entfernt den Header `Authorization` sowohl aus der umgeschriebenen Anfrage `/latest` als auch aus Folgeanfragen an denselben Ursprung, etwa `/api/device/firmware/upgrade_desc` und `/api/device/firmware/current`.

ForgeU1 lässt `/etc/FIRMWARE_UPGRADE_URL` weg, blendet die alte Option `components.upgrade` in Firmware Config aus und lehnt Spiegel-URLs von `paxx12` und `snapmakeru1-extended-firmware.pages.dev` sowohl beim Build als auch beim Start ab.
