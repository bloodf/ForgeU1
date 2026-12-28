---
title: "Anycubic ACE über multiACE"
---

# Anycubic ACE über multiACE {#anycubic-ace-via-multiace}

Diese experimentelle Integration gehört zum ForgeU1-Profil `extended-multiace`. Es ist in ForgeU1-Releases und `rolling`-Builds enthalten. Die Firmware lädt das multiACE-Paket erst herunter, wenn du es in Firmware Config auswählst. Das Paket ist nicht im Firmware-Image enthalten.

Diese Integration paketiert [multiACE](https://github.com/decay71/multiACE), die von [Decay (@decay71)](https://github.com/decay71) erstellte und mit Mitwirkenden weiterentwickelte Anycubic-ACE-Implementierung. Das ursprüngliche Paket für den U1 stammt von `@paxx12`. Die ACE-Implementierung selbst stammt von den multiACE-Autoren.

Die Integration legt eine veröffentlichte multiACE-Version für die Hardwareprüfung mit dem Image `extended-multiace` fest. Erste Druckertests bestätigten, dass ein ACE 2 Pro nach Korrektur der Zugriffsrechte am seriellen Gerät den Bereitschaftszustand erreicht. Filamentvorgänge und erneutes Verbinden werden noch geprüft. Die Integration bleibt experimentell, obwohl multiACE in einer regulären Version vorliegt.

Wie bei anderen optionalen Drittanbieter-Apps in ForgeU1 ist die multiACE-Version im Firmware-Quellcode festgelegt. Die Firmware lädt das Paket bei Bedarf herunter und prüft es mit einer SHA256-Prüfsumme.

## Integration aktivieren {#enable-it}

1. Installiere das Image `extended-multiace` von der Seite [ForgeU1-Releases](https://github.com/bloodf/ForgeU1/releases).
2. Öffne **Firmware Config** und dann **Integrationen**.
3. Setze **multiACE-Integration** auf **Aktiviert**.
4. Bestätige die Aktion und lass den Drucker neu starten.

Beide ForgeU1-Kanäle, `stable` und `rolling`, enthalten ein passendes Image `extended-multiace`.

Entferne vor dem Aktivieren jede separat installierte oder manuell gestartete multiACE-Kopie. Zwei Kopien dürfen nicht gleichzeitig aktiv sein, da beide dieselben Klipper-Module oder denselben Webport belegen können.

Füge für den mit dem ACE 2 Pro getesteten Adapter (USB-ID `1a86:7523`) `v2_extra_usb_ids: 1a86:7523` im vorhandenen Abschnitt `[ace]` in `/home/lava/printer_data/config/extended/ace.cfg` hinzu. Standardmäßig akzeptiert die Firmware nur bestimmte serielle Adapter als ACE. ForgeU1 installiert für genau diese USB-ID eine dauerhafte udev-Regel, damit das Konto `lava` nach dem Start und nach erneutem Anschließen das serielle Gerät öffnen kann. Dieselbe Regel gilt für den Vierport-Adapter CH9104 (USB-ID `1a86:55d5`) für Reihenschaltungen. Prüfe dieses Verhalten nach dem Flashen der Änderung. Auf dem Testdrucker mussten die Berechtigungen zuvor einmal von Hand korrigiert werden, damit das ACE betriebsbereit wurde.

Beim Aktivieren von multiACE prüft ForgeU1, ob das installierte Paket von der geprüften und festgelegten Version abweicht. Bei Bedarf aktualisiert es das Paket. Ist multiACE bereits aktiv, führt die Schnellaktion **Festgelegtes multiACE-Paket aktualisieren** dieselbe Aktualisierung durch und startet den Drucker danach neu.

Bei der ersten Installation richtet ForgeU1 auch die festgelegten Web-Abhängigkeiten des Anbieters im versionierten multiACE-Paket ein. Das kann länger dauern als spätere Starts. Der Drucker muss das Paket und seine Abhängigkeiten herunterladen können. Die Abhängigkeiten bleiben dadurch nach einem Neustart erhalten. Der Modus zur dauerhaften Speicherung von Debug-Änderungen ist dafür nicht erforderlich.

## Was ForgeU1 verwaltet {#what-forgeu1-manages}

ForgeU1 verwaltet die Einbindung. Das Verhalten des ACE legt multiACE fest:

- Die genaue URL des multiACE-Releases und seine SHA256-Prüfsumme sind
  in der Paketdefinition der Firmware festgelegt.
- ForgeU1 installiert die Version unter `/oem/apps/multiace/` und legt einen Link `latest` an.
- ForgeU1 bindet die Klipper-Module von multiACE schreibgeschützt über den Originalpfaden ein,
  wenn `components ace: multiace` ausgewählt ist.
- Die Originaldateien bleiben erhalten. Beim Deaktivieren entfernt die Firmware
  die Einbindungen und stellt beim nächsten Klipper-Start die Originalpfade wieder her.
- Die dauerhafte Konfiguration liegt unter
  `/home/lava/printer_data/config/extended/multiace/`.
- Die multiACE-Konfiguration wird mit dem normalen Extended-Konfigurationsverzeichnis von Klipper
  verknüpft, solange die von ForgeU1 verwaltete Integration aktiv ist.
- Die Weboberfläche ist über die authentifizierte Fluidd- oder Mainsail-Adresse unter
  `/multiace/` erreichbar. Ihr Backend lauscht nur auf localhost.
- Das verwaltete Paket deaktiviert die eigenständige Installation, Deinstallation und
  Selbstaktualisierung sowie Moduswechsel per Dateikopie. Laufzeitwechsel zwischen multiACE und Druckkopf bleiben möglich. ForgeU1 verwaltet Paket-Upgrades anhand der geprüften Version und Prüfsumme.
- ForgeU1 behält eine wiederholbare Bereinigung für alte Update-Wrapper-Makros in
  dauerhaften Konfigurationen aus dem früheren Testarchiv bei. Es übergibt die alte Umgebungsvariable zum Sperren von Updates nicht mehr. Das verwaltete Paket enthält diese Wrapper nicht und erzwingt den verwalteten Modus selbst.

Die Integration verwendet die plattformneutrale Markierung `.multiace-managed` in ihrem dauerhaften Zustandsverzeichnis. Decays PR für verwaltete Pakete legt diese Schnittstelle fest:

- `MULTIACE_MANAGED=1`
- `MULTIACE_MANAGED_MARKER`
- `MULTIACE_APP_DIR`
- `MULTIACE_CONFIG_DIR` (das Verzeichnis mit `printer.cfg`,
  auf dem U1 `/home/lava/printer_data/config`)
- `MULTIACE_PRINTER_DATA`

Anhand der Markierung und der Pfade unterscheidet multiACE eine von der Plattform verwaltete Installation von einer eigenständigen Installation. Der multiACE-Code braucht dazu keine firmwarespezifischen Pfade oder Namen. ForgeU1 übergibt die fünf Variablen an den verwalteten Webdienst und behält die Standard-U1-Pfade von multiACE für Klipper bei.

## Integration deaktivieren oder entfernen {#disable-or-remove-it}

Setze **multiACE-Integration** in Firmware Config auf **Deaktiviert** und bestätige den Neustart. Der ForgeU1-Dienst stoppt die Weboberfläche, hebt die Einbindungen auf und entfernt das heruntergeladene Paket. Die dauerhafte ACE-Konfiguration bleibt erhalten. Du kannst sie prüfen oder bei erneuter Aktivierung wiederverwenden.

Ist ein Paket vorhanden, lässt sich aber nicht aktivieren, bricht die Aktivierung ab, hebt bereits erfolgte Einbindungen auf und lässt die Originalpfade von Klipper verfügbar. Eine kollidierende Datei oder ein belegter Webport führt zu einem Fehler. Die Aktivierung ersetzt keine andere Installation.

## Aktuelle Version und Umfang {#current-pin-and-scope}

ForgeU1 verwendet multiACE `2.01.1` aus der [Vorabversion `v2.01.1`](https://github.com/decay71/multiACE/releases/tag/v2.01.1) (Hotfix von `release1.99`), gebaut aus dem Quellcode-Commit [`ce7017c`](https://github.com/decay71/multiACE/commit/ce7017c39d386ab10eaf2862741d4ef58f736cf5). Die genaue URL des verwalteten Archivs und die SHA256-Prüfsumme sind in der Paketdefinition festgelegt. Das Installationsprogramm folgt keinem veränderlichen `latest`-Release und keinem ungeprüften Branch. Diese Version enthält den Tunnel für Gen 1, das Web-Hilfsprogramm für Vorabprüfungen und die aufgeteilten Klipper-Module (`ace_drivers.py`, `ace_unit.py`, `ace_swap.py` und weitere) als erforderliche Dateien des verwalteten Pakets. ForgeU1 bindet jede davon per Bind-Mount in Klippers `extras`-Verzeichnisbaum ein.

Solange multiACE aktiv ist, ersetzen `filament_feed_ace.py` und `extruder_ace.py` die Dateien `filament_feed.py` und `extruder.py`. Daher sind diese ForgeU1-Patches inaktiv:

- `09_park_detector_settle`
- `12_per_extruder_pa_lockout`
- `09_fan_gcode_sync` (nur der Patch-Abschnitt `extruder.py`)
- `18_filament_feed_phase3_duty_ramp`
- Die höhere Obergrenze für `preload_length` aus `39-feature-filament-feeders`

Das verwaltete Archiv `v2.01.1` enthält `tools/merge_ace_cfg.py`. ForgeU1 ruft dieses Hilfsprogramm bei der Paketaktualisierung auf, um neue Vorlagenoptionen in eine vorhandene Benutzerdatei `ace.cfg` zu übernehmen.

Dies ist eine vorläufige Integration für Hardwaretests. Paketstruktur, Prüfsummenprüfung, Shell-Syntax und Tests des verwalteten Modus aufseiten von multiACE wurden geprüft. Laden, Entladen, Werkzeugwechsel, Fehlerbehebung und lange Drucke müssen noch an einem angeschlossenen Drucker geprüft werden.

Melde Probleme mit ACE-Protokoll, Geräteerkennung und multiACE-Oberfläche im multiACE-Issue-Tracker unter https://github.com/decay71/multiACE/issues.. Melde Probleme mit Firmware-Paketen, Komponentenauswahl, Geräteberechtigungen und Aktivierung im ForgeU1-Issue-Tracker unter https://github.com/bloodf/ForgeU1/issues..

Das Image `extended-multiace` ist vom AFC-Profil getrennt. Kein Image kombiniert beide.
