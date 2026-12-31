---
title: "Änderungen im Fork"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Änderungen im Fork {#fork-changes}

[ForgeU1](https://github.com/bloodf/ForgeU1) ist ein `GPL-3.0-or-later`-Fork von [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware). Er kombiniert die originale Snapmaker-U1-Firmware `2.2.0.262` mit Community-Patches und Rückportierungen aus `Snapmaker/u1-klipper` und `Snapmaker/u1-moonraker`. ForgeU1 ist unabhängig von Snapmaker.

## Fork-Identität und Build-Konfiguration {#fork-identity-and-build-configuration}

- **Repository:** `bloodf/ForgeU1` (umbenannt von `bloodf/SnapmakerU1-Extended-Firmware`, Hinweise in [README.md](../README.md), [RELEASE.md](../RELEASE.md) und [RELEASE.dev.md](../RELEASE.dev.md)).
- **Originalfirmware als Basis:** `2.2.0.262` (`U1_2.2.0.262_20261207151246_upgrade.bin`, in [vars.mk](../vars.mk) konfiguriert).
- **Versionsschema:** Releases folgen Semantic Versioning (`vMAJOR.MINOR.PATCH`, ab `v1.0.0`, Standard in `FORGEU1_VERSION` in [vars.mk](../vars.mk)) über [`scripts/next_version.sh`](../scripts/next_version.sh) und [`scripts/generate_changelog.py`](../scripts/generate_changelog.py). Ältere Upstream-Tags `*-paxx12-*` bleiben unberücksichtigt. Manuell ausgelöste Rolling-Vorschauen verwenden `v<next>-develop-<sha>` und Pull Requests `v<next>-pr<num>`. `GET /firmware-config/api/capabilities` behält `"fork": "bloodf"` und `"codename": "bloodf"` aus Kompatibilitätsgründen für `u1control` bei.
- **OTA-Updates:** Jeder Build schreibt `https://github.com/bloodf/ForgeU1` (`FORK_SOURCE_URL` in [vars.mk](../vars.mk)) nach `/etc/FIRMWARE_SOURCE_URL` und lehnt beim Bauen und beim Start Upstream-Upgrade-Spiegel `paxx12` ab. Drucker, auf denen `bloodf/SnapmakerU1-Extended-Firmware` bereits installiert ist, dürfen weiterhin `bloodf/ForgeU1`-Release-Dateien herunterladen. In Firmware Config steht der **Firmware-Upgrade-Kanal** standardmäßig auf `auto` (`stable` in Release-Builds, `rolling` in Rolling-Builds). Er unterstützt `testing` und `none`, prüft Repository-Präfix, Build-Profil, Größe und SHA-256-Prüfsumme vor dem Flashen und nutzt `/usr/local/bin/curl` mit Weiterleitungen nur über HTTPS. Das lokale USB-Update aus der [Installationsanleitung](install.md) bleibt verfügbar.
- **Schutz für Cloudflare Pages:** [`.github/workflows/cloudflare_pages.yaml`](../.github/workflows/cloudflare_pages.yaml) ist auf `paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware` beschränkt. Pushes auf den Fork lösen daher keine Upstream-Dokumentationsdeployments aus.
- **Upstream-Abgleich:** Upstream-Änderungen werden über `git merge upstream/develop` übernommen. Dateien zur Fork-Identität und übernommene PR-Branches liegen weiterhin über den Upstream-Commits.

## ForgeU1 develop {#forgeu1-develop}

- In `64-app-openrfid` erkennt OpenRFID den Creality-Materialcode `01004` als Hyper Stardust PLA. Für Trocknungstemperatur und Trocknungszeit meldet es jeweils `0`, weil das Profil keine Trocknungsdaten angibt.
- HelixScreen wurde von `1.1.6` auf `1.1.7` aktualisiert. Die neue Version enthält Upstream-Korrekturen für die U1-Ansichten zu Input Shaper und Bettschrauben und verhindert, dass der Druckkopf während eines Drucks über die Bewegungsansicht verfahren wird. Wenn HelixScreen bereits installiert ist, führen Sie nach dem Firmware-Update in Firmware Config **HelixScreen aktualisieren** aus. Nicht auf einem echten U1 getestet.
- Pushraker `0.4.10` ersetzt `0.4.9`, begrenzt den Speicher von Benachrichtigungsvorlagen und sendet Benachrichtigungen auch für G-Code-Dateien mit ungewöhnlicher Druckzeit, ungewöhnlichem Gewicht oder Dateinamen.

## ForgeU1 1.3.0 {#forgeu1-130}

Installieren Sie die vollständige Base-Datei `.bin` für Ihr Profil, um den Manifestleser in `extended-module` zu aktualisieren. Diese Version wurde noch nicht auf einem echten U1 getestet.

- Das experimentelle Profil `extended-multiace` verwendet jetzt multiACE `2.02`. Firmware Config und das Installationsprogramm ignorieren ältere lokale Versionsvorgaben wie `2.01.1`. Aktualisieren Sie das Paket separat, wenn der Drucker im Leerlauf ist. Der Drucker startet dabei neu.
- In `64-app-openrfid` erkennt OpenRFID jetzt 72 weitere TigerTag-Marken-IDs (insgesamt 210), und die Vorlage `vendor` zeigt die zugehörigen Namen an. Für diese 72 zuvor unbekannten Marken ändert sich die `unique_id`, was für eigene Exporter relevant ist.
- Die TigerTag-Material-ID 10222 (MABS) wird jetzt erkannt und als `ABS` gemeldet. Die übrigen Materialzuordnungen bleiben unverändert. Die Temperaturen stammen weiterhin vom Tag. MABS und ABS haben nun unterschiedliche `unique_id`-Werte.
- In `64-app-openrfid` akzeptiert `headers` unter `[webhook_exporter]` in `openrfid_user.cfg` jetzt ein JSON-Objekt mit Namen und Werten als Text, zum Beispiel `headers = {"X-Source": "OpenRFID"}`. Ohne Header die Option weglassen oder `{}` verwenden. Eine leere Option, `null` oder ein anderer ungültiger Wert verhindert nur diesen Webhook, der Dienst läuft weiter. Sendefehler werden ohne die URL protokolliert.
- In `64-app-openrfid` behält OpenRFID jetzt den Farbmodus (`MULTI_MODE`) von Snapmaker-M1-Tags bei, sodass Farbverläufe nicht als Farbsegmente angezeigt werden.
- In `64-app-openrfid` meldet OpenRFID für Snapmaker-M1-Tags mit dem Subtyp-Code 0 jetzt wie die Originalfirmware einen leeren Subtyp statt `Reserved`. Die `unique_id` ändert sich nicht.
- In Firmware Config wird eine gespeicherte Einstellung bestätigt, sobald die Einstellungen neu geladen sind, ohne auf langsamere Status- oder Update-Abfragen zu warten.

## ForgeU1 1.2.0 {#forgeu1-120}

Installieren Sie die vollständige Base-Datei (`.bin`) für Ihr Profil, um SSH, Startskripte, Kameraprogramme, den Prometheus-Exporter, HTTPS-Tools und `rsync` zu aktualisieren. Diese Version wurde noch nicht auf einem physischen U1 getestet.

- `64-app-openrfid` enthält `OpenRFID#40` (das Layout von OpenTag3D 2.004, sodass 2.004-Tags keine Warnung wegen einer neueren Version mehr protokollieren) und `OpenRFID#31` (ein Update der TigerTag-Datenbank mit 17 neuen Materialien und 20 neuen Marken).
- Die als root laufenden Dienst-Hooks (`38-feature-spoollink`, `46-feature-u1-apis`, `60-app-camera`) und die WLAN-Persistenz (`49-feature-wifi-persistence`) bereiten temporäre Dateien in `/oem/.hook-tmp` (`0700`) vor, das nur root zugänglich ist und außerhalb der Verzeichnisse von `lava` liegt. Die Kamera-Hooks fixieren eine vorhandene Konfiguration mit einem Hardlink, bevor sie `.bak`-Sicherungen kopieren.
- `S49extended-config` und `S49modular-layer` synchronisieren die Standarddateien mit `sync-extended-config` und überspringen dabei Pfade, in denen `printer_data`, `config`, `extended` oder ein Unterordner ein Symlink ist. Die Wiederherstellung (recovery) überspringt jeden vorhandenen `extended.backup.N`-Eintrag, auch Symlinks. Das Wiederherstellen der Konfiguration in `firmware-config.py` bereitet die Dateien in `/oem/.firmware-config-restore` (`0700`) vor, das nur root zugänglich ist, verwendet `lchown` und lehnt Symlinks an den Staging- oder Austauschzielen ab. Als root ausgeführt, lehnt `extended-config.py` Konfigurationen ab, die Symlinks sind, und ruft `fchown` nur für Lock-Dateien auf, die es exklusiv erstellt. Beim Lesen und Sperren weist es außerdem nicht reguläre Dateien wie FIFOs zurück. Die Pull-Request-CI führt `test_extended_config_sync.py` aus.
- `67-app-monitoring` aktualisiert `prometheus-klipper-exporter` auf `v0.19.0`, das die U1-Collectors upstream mitbringt, und behält die Hex-Prüfung der Filamentfarbe von ForgeU1 bei. Die übrigen Messwerte eines Extruders werden auch exportiert, wenn `temperature` fehlt oder `null` ist. Fehlende Felder werden ausgelassen, gemeldete Nullwerte bleiben erhalten.
- `60-app-camera` verwirft überzählige V4L2-Frames vor dem Kodieren, sodass die Streams der internen Kamera die angeforderte Bildrate einhalten.
- Die Init-Skripte für Remote-Bildschirm, OpenRFID, Cloud, VPN und Prometheus-Exporter melden `FAIL`, wenn sich der Daemon nicht starten lässt. `extended-pkg` meldet einen Fehler, wenn es ein Paket nicht entfernen kann.
- `30-feature-ssh` speichert `authorized_keys_root` und `dropbear_ed25519_host_key` in `/oem/dropbear/` (`0700`), auf das nur root zugreifen kann, außerhalb von `/oem/printer_data/`, das `lava` gehört. Vorhandene Dateien werden einmalig migriert und alte Symlinks unter `/root/.ssh/authorized_keys` neu gesetzt. `authorized_keys_lava` bleibt in `/oem/printer_data/dropbear/`. Schlüsselspeicher, die keine regulären Dateien sind, etwa FIFOs oder Verzeichnisse, werden abgelehnt, damit `S50dropbear` beim Booten nicht hängen bleibt. [SSH-Zugriff](ssh_access.md) erklärt, wie sich ein migrierter Host-Schlüssel neu erzeugen lässt.
- Als root ausgeführte Dienst-Hooks (`60-app-camera`, `38-feature-spoollink`, `46-feature-u1-apis` und `69-app-helixscreen`) prüfen die Pfade unter `printer_data` auf Symlinks und schreiben Konfigurationsdateien atomar über temporäre Dateien. So werden Überschreiben über Symlinks und das Ausbrechen rekursiver `chown`-Aufrufe verhindert.
- Das ältere `18_firmware_upgrade.yaml` speichert den Status eines ausstehenden Upgrades in `/run/firmware-upgrade` (`0700`), auf das nur root zugreifen kann, statt in `/tmp`. `export-extended-config` erstellt Backups mit Pythons `tarfile` und lässt Hardlinks mit abweichendem Eigentümer sowie Symlinks aus, die aus `extended/` und `/usr/local/share/` hinausführen.
- Die CI für Pull Requests führt `test_init_launch.py`, `test_dropbear_keys.py` (auch gegen das originale `S50dropbear`), `test_camera_hooks.py`, `test_fps_pacer.py`, `test_moonraker_hook.py`, `test_config_backup.py` und die `#941`-Testsuiten für Moonraker-Vorschaubilder in Unterverzeichnissen (`test_metadata_thumbnails_941.py` und `test_metadata_thumbnails_941_slic3rpe.py`) aus.
- `64-app-openrfid` übernimmt `OpenRFID#28`, die Heizbettkorrektur aus `OpenRFID#32` und die robustere Mehrfarbenverarbeitung aus `OpenRFID#37`. Ist `bed_temp` nicht gesetzt, greift OpenTag3D auf `min_bed_temp` oder `max_bed_temp` zurück. TigerTag meldet die Heizbetttemperatur vom Tag statt `0`. OpenSpool ignoriert Werte von `additional_color_hexes`, die keine Liste sind, und bezieht alle dekodierten Farben in den Hash für `unique_id` ein.
- Die CI für Pull Requests führt `spool_history_test.py`, `test_openrfid_wrapper.py`, `test_helixscreen_wifi_hook.py` und `test_multiace_config_sanitizer.sh` aus. Der eigenständige Wrapper-Test wird in der Testschleife für das installierte OpenRFID-Paket übersprungen.
- `48-feature-https` aktualisiert `acme.sh` auf `3.1.8` und `dnspython` auf `2.9.2`. `forgeu1-https` fordert `ec-384`-Schlüssel an und nutzt die gestufte Schlüsselrotation von `acme.sh` bei `--issue`, damit geplante Verlängerungen bestehende `ec-256`-Zertifikate ohne `--force` umstellen.
- `01-system-utils` baut `rsync` `3.2.9` (3.2 LTS) aus dem Quellcode gegen OpenSSL 3 und übernimmt die Sicherheits- und Datensicherheitskorrekturen aus `3.2.8` und `3.2.9` bei unverändertem Protokoll 31.

- `octoeverywhered` liest den Moonraker-API-Schlüssel im Dienst selbst. So erscheint er weder in den JSON-Startargumenten noch in der Umgebung, im Startprotokoll oder in `syslog`. Der Dienst legt eine fehlende `octoeverywhere.conf` mit Modus `0600` an, lehnt symbolische Links ab und bricht den Start ab, wenn er die Begleitkonfiguration nicht schreiben kann. Wenn Sie OctoEverywhere mit aktivierter Moonraker-Authentifizierung genutzt haben, erneuern Sie nach dem Update Ihren Moonraker-API-Schlüssel.
- `15_settings_security.yaml` übergibt das neue Moonraker-Passwort für `admin` über die Standardeingabe (`--data-binary @-`) statt über die Befehlszeile an `curl`. `extended-config.py` öffnet Sperrdateien mit `O_NOFOLLOW` und schließt den Deskriptor bei Fehlern. `S49extended-config` entfernt defekte symbolische Links vor dem Kopieren der Standarddateien und stellt so `extended2.cfg` vor der SSH-Wiederherstellung per USB wieder her.
- `30-helixscreen.sh` prüft vor dem Zugriff, ob `/oem/printer_data/gui/wpa_supplicant.conf` oder ein übergeordnetes Verzeichnis ein symbolischer Link ist. Das Skript setzt den Modus der gespeicherten WLAN-Konfiguration auf `0600` und startet `wpa_supplicant` bei einem Fehler von `chmod` oder `chown` nicht neu.
- `S99openrfid` übergibt `/var/run/openrfid.cfg` an `openrfid.py`. Das Skript schreibt die zusammengeführte Konfiguration mit `O_NOFOLLOW` und setzt den Dateimodus auf `0600`. Es öffnet das Protokollverzeichnis mit `O_DIRECTORY | O_NOFOLLOW`, prüft `openrfid.log` mit `fstat` und folgt bei der Rotation um Mitternacht und beim Löschen alter Sicherungen keinen symbolischen Links. Bei abgelehnter Dateiprotokollierung bleiben `syslog` und `stderr` aktiv.
- `OpenRFID#47` OpenRFID wiederholt Leseversuche bei leerer UID bis zur bisherigen Grenze. Anfragen, die während eines Scans eingehen, behalten alle Versuche.
- `#725` SpoolLink erfasst den Verbrauch in Millimetern pro Spule im Auftragsverlauf von Moonraker (`spool_usage`). Moonraker verwendet für dieses Verlaufsfeld die Tracking-Strategie `basic`.
- `#1031` Die SSH-Diagnose per USB wartet im Hintergrund bis zu 90 Sekunden auf das Dropbear-Banner und eine IPv4-Adresse mit globalem Gültigkeitsbereich auf `eth0` oder `wlan0` (per DHCP oder statisch).
- `#1023` `#981` Firmware Config wertet `if_config` im eigenen Prozess aus und nutzt höchstens zwei Threads für Lesevorgänge.
- `stream-webrtc` sendet Angebote mit `"iceServers": []`, damit Fluidd `v1.39.0` später eintreffende ICE-Kandidaten weiterleitet.
- `#553` `#1029` Die Anleitungen behandeln alle fünf eigenständigen Pakete einschließlich Syncthing `v2.2.0`. Sie erklären, wie der U1 Zeitraffer mit der internen Kamera aufnimmt und wie `fix_timelapse` vorhandene Bilder retten kann.
- Alle Update-Clients behalten sämtliche Abschnitte mit der Überschrift `## Notice` bei. Der ältere OTA-Client prüft vor dem Download die Quell-URL der Firmware.
- Das eigenständige OctoEverywhere-Paket wechselt von `5.4.1` auf `5.5.2`.
- `OpenRFID#36` OpenRFID liest die zweite und dritte Farbe von TigerTag-Etiketten.
- `OpenRFID#42` OpenRFID erkennt alle 18 serienmäßigen Snapmaker-Materialtypen einschließlich `PEBA` und `TPE`.
- `#1034` Die SpoolLink-Tests prüfen die Komponentenabfrage strikt und bestätigen, dass ein erneuter Kartenscan die Spule auch ohne die Moonraker-Komponente `spoolman` wieder lädt.

## ForgeU1 1.1.0 {#forgeu1-110}

- ForgeU1 enthält die Änderungen aus `upstream/develop` bis `cf0fc0d8`. HelixScreen `1.1.6` und der eigene Assistent anstelle von `#1026` bleiben erhalten.
- Base `1.1.0` ermöglicht die Wiederaufnahme des RTSP-Streams pro Client und ergänzt Prometheus-Messwerte für alle vier Hotends, das aktive Werkzeug und die Kanäle der Filamentzufuhr.
- Firmware Config und Filament Manager verwenden eine gemeinsame Spracheinstellung im Browser. Die Weboberflächen und die Website unterstützen 15 Sprachen, darunter Hebräisch. Die [Offline-Anleitungen](firmware_config.md) bleiben auf Englisch. [Eigene Touchscreen-Übersetzungen](touchscreen_translations.md) folgen der Upstream-Implementierung `#1032`.
- SpoolLink und Filament Manager rufen Spoolman-Ergebnisse seitenweise ab und erfassen damit auch mehr als 1.000 Spulen. OpenRFID liest die zweite Farbe zweifarbiger Bambu-Tags in der richtigen Byte-Reihenfolge (`OpenRFID#50`).
- Ein fehlgeschlagener Werkzeugwechsel setzt den Zeitmesser zurück. [Intelligentes Priming beim Werkzeugwechsel](u1_apis.md#smart-toolchange-prime) (`u1-klipper#21`), die höhere Drehzahl des Treiberlüfters (`#932`) und die schnelle Düsenabkühlung (`#903`) sind standardmäßig deaktiviert. Prüfe vor der Nutzung, ob die Platine die Funktion unterstützt und der Druck wie erwartet läuft.
- [USB-Geräteregeln](data_persistence.md#usb-device-rules) müssen separat aktiviert werden und verwenden ein eingeschränktes Regelformat (`#1046`, `#1047`). Gespeicherte WLAN-Netzwerke bleiben nach Neustarts erhalten (`#592`). Diagnosedaten schwärzen die Werte von `psk`. Die interne Kamera verwendet standardmäßig automatische Belichtung (`#862`).
- Installiere das neue Base-Abbild für [HTTPS](https.md) (`#848`), [Syncthing](syncthing.md) (`#1042`) und Pushraker `0.4.9` (`#1048`). HTTPS und Syncthing sind standardmäßig deaktiviert. Pushraker begrenzt den Speicherbedarf beim Lesen großer Druckdateien.
- Auch die manuelle Kamerabelichtung, das dauerhafte Speichern von WLAN-Netzen und Ask AI erfordern das Basisimage `1.1.0`. Erfassen Sie bei älteren Basisversionen die Diagnosedaten in Firmware Config. Die Befehlszeile verwendet noch den alten Filter.
- [KI fragen](assistant.md) ist eine eigenständige Implementierung mit reinem Lesezugriff. Sie nutzt lokale Anleitungen und optional ein Modell im Browser. Auf dem Drucker läuft kein Modell. Die Implementierung enthält keinen Code aus `paxx12/ai-assistant`.
- Das Packprogramm für Host-Ressourcen verarbeitet Ganzzahlen mit gesetztem höchstwertigem Bit und kurze Dateinamen. Die Pull-Request-Prüfungen bauen auch `extended-paxx12`.

## Übernommene Upstream-Pull-Requests {#integrated-upstream-pull-requests}

Diese Upstream-Pull-Requests sind in `develop` des Forks übernommen. Alle Patches für Klipper, `fluidd.cfg` und Moonraker wurden in einem Probelauf gegen die Originalquellen `2.2.0` geprüft. Für den täglichen Einsatz müssen sie noch am Drucker getestet werden.

| PR | Titel | Hinweise |
|---|---|---|
| `#853` | `fix: do not copy stray Python caches into the image` | In [`scripts/create_firmware.sh`](../scripts/create_firmware.sh). |
| `#1025` | `OpenRFID: carry PR #49 (Moonraker subscription retry) until merged` | OpenRFID versucht beim Start erneut, Moonraker-Updates zu abonnieren. |
| `#827` | `Remote screen: proxy /screen/stream` | Siehe [Bildschirmfernzugriff](remote_screen.md). |
| `#1027` | `Match the Firmware Config button by hostname and open it in a new tab` | Vergleicht in `topbar.js` Hostnamen ohne Ports. |
| `#993` | `Run Firmware Config read commands in a small thread pool` | Mit Unit-Tests. |
| `#950` | `Wait for Firmware Config settings to refresh after saving` | Erhält Aktionsbestätigungen beim Neuladen und bricht festhängende Lesevorgänge nach einem Zeitlimit ab. |
| `#963` | `41-feature-generic-purifier: drop the exhaust fan M106 mapping (#706)` | Auf `printer_v2.cfg` (`gd32h757`) ausgeweitet, mit Unit-Tests. |
| `#930` | `fix(klipper): allow PCTG on a 0.2 mm nozzle` | `09_pctg_allowed_on_02_nozzle.patch` |
| `#869` | `Patch Klipper: Resume after a skipped object (u1-klipper#22)` | `10_exclude_object_manual_move.patch` |
| `#1013` | `Expire SpoolLink card cache entries after 14 days` | Siehe [Spoolman-Integration](spoolman.md). |
| `#748` | `feat(spoollink): implement resilience and recovery guardrails` | Behandelt HTTP-Fehler besser und stellt Kanäle nach dem Wiederverbinden mit Spoolman wieder her. |
| `#987` | `feat(spoollink): mirror loaded spools to Spoolman location` | Ersetzt beim Laden den Lagerort und löscht beim Entladen nur `<printer> T<n>`. |
| `#999` | `SpoolLink/RFID: combined stacked changes for bulk review (#952 #954 #955 #957 #965 #967)` | Nur per Cherry-Pick übernommen: OpenRFID-Untertypcodes 9–18, Ersatzwert für unbekannte Untertypen sowie `2.2.0` `Gradient` (`19`). |
| `#999` (`6d5ae7e5`) | `openrfid: derive SKU from card UID` | Ein stabiler Wert `SKU` ungleich null, damit `print_task_config` OpenSpool-Wechsel nicht verwirft. |
| `#942` | `Add configurable RFID holder mapping` | Halterzuordnung, Sperre während der Tauschvorschau und Meldung von Neustartfehlern. |
| `#938` | `Wait for the park detector to settle before post-park/pre-pick checks` | `09_park_detector_settle.patch` |
| `#787` | `Synchronize part cooling fan (M106/M107) with the motion queue` | `09_fan_gcode_sync.patch` behält die unskalierte Geschwindigkeit bei Werkzeugwechseln bei. |
| `#929` | `fix(klipper): check mixed nozzle diameters per file tool, not per head` | `09_nozzle_diameter_per_tool.patch` |
| `#989` | `Fix false Top Cover disconnect warning after Klipper restart` | Nach `11-patch-klipper` als `11_purifier_startup_detection.patch` verschoben. Die werkseitige Version `2.2.0` enthält den Fehler weiterhin. |
| `#750` | `fix(moonraker): strip unescaped quotes in slicer metadata` | Nur der Moonraker-Patch, ohne Klippers Änderung an `toolchange_guard.cfg`. |
| `#960` | `12-patch-moonraker: fix .thumbs paths for G-code in subdirectories (#941)` | Aktualisiert auch den Vorschaubild-Patch für `extended-afc`. |
| `#971` | `12-patch-moonraker: fix .thumbs paths for UFP thumbnails in subdirectories (sibling of #941)` | `03-metadata-thumbnail-subdir-path-cura.patch` |
| `#937` | `Add pubkey_only SSH mode and persistent SSH keys` | Die Schlüssel von `root` und der Host-Schlüssel liegen in `/oem/dropbear/` (aus `/oem/printer_data/dropbear/` migriert). Die Schlüssel von `lava` bleiben in `/oem/printer_data/dropbear/`. Siehe [SSH-Zugriff](ssh_access.md). |
| `#891` | `Start lmd with the stock camera on an unknown [camera] internal value` | Per Rebase an den Kontext von `libv4l2-imposter.so` angepasst. |
| `#896` | `fix(gui): redirect DRM connector status blanking to backlight bl_power` | `14-patch-gui-screen` (`libgui-screen-fix.so`), schaltet auch die Abfrage der DRM-Anschlüsse aus. |
| `#933` | `Add Fluidd camera mods: zoom and status overlay` | Siehe [Kameraunterstützung](camera_support.md). |
| `#962` | `AFC Lite + full AFC add-on: refuse the combination that halts Klipper (#709)` | Siehe [Aus dem Quellcode bauen](development.md). |
| `#1010` | `Update multiACE to v2.01` | Siehe [multiACE](multiace.md). |
| `#763` | `Park safely when pausing a print-by-object job` | Auf die Originalversion `2.2.0` `fluidd.cfg` neu portiert: `INNER_PAUSE` umfährt höhere fertige Objekte und `INNER_RESUME` fährt zuerst `XY`. |
| `#1043` | `Add a skew correction guide for extended/klipper/` | Siehe [Schiefstellungskorrektur](skew_correction.md). |
| `#1052` | `Print start: make the start steps work from any slicer` | `02-extruders-used-from-file.patch`. Die drei Einstellungen sind während eines Drucks gesperrt. Siehe [Schritte beim Druckstart](tweaks.md#print-start-steps). |
| `#1054` | `feat: add SWITCH_PRINT_EXTRUDER to move a running print to another toolhead` | Neues Overlay `43-feature-switch-print-extruder`. Der Commit des PR, der Pushraker festschreibt, wurde weggelassen (der Fork liefert bereits `0.4.10` aus). Siehe [Druckkopf im laufenden Druck wechseln](switch_print_extruder.md). |
| `#1056` | `Add a backup toolhead for stuck and empty spools` | Neues Overlay `44-feature-backup-toolhead`, standardmäßig deaktiviert. Der Fork ignoriert die Pause von `SWITCH_PRINT_EXTRUDER` und sichert die Wiederherstellungsdatei ab. Siehe [Reserve-Druckkopf](backup_toolhead.md). |
| `OpenRFID#43` | `Runtime: don't drop a read request that arrives during export` | `07-runtime-keep-read-request-during-export.patch` |
| `OpenRFID#38` | `OpenSpool: read alpha as decimal number or hex string` | `08-openspool-numeric-alpha.patch` per Rebase auf den Farbverlaufs-Patch `05` gesetzt. |

## Korrekturen für Upstream (`wave-3`) {#upstream-targeted-fixes-wave-3}

Diese Branches basieren direkt auf `upstream/develop` (`7a94b56a`) und wurden in `develop` des Forks übernommen:

| Issue / Branch | Zusammenfassung | Hinweise zur Integration |
|---|---|---|
| `chore/helixscreen-1.1.4` | Mitgeliefertes HelixScreen von `1.1.3` auf `1.1.4` aktualisieren | SHA-256 und Struktur des Archivs in `69-app-helixscreen` `extended-pkg/helixscreen` geprüft (betrifft `#1012`/`#1021`). |
| `#977` (`fix/octoeverywhere-oom-supervision-977`) | cgroup-Grenze von OctoEverywhere auf `128M` erhöhen und Dienst mit `fake-service --retry 5` überwachen | Sichert die Protokollrotation ab, entfernt den fehlerhaften `-u lava`-Filter in `S99cloud` und korrigiert die Behandlung von `$DIR`/`$STATE_DIR` in `octoeverywhered`. |
| `#1028` (`fix/usb-enable-ssh-1028`) | USB-Auslöser `enable-ssh.txt` und `enable-ssh.txt.txt` in `S49extended-config` unterstützen | Aktiviert `[remote_access] ssh = true` wieder, bevor `S50dropbear` startet, und dokumentiert die Wiederherstellung unter [Firmware-Konfiguration](firmware_config.md) und [SSH-Zugriff](ssh_access.md). |
| `#986` (`fix/spoollink-direct-assign-986`) | `POST /server/spoollink/assign` (`server.spoollink.assign`) und Klipper-`status: "clear"` hinzufügen | Aus dem Filament-Manager ohne G-Code-Warteschlange aufrufbar. Rückgriff auf `SET_SPOOL_ID` nur bei `-32601`. Führt beim Aufheben der Zuweisung `FLOW_RESET_K` nicht aus. |

Behoben in `wave-4`: SpoolLink behandelt `-` und `none` im Spoolman-Feld `variant` als ausdrücklich leeren Untertyp. Der Snapmaker-Ersatzwert `Basic` gilt weiterhin, wenn `variant` im Formular leer bleibt oder `'""'` ist.

## Absicherung, Korrekturen und Optionen in Firmware Config aus Welle 4 {#wave-4-hardening-fixes-and-firmware-config-toggles}

- **Firmware Config:** `extended-config.py` verwendet einen fehlertoleranten Parser, Dateisperren und atomare Schreibvorgänge. Das Web-Backend ergänzt CSRF-Prüfungen auf gleiche Herkunft, jeweils eine Aktion (`409`), Schutz laufender Drucke, optionale Eingaben und Sicherung und Wiederherstellung als `.tar.gz`. Aktionen laufen in ihrer eigenen cgroup und bleiben bei Verbindungsabbruch aktiv. `S49extended-config` startet mit einem schreibgeschützten USB-Laufwerk nicht mehr in einer Schleife neu. Bei `gd32h757` werden Anpassungsdateien aus v1 entfernt.
- **Laufzeit und Diagnose:** `fake-service` startet Dienste mit exponentiell wachsender Wartezeit neu und setzt die Wartezeit nach 60 s stabilem Betrieb zurück. Es überwacht VPN, Cloud, Bildschirmfernzugriff und Prometheus-Exporter. Es ergänzt das bereinigte Tar-Archiv `extended-diag` und eine Statusansicht für Arbeitsspeicher und cgroups, macht `extended-pkg` atomar, setzt Download-Zeitlimits und lehnt symbolisch verknüpfte SSH-Schlüsselspeicher ab.
- **Moonraker, OTA und Kamera:** Behebt das Race zwischen `notify_klippy_ready` und `_klippy_started` und korrigiert die Vorschaubildsuche in Unterordnern, auch für `extended-afc`. Ergänzt `fork-firmware-upgrade.py` (GitHub Releases mit SHA-256-Prüfung), einen Stream-Modus für die interne Kamera und Links zur Kamerasteuerung.
- **SpoolLink und RFID:** Begrenzt Farben auf 5, übergibt `SKU` des Tags, führt den Lagerortabgleich pro Kanal nacheinander aus und wiederholt ihn nach erneutem Verbinden. Blockiert den Moonraker-Start nicht mehr. Ergänzt Schutz vor doppelten UIDs (`#694`), Farbverläufe und Alphawerte (`#818`), Diagnose verlorener Spulen-IDs (`#1003`), Sonderwerte für `variant` (`#897`) und das Beibehalten von `CARD_UID` (`#847`). Übernimmt den Unix-Socket-Exporter aus OpenRFID-PR `#45`. Der Filament-Manager bereinigt G-Code-Argumente und fragt in ausgeblendeten Tabs den Status nicht weiter ab.
- **Klipper-Sicherheit:** Macht die sichere Pause für objektweisen Druck einstellbar, ergänzt bei Fehlern voneinander getrennte Hooks für Lebenszyklusereignisse (`print_hooks.py`), führt `_CANCEL_PRINT_` nach `TURN_OFF_HEATERS` aus und entfernt ungenutzte TMC-Treibereinstellungen aus `tmc_autotune.cfg`.
- **CI und Build:** Korrigiert die Changelog-Tag-Zuordnung, Rolling-Versionshinweise und Cache-Schlüssel. Löst PR-Kommentare anhand des Commit-SHA auf, führt mehr Unit-Tests für Pull Requests aus, legt `AFC-Klipper-Add-On` fest und ergänzt `scripts/check_patches.sh` und `upstream_sync_check.yaml`.

### Neue Seiten und Schalter in Firmware Config {#new-firmware-config-pages-and-toggles}

| Bereich | Schlüssel / ID | Einstellung | Standard |
|---|---|---|---|
| Web | `protect_active_print` | Laufende Drucke schützen (`true` / `false`) | `true` |
| Web | `config_restore` | Extended-Konfiguration wiederherstellen (`true` / `false`) | `true` |
| Wiederherstellung (Aktion) | `export-extended-config` | Sicherung der Extended-Konfiguration exportieren (`tarfile`) | — |
| Kamera | `camera-internal-stream-mode` | Stream-Modus der internen Kamera (`webrtc` / `h264` / `mjpeg`) | `webrtc` |
| Kamera (Links) | `internal-camera-controls`, `usb-camera-controls` | `/webcam/control`, `/webcam2/control` | — |
| Dienste (Aktion) | `restart-cameras` | Kamerastreams neu starten | — |
| Integrationen | `fork-firmware-upgrade` | Firmware-Updates des Forks (GitHub) (`none` / `stable` / `rolling`) | `none` |
| Upgrades (Aktionen) | `fork-firmware-upgrade-check`, `fork-firmware-upgrade-install` | GitHub-Release-Update suchen und installieren | — |
| Integrationen | `spoolman_mirror_location` | Spoolman-Lagerort abgleichen (jetzt sichtbar, optional `PRINTER_NAME`) | `disabled` |
| Integrationen | `spoolman_duplicate_uid_guard` | Schutz vor doppelten UIDs (`#694`) | `true` |
| Integrationen | `spoolman_extended_colors` | Erweiterte Farbmetadaten (`#818`) | `true` |
| Integrationen | `spoolman_drop_logging` | Diagnose verlorener Spulen-IDs (`#1003`) | `false` |
| Snapmaker-Komponenten | `openrfid_transport` | Moonraker-Transport für OpenRFID (`socket` / `http`) | `socket` |
| Druckeinstellungen | `pbo_safe_pause` | Sichere Pause beim objektweisen Druck (`enabled_2mm` / `enabled_5mm` / `disabled`) | `enabled_2mm` |
| Anpassungen | `klipper_hooks` | Klipper-Hooks für Lebenszyklusereignisse (`enabled` / `disabled`) | `enabled` |
| Anpassungen | `wlan_powersave_disable` | WLAN-Energiesparmodus deaktivieren (`true` / `false`) | `true` |
| Überwachung und Debugging | `service_supervisor` | Dienste automatisch neu starten (`true` / `false`) | `true` |
| Überwachung und Debugging | `memory_status` | Erweiterte Speicherstatusanzeige (`true` / `false`) | `true` |
| Status | `memory` | Anzeige für Arbeitsspeicher und cgroups (`ext/*`, `oom_kill`, `memory.peak`) | — |
| Fehlerbehebung (Aktion) | `collect-extended-diag` | Erweiterte Diagnosedaten erfassen (bereinigtes Tar-Archiv) | — |

## Welle 7: Schnittstellen `u1control`, bildschirmunabhängige KI und modulare APIs {#wave-7-u1control-contracts-ai-screen-independence-and-modular-apis}

Anfrageschemata, Antwortschemata und Klipper-Statusobjekte stehen unter [ForgeU1-APIs und Schnittstellen](u1_apis.md). Alle Ergänzungen aus Welle 7 bleiben innerhalb der Pfade `04-modular-updates` (`U1_layer_*.tar.gz`).

- **Schnittstellen:** nginx-`auth_request` mit `X-Api-Key`, JWT, Cookie oder Einmal-Token. `block_while_printing: true` bei jeder Einstellung und Aktion, die Klipper oder den Drucker neu startet. Status der Luftreiniger-Abluft, SpoolLink-Status und `GET /firmware-config/api/capabilities`.
- **APIs:** RFID mit reiner Leseprüfung für NTAG213, Druckplanung, Kalibrierzusammenfassung und -dateien, Zustandstelemetrie, Kamerasteuerung und Druckvorabprüfung.
- **Klipper-Objekte und Anpassungen:** `CHAMBER_SOAK`, `u1_pause_at_layer`, `U1_QUIET_MODE`, `u1_toolchange_stats` sowie die optionalen `phase_stepping_unlocked` und `adaptive_pa_coil`.
- **KI-Fehlererkennung:** Funktioniert mit beiden Bildschirmoberflächen (`25-ai-detection-guard.sh`, `17_defect_detection_webhooks_reply.patch`).

## Rückportierte Korrekturen aus Snapmaker `u1-klipper` und `u1-moonraker` {#backported-fixes-from-snapmaker-u1-klipper-and-u1-moonraker}

| Upstream-PR | Patch | Zusammenfassung |
| --- | --- | --- |
| `Snapmaker/u1-klipper#39` | `18_filament_feed_phase3_duty_ramp.patch` | Ändert `max(1.0, duty + 0.05)` zu `min(1.0, duty + 0.05)`. Bei erneuten Ladeversuchen in Phase 3 steigt `0.85` schrittweise auf `1.0`, ohne direkt auf `1.0`–`1.20` zu springen. |
| `Snapmaker/u1-klipper#37` | `19_flow_calibrator_keep_file_temp.patch` | Behält die geprüfte Düsentemperatur der G-Code-Datei in `FLOW_CALIBRATE` bei, auch wenn ein anderes Geschwindigkeitsfeld abgelehnt wird. |
| `Snapmaker/u1-klipper#36` | `20_toolhead_max_z_status.patch` | Meldet `max_z_velocity` und `max_z_accel` im Status von `toolhead`, wenn sie in `self.kin` definiert sind. |
| `Snapmaker/u1-klipper#28` | `21_exclude_object_lift_before_travel.patch` | Hebt nach Verlassen eines übersprungenen Objekts vor der ersten XY-Fahrt in Z an (baut auf `#24` auf). |
| `Snapmaker/u1-klipper#27` | `22_print_task_config_keep_flow_on_runout.patch` | Behält den gemessenen Flussfaktor bei, wenn dasselbe Filament während einer Pause wegen Filamentmangels erneut zugeführt wird. |
| `Snapmaker/u1-moonraker#14` | `09-job-state-copy-initial-print-stats.patch` | Kopiert `result.get("print_stats", {})` mit `dict(...)`, damit Pausen- und Abbruchereignisse auch ohne verbundenen WebSocket-Client ausgelöst werden. |
| `Snapmaker/u1-moonraker#13` | `10-metadata-base-slicer-u1-parsers.patch` | Ergänzt die fünf fehlenden `BaseSlicer`-U1-Stub-Parser, damit Slicer außerhalb der Orca-Familie wie Cura keinen `AttributeError` auslösen. |
| `Snapmaker/u1-moonraker#8` | `11-cors-allow-x-request-id.patch` | Fügt `X-Request-Id` zu `Access-Control-Allow-Headers` in Moonraker-CORS-Antworten hinzu. |

Aus Snapmaker-Upstream ausgelassen: `u1-fluidd` (`1.36.2`, älter als `v1.39.0` in ForgeU1), `u1-moonraker#12` (Konflikt mit `extended-afc`, `01_fix_unescaped_quotes.patch` entfernt Anführungszeichen bereits), `u1-moonraker#11` (schon in Originalversion `2.2.0`), `u1-klipper#19` und `u1-moonraker#16` (nur zur Prüfung markiert), `u1-klipper#26` (Sammel-PR mit 198 Dateien) und `u1-klipper#16` (ungeprüfter neuer Parkversuch mit erneuter XY-Referenzfahrt).

Die statischen Seiten des Filament-Managers verwenden in nginx kein `auth_request`. Beim Laden senden die Seiten kein Bearer-Token und würden daher `401` erhalten, wenn `force_logins` verwendet würde. Die Daten laufen weiterhin über den authentifizierten Moonraker-WebSocket.

## Welle 5: App-Updates und Release-Vorbereitung {#wave-5-application-updates-and-release-readiness}

| Komponente | Vorher | Aktualisiert | Hinweise |
|---|---|---|---|
| Fluidd (`62-app-fluidd`) | `v1.38.2` | `v1.39.0` | `01-sw-extended-pages.sh` akzeptiert das neue, auf Root beschränkte Navigationselement `allowlist`. |
| `multiACE` (`mods/multiace`) | `v2.01` | `v2.01.1` | Hotfix-Vorabversion aus Commit `ce7017c`. |
| `prometheus-klipper-exporter` (`67-app-monitoring`) | `9eacec28` | `7c0c8206` | Setzt `GOTOOLCHAIN=auto`, weil `go.mod` den Wert `go 1.25` braucht. |
| `pandabreath-klipper` (`37-feature-chamber-heater`) | `2fc8c03b` | `28541550` | Kompatibel mit `v1.0.3` und `v1.0.4`. |
| `AFC-Klipper-Add-On` (`mods/afc`) | `9d18ca2b` | `790e74d4` | PR `#992` ändert nur die Dokumentation. |

- [`.github/workflows/release.yaml`](../.github/workflows/release.yaml) läuft bei Semantic-Versioning-Tags oder manuellem Start. Der Workflow baut `extended`, `extended-afc` und `extended-multiace`, hängt modulare Schichten und App-Manifest an und erzeugt Versionshinweise aus [CHANGELOG.md](../CHANGELOG.md) mit Prüfsummen.
- `extended-config.py` speichert Sperrdateien mit einem führenden Punkt, damit Fluidd sie ausblendet.
- `extended-diag` schwärzt auch `auth`-Schlüssel und Zugangsdaten in URLs.
- `S99cloud` beendet die OctoEverywhere-cgroup zwangsweise, wenn sie nach 10 s noch läuft.
- `01-check-ssh-config.patch` lehnt symbolisch verknüpfte `.ssh`-Verzeichnisse ab.

Weitere Korrekturen: `#981` (Speichermangel in Firmware Config: Pool für Lesevorgänge, cgroup-Grenze für `64M` und `fake-service`), `#883` (`02-subscription-cache-exclusions.patch`), `#835` (Untertypcodes `#999`) und `#792` (Schalter **RFID-Leserleistung (Plätze 3 und 4)**).

## Welle 6: Übernahmen aus Upstream, Korrekturen und Schalter in Firmware Config {#wave-6-upstream-grabs-fixes-and-firmware-config-toggles}

- **Build und Dokumentation:** Baut `rsync 3.2.7` aus dem Quellcode gegen OpenSSL 3 (`#970`, `#632`), prüft Shebangs, Zeilenenden und Build-Umgebung, speichert Downloads atomar im Cache (`#801`) und dokumentiert AllMyPrinters (`#1011`), Wiederherstellungsdateien (`#926`) und WLAN-Kompatibilität (`#877`).
- **Klipper:** Sperre für Pressure Advance pro Extruder (`#745`), prozentuale Linienbreiten bei Flusskalibrierung und Druckaufträgen (`#824`), Startzeitlimit für den Luftreiniger (`#989`), manuelle Sperre und Mindestdrehzahl für den Abluftlüfter (`#851`, `#895`), optionales Warten auf Abkühlen des Panda Breath (`#708`, `#552`) sowie Anpassungen aus `#842`, `#766`, `#735` und `#913`. `14_resonance_tester_debug_shapers.patch` korrigiert ein Problem mit `TEST_RESONANCES` `TypeError`. Die intelligente Flusskalibrierung (`#906`, `#556`) wurde überarbeitet und teilt `[save_variables]` mit `multiACE`.
- **Moonraker, Authentifizierung und Kamera:** Unterstützung für Metadaten `#824`, mDNS-Hostname-Alias (`#975`) sowie Neustart und Herunterfahren des Druckers aus Fluidd über Desterlys Kompatibilitätsschicht `sudo` (`#783`). Während eines Drucks werden diese Aktionen mit `409` abgelehnt. OctoEverywhere funktioniert mit Web-Authentifizierung (`#752`). Kamerastreams können eine Anmeldung verlangen (`#653`). RTSP auf `:8554` und `:8555` bleibt frei zugänglich.
- **SpoolLink und RFID:** Behebt die `SET_SPOOL_ID`-Kollision auf `extended-afc` und entfernt überzählige Leerzeichen in Material- und Herstellernamen (`#617`). Aktualisiert zwischengespeicherte Tags aus Spoolman (`#902`), behält den Untertyp des Tags bei (`#366`), kann die in Fluidd gewählte Spule zuweisen (`#617`) und dokumentiert `SPOOLMAN_CORS_ORIGIN` (`#703`). OpenRFID unterstützt OpenSpool-Farbverläufe (`#818`), Bambu-Stützmaterialien (`#762`) und das optionale Aufheben der Spulenzuweisung ohne Tag (`#999`). Optional lassen sich OpenSpool-Tags auf NTAG215 und NTAG216 schreiben (`#1030`).
- **System:** Gerätehostname (`#979`), Flashen von bereits aktuellen MCUs überspringen (`#1024`), eigener Tailscale-Steuerungsserver wie Headscale (`#517`) und SSH-Diagnoseprotokoll auf USB (`#1031`).
- **Touchscreen-Sprachen:** Polnisch, Italienisch und europäisches Portugiesisch (`#1007`, `#917`) bei unveränderter Originalbinärdatei `gui`.

### Neue Einstellungen in Firmware Config aus Welle 6 {#new-wave-6-firmware-config-settings}

| Bereich | Schlüssel / ID | Einstellung | Standard |
|---|---|---|---|
| Web | `host_power_actions` | Drucker aus Fluidd neu starten und herunterfahren (`true` / `false`) | `true` |
| Fernzugriff | `protect_cameras` | Kamerastreams schützen (`true` / `false`) | `false` |
| Fernzugriff | `vpn_login_server` | Optionale URL des Tailscale-Steuerungsservers (`LOGIN_SERVER`) | — |
| Netzwerk | `hostname_mode` / `hostname` | Hostname (`stock` / `auto` / `override`) | `stock` |
| Netzwerk | `mdns_hostname_alias` | mDNS-Hostname-Alias (`true` / `false`) | `true` |
| Filamenterkennung | `rfid_tag_writer` | RFID-Tags beschreiben (`true` / `false`) | `false` |
| Filamenterkennung | `rfid_clear_stale` | Spule ohne Tag entfernen (`true` / `false`) | `false` |
| Snapmaker-Komponenten | `gui_language` | Touchscreen-Sprache (`stock` / `pl-PL` / `it-IT` / `pt-PT`) | `stock` |
| Integrationen | `skip_current_mcu_flash` | Flashen aktueller MCUs überspringen (`true` / `false`) | `false` |
| Integrationen | `spoolman_cache_reconcile` | Spoolman-Tag-Zwischenspeicher bereinigen (`true` / `false`) | `true` |
| Integrationen | `spoolman_keep_tag_subtype` | Untertyp des Tags beibehalten (`true` / `false`) | `true` |
| Integrationen | `spoolman_fluidd_assign` | In Fluidd ausgewählte Spule zuweisen (`true` / `false`) | `false` |
| Integrationen | `panda_wait_cooldown` | Auf Abkühlen des Panda Breath warten (`enabled` / `disabled`) | `enabled` |
| Druckeinstellungen | `smart_flow_calibration` | Intelligente Flusskalibrierung (`disabled` / `enabled`) | `disabled` |
| Druckeinstellungen | `exhaust_manual_lock` | Manuelle Sperre des Abluftlüfters (`disabled` / `enabled`) | `disabled` |
| Druckeinstellungen | `exhaust_min_speed` | Mindestdrehzahl des Abluftlüfters (`0` / `10` / `20` / `30`) | `0` |
| Anpassungen | `host_temperature_sensor` | Temperatursensor der Hauptplatine (`disabled` / `enabled`) | `disabled` |
| Anpassungen | `z_accel` | Z-Beschleunigung (`stock` / `300` / `200` / `100`) | `stock` |
| Anpassungen | `idle_timeout` | Leerlaufzeitlimit (`stock` / `600` / `1200` / `1800` / `3600`) | `stock` |
| Anpassungen | `gcode_arcs` | Bogenauflösung (`stock` / `fine`) | `stock` |
| Anpassungen | `shaper_graphs` | Input-Shaper-Diagramme (`disabled` / `enabled`) | `disabled` |

### Welle 6.1: Korrekturen und Prüfung gegen Originalversion `2.2.0.262` {#wave-61-polish-and-stock-220262-verification}

- **Schutz bei Neustart und Herunterfahren (`08-guard-power-during-print.patch`):** `/machine/reboot` und `/machine/shutdown` liefern `409`, solange `systemUpgrade.sh` oder `rk_ota` läuft. Das gilt auch, wenn Klipper nicht erreichbar oder `protect_active_print` aus ist.
- **mDNS-Alias (`07-mdns-hostname-alias.patch`):** Registriert `U1.local` im Hostnamen-Modus `stock` nicht, damit bei mehreren Druckern keine Kollision entsteht. In anderen Modi löst der werkseitige Name `U1` zum Systemhostnamen auf. Benutzerdefinierte `mdns_hostname`-Werte werden immer registriert.
- **Intelligente Flusskalibrierung (`15_flow_calibrator_end_result.patch`):** Überspringt die Kalibrierung nur, wenn der Zielextruder ein `current_k` hat, und protokolliert den angewendeten Wert.
- **NDEF-Auswertung (`12-add-ntag-raw-tag-access.patch`):** Arbeitet nur bei aktivem `[components] rfid_tag_writer` strikt. Ohne die Option bleiben ältere und geklonte Tags lesbar.
- **Gegen das Root-Dateisystem der Originalversion `2.2.0.262` geprüft (Docker, ohne Drucker):** Hostnamen-Dateien, `matplotlib 3.8.2`, `systemUpgrade.sh`, `nginx -t` mit Schutz aller vier Kamerapfade, der Build von `rsync 3.2.7` unter dem Originallader und die `41-feature-generic-purifier`-Patches auf `printer.cfg` und `printer_v2.cfg`.

## Upstream-Abgleich (`5f58921a`) und Updates mitgelieferter Apps {#upstream-sync-5f58921a-and-bundled-app-updates}

- **`upstream/develop` (`5f58921a`) zusammengeführt:** Enthält `Update HelixScreen to v1.1.4 (#1035)`.
- **HelixScreen `1.1.6`** (nach `1.1.5`): Korrekturen für U1-Filamentmangel, Werkzeugwechsel auf der Startseite, lange Bettnetzmessungen und erneute Verbindungsversuche.
- **`prometheus-klipper-exporter` `v0.18.0`** (`61658f12`): Ergänzt das optionale Modul `snapmaker_purifier` für Messwerte zur oberen Abdeckung.
- **Mainsail `v2.20.0` (`#1039`):** Übernimmt `1f26f66b` per Cherry-Pick.
- **DragonBreath `v1.1.22`:** Stellt die ursprüngliche NTC-Temperaturkurve wieder her und korrigiert so die Abweichung von etwa 2 °C. Ein Median aus drei Messwerten filtert einzelne Spitzen im PTC-ADC-Signal.
- **Meldungen beim Beschreiben von RFID-Tags (`#1030`):** Übernimmt `01f49801` per Cherry-Pick. `FILAMENT_TAG_PEEK` meldet fehlende Tags und Lesefehler in der Konsole, ohne einen Fehler am U1-Bildschirm auszulösen. `FILAMENT_TAG_WRITE` wartet bis zu `30 s` auf die Tag-Prüfung.
- **NTAG213 lesen (`#1033`):** `13-read-ntag213.patch` hält auf Seite 45 an, sofern der Tag nicht NTAG215 oder NTAG216 meldet. Siehe [RFID-Unterstützung](design/rfid.md).
- **SpoolLink-Zuweisung bei fehlendem Tag aufheben (`#1034`):** **Spule bei fehlendem Tag entfernen** (`[spoolman] clear_missing_card`, Standard `true`).
- **Dokumentation zur Wiederherstellung nach dem Flashen (`#1037`):** Übernimmt `37437566` per Cherry-Pick in die [Installationsanleitung](install.md).
- **SSH-Hostschlüssel (`30-feature-ssh`):** Lehnt einen symbolisch verknüpften Ed25519-Hostschlüssel ab und erzwingt `root:root` und `0600`.
- **Firmware-Updates nur aus dem Fork:** Build und Start-Hook lehnen Upstream-Spiegel ab. `fork_upgrade` steht standardmäßig auf `auto`. Siehe [Firmware-Upgrade](firmware_upgrade.md).
- **Getrennte modulare Firmware-Updates (`04-modular-updates`):** Schreibgeschützte Einbindung der Schichten auf genau passender Basis `BASE_VERSION`, App-Überschreibungen nur für Daten, Rückkehr nach zwei unbestätigten Starts und Bereinigung bei USB-Wiederherstellung. Siehe [Getrennte modulare Firmware-Updates](modular_updates.md).

## Snapmaker-U1-Studio-Oberfläche, Offline-Hilfe und Designs für Fluidd und Mainsail {#snapmaker-u1-studio-ui-offline-help-docs-and-fluiddmainsail-themes}

- Überarbeitete [Firmware-Konfiguration](firmware_config.md) mit hellem und dunklem U1-Studio-Design, anpassbarer Seitenleiste, Befehlspalette (`/` oder `Ctrl+K`/`⌘K`) und Statuskarten für System, Netzwerk, eMMC-Abnutzung und Arbeitsspeicher. Dazu kommen Filter für geänderte Einstellungen und Kategorien, ein `T0–T3`-Diagramm zum Tauschen von RFID-Haltern und eine Ansicht laufender Aktionen mit Zeitmesser und Live-Protokoll.
- Offline-Dokumentation, die `scripts/build_docs_bundle.py` in `docs-bundle.json` (Bedienungsanleitungen und vollständiges Inhaltsverzeichnis) und `docs-reference.json` (Entwickler- und Entwurfsdokumentation, bei Bedarf geladen) bündelt. Ein gegen XSS abgesicherter Markdown-Renderer erzeugt die Ansicht **Hilfe und Dokumentation** und die kontextbezogene Seitenhilfe ausschließlich mit DOM-Operationen.
- U1-Studio-Designs für Fluidd und Mainsail (`[web] theme`: `u1-dark`, `u1-light` oder `stock`, Standard `u1-dark`). Der Not-Aus bleibt kontrastreich rot. Eigene Einstellungen `.theme/` und `.fluidd-theme/` gelten weiterhin. Beide Apps erhalten das `u1.svg`-Logo mit vier Druckköpfen.

## Bekannte Upstream-Probleme in `2.2.0` {#known-220-upstream-issues}

- **Verbindungsverlust bei HelixScreen (`#1012`, `#1021`)**: Offene Upstream-Issues melden Verbindungsabbrüche (`disconnected`) oder fehlgeschlagene Verbindungen und Aktualisierungen bei Rolling-Builds von `2.2.0` (`v2.2.0-paxx12-develop-f312e3a`, `v2.2.0-paxx12-develop-12cdc9c`). Welle 4 ergänzt `03-fix-klippy-ready-state.patch` in `12-patch-moonraker` und behebt damit das Wettlaufproblem zwischen `notify_klippy_ready` und `_klippy_started`, bei dem `startup` während der Bereitschaftsmeldungen sichtbar wurde. Prüfe HelixScreen am Drucker, bevor du `gui: helixscreen` aktivierst.
- **Zeitweilige Netzwerkausfälle (Berichte zu `#973`)**: Mehrere Nutzer meldeten alle 2–3 Minuten WLAN- oder Netzwerkabbrüche und Ping-Spitzen über `3000 ms` bei Builds von `2.2.0.262`. Andere Nutzer meldeten normale Verbindungen. Prüfe vor langen Drucken die Stabilität am vorgesehenen Drucker.
- **TMC-Anpassungen und Motorvibrationskompensation (ungeprüft):** `32-feature-klipper-tweaks` (`tmc_autotune.cfg` und `tmc_current.cfg`) überschreibt Treiberparameter für TMC2240/TMC2209 auf Hauptplatinen mit TMC. Auf Hauptplatinen mit `gd32h757` ist die Einstellung ausgeblendet. Siehe [Klipper-Anpassungen](tweaks.md) und [Druckerversionen](design/printer_versions.md). Das Zusammenspiel dieser Überschreibungen mit der Motorvibrationskompensation von `2.2.0` wurde nicht an Hardware geprüft.
- **Erkennung von Filamentklumpen mit `[camera] internal: paxx12` (ungetestet)**: Wenn `[camera] internal` auf `paxx12` steht, startet `60-app-camera` den Prozess `lmd` mit `libv4l2-imposter.so` (`1920x1080` NV12 über `/tmp/capture-mipi-raw.sock` und `/dev/video11`). Die werkseitige Klumpenerkennung von `2.2.0` wurde mit dem Ersatz-Kameradienst `paxx12` noch nicht überprüft.

## Prüfliste zur Druckersicherheit {#printer-safety-verification-checklist}

Führe diese Prüfungen an einem Testdrucker durch, bevor du einen Build dieses Forks im Alltag einsetzt.

### Ausstehende Prüfungen für 1.2.0 {#pending-120-checks}

- Prüfen Sie die Migration der SSH-Schlüssel und die Anmeldung nach einem Neustart. Richten Sie vor der Rückkehr zu `1.1.0` einen anderen Zugang ein, da diese Version die Schlüssel am alten Speicherort sucht.
- Messen Sie die Bildrate der internen Kamera. Prüfen Sie nach dem Speichern der WLAN-Einstellungen, ob nur `root` auf `/oem/.hook-tmp` zugreifen kann und ob die WLAN-Verbindung nach einem Neustart wiederhergestellt wird.

### Ausstehende Prüfungen für 1.1.0 {#pending-110-checks}

Für diese Prüfungen sind die Zustimmung des Bedieners und ein physischer Drucker erforderlich. Lokale Tests und Emulation können sie nicht bestätigen.

- Prüfe die Fluidd-Anmeldung, geschützte Kameras, den Bildschirmfernzugriff und Firmware Config bei laufendem und gestopptem Moonraker. Prüfe die HTTPS-Wiederherstellung und die Clientauthentifizierung.
- Installiere ein modulares Update auf einer älteren Base. Prüfe die Bestätigung, das Rollback nach einem fehlgeschlagenen Start, die USB-Wiederherstellung, die erneute WLAN-Verbindung und die USB-Geräteberechtigungen.
- Vergleiche die Werkzeugwechselzeiten nach einem fehlgeschlagenen Wechsel. Prüfe Priming, die Temperatur bei der präzisen Z-Referenzfahrt, Abstreifen, Spülen und Smart Flow Calibration. Prüfe auch, ob die Lüfter nach Abschluss und Abbruch wiederhergestellt werden.
- Prüfe Treiberkühlung auf unterstützten Platinen, manuelle Kamerabelichtung, Erkennung von Filamentklumpen an der Düse, Touchscreen-Sprachen und die Wiederverbindung von HelixScreen.
- Erfasse den maximalen Speicherbedarf bei Syncthing-Übertragungen im Leerlauf und beim Drucken. Vergleiche den Speicherbedarf des Druckers mit und ohne „KI fragen“. Erfasse den Speicherbedarf des Browsers separat.

### MCU flashen {#mcu-flashing}

- Prüfe, ob das Zielprofil ohne unscharfe Treffer oder abgelehnte Patch-Hunks gebaut wird (`./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin` sowie etwaige Mod-Profile).
- Halte zur Wiederherstellung ein nachweislich funktionierendes Werksabbild oder ein früheres `.bin`-Abbild auf einem FAT32-USB-Stick bereit.
- Prüfe nach dem lokalen USB-Update, ob `mcu0` und alle angeschlossenen Druckkopf-MCUs (`head0`–`head3`) die erwarteten Versionen melden und Klipper den Status `ready` ohne `check-restore`-Fehler beim Start erreicht.

### Bewegung {#motion}

- Prüfe die Referenzfahrt mit `G28` sowie das Andocken und Abdocken aller vier Druckköpfe. Achte dabei auf falsche Fehlermeldungen des Parksensors (`#938`).
- Prüfe das Pausieren und Fortsetzen nach dem Überspringen eines Objekts (`#869`). Prüfe außerdem beim objektweisen Drucken die Kollisionsfreiheit beim Pausieren und Fortsetzen, wenn bereits ein hohes Objekt gedruckt wurde (`#763`).
- Wenn du auf einer TMC-Hauptplatine `tmc_autotune.cfg` oder `tmc_current.cfg` aktivierst, prüfe bei kurzen Drucken auf Schrittverluste, Schichtversatz sowie ungewöhnliche Motorgeräusche oder Erwärmung im Vergleich zur Schwingungskompensation mit `2.2.0`. Prüfe, dass `gd32h757`-Hauptplatinen keine TMC-Konfigurationen laden.

### Temperaturen und Lüfter {#thermal-and-fans}

- Prüfe, ob Druckbett und Hotend bei Umgebungstemperatur und am Sollwert korrekte Temperaturen melden. Prüfe auch, ob `Heated Bed Type` (`Stock` oder `R3men Graphite Bed`) zur verbauten Hardware passt.
- Prüfe die Drehzahlwechsel der Bauteillüfter und die zeitliche Abstimmung von `M106`/`M107` beim Werkzeugwechsel (`#787`).
- Prüfe `[fan_generic exhaust_fan]` und `[fan_generic circulation_fan]` (`#963`) sowie die Erkennung der oberen Abdeckung über mehrere Klipper-Neustarts hinweg (`#989`).

### Prüfungen beim Druckstart {#print-start-gating}

- Lade G-Code-Dateien in Unterverzeichnisse hoch. Verwende auch Dateien mit Anführungszeichen in den Filament-Metadaten des Slicers und mit UFP-Vorschaubildern. Prüfe, ob Vorschaubilder und Druckstartparameter fehlerfrei eingelesen werden (`#750`, `#960`, `#971`).
- Prüfe die Kontrollen beim Einsatz unterschiedlicher Düsen (`#929`) und die PCTG-Freigabe durch `0.2 mm` (`#930`) anhand der erwarteten Werkzeugzuordnungen.
- Prüfe, dass sich `afc-lite` und der vollständige Mod `afc` nicht gleichzeitig aktivieren lassen (`#962`). Prüfe, dass die [Klipper-Druck-Hooks](klipper_hooks.md) bei `PRINT_START`, `PRINT_END` und `CANCEL_PRINT` ausgelöst werden.

### Aussperren aus SSH vermeiden {#ssh-lockout}

- Prüfe vor dem Wechsel in den Modus `pubkey_only` (`#937`), ob der bestehende SSH-Zugang als root funktioniert und die öffentlichen Schlüssel dauerhaft gespeichert sind.
- Teste die Anmeldung per Schlüssel in einer neuen Terminalsitzung, bevor du eine aktive root-Sitzung schließt.
- Prüfe, ob [Firmware Config](firmware_config.md) über HTTP erreichbar bleibt, falls du `Reset Extended to Defaults` benötigst.

### Bildschirm {#display}

- Lass den werkseitigen Touchscreen mehrfach in den Ruhezustand wechseln und wecke ihn wieder auf. Prüfe, dass das physische LCD ohne schwarzen Bildschirm durch DRM/IOMMU-Fehler zurückkehrt (`#896`).
- Prüfe, ob der [Bildschirmfernzugriff](remote_screen.md) (`/screen/stream`, `#827`) auch bei ein- und ausgeschalteter physischer Hintergrundbeleuchtung Bilder anzeigt und aktualisiert.
- Wenn du HelixScreen testest, beobachte den Verbindungsstatus von Moonraker und Klipper bei Neustarts und im Leerlauf (`#1012`, `#1021`). Lass `[camera] internal` auf `paxx12` oder `snapmaker` stehen, damit `lmd` startet.

### Filamentidentität {#filament-identity}

- Prüfe, ob alle vier Zuführschächte nach dem Systemstart und nach einem Klipper-Neustart werkseitige Snapmaker-Tags und OpenRFID-Tags erkennen (`#1025`). Prüfe auch die physische Reihenfolge der Spulenhalter und das Verhalten beim Tauschen (`#942`).
- Prüfe die Dekodierung der Snapmaker-Untertypen (`#999` mit Codes 9–18, `Gradient` = 19 und Rückfall auf `Basic` bei unbekanntem Untertyp).
- Wenn du Spoolman verwendest, prüfe den Ablauf des Tag-Caches nach 14 Tagen (`#1013`), die Wiederherstellung nach einem Spoolman-Neustart (`#748`) und den Abgleich der Lagerorte geladener Spulen (`#987`).
