---
title: "Druckervarianten"
---

# Druckervarianten {#printer-versions}

Der U1 wird mit zwei Hauptplatinen ausgeliefert. `S60klipper` liest das Chipmodell der Haupt-MCU und wählt die Klipper-Konfiguration aus. `S99firmware-config` liest dasselbe Modell und legt eine Markierungsdatei an, damit Funktionen die Hauptplatinen unterscheiden können.

| Markierungsdatei | Haupt-MCU | Klipper-Konfiguration | X-, Y- und Z-Treiber |
|---|---|---|---|
| `/var/run/printer-v1` | `stm32f103xe` | `printer.cfg` | TMC2240 (X, Y), TMC2209 (Z) |
| `/var/run/printer-v2` | `gd32h757` | `printer_v2.cfg` | `mclib` |

Maßgeblich ist das Chipmodell, das `/home/lava/bin/systemUpgrade.sh show-model mcu0` ausgibt. Es kann vom Firmware-Dateinamen abweichen: Die Werksdatei für `printer-v1` heißt `at32f403a.bin`, meldet aber `stm32f103xe`.

## Andere Modelle {#other-models}

Bei anderen Modellen wird keine Markierungsdatei angelegt. Das Modell erscheint in einer Warnung im Protokoll. `S60klipper` startet Klipper dennoch mit `printer.cfg`. Ergänze für eine neue Hauptplatine ihr Modell in `detect_printer_version` in `S99firmware-config` und in der obigen Tabelle.

## Wann die Markierungsdateien verfügbar sind {#when-the-flags-exist}

- `S99firmware-config` legt bei jedem Start vor der Weboberfläche eine der Dateien an. Nach einem Neustart sind die Dateien gelöscht.
- Wenn das Modell nicht gelesen werden kann, etwa weil Klipper gestoppt und die MCU ausgeschaltet ist, wiederholt der Dienst den Versuch etwa fünf Sekunden lang.
  Bei einem unbekannten Modell startet der Dienst keinen weiteren Versuch.
- Wenn der Dienst die Hauptplatine nicht bestimmen kann, protokolliert er eine Warnung und behält eine vorhandene Markierungsdatei aus einem früheren Start bei.
- Ohne Markierungsdatei bleiben Funktionen für einzelne Varianten ausgeblendet.
- Klipper startet vor dem Anlegen der Markierungsdateien. Verwende sie daher nicht in `klipper.d`-Hooks.

## Eine Funktion einer Variante zuordnen {#marking-a-feature}

Setze `if` in der Funktion `firmware-config`, um die Einstellung nur für eine Variante anzuzeigen:

```yaml
if: test -e /var/run/printer-v1
```

Verwende `printer-v2` für Funktionen der Hauptplatine `gd32h757`. Prüfe immer, ob die benötigte Markierungsdatei vorhanden ist. Die Abwesenheit der anderen Datei reicht nicht aus. Verknüpfe die Prüfung mit anderen Bedingungen in einer Liste oder mit `any`/`all` (siehe [Funktionen in Firmware Config](../development.md#firmware-config-functions)).

`if` blendet nur die Einstellung aus. Dateien, die durch diese Einstellung bereits angelegt wurden, bleiben bestehen.

## Klipper-Konfiguration ändern {#changing-the-klipper-config}

Patches für `printer.cfg` gelten nicht für `printer_v2.cfg`. Patche beide Dateien und übernimm die Pins aus der jeweiligen Werksdatei. Dateien unter `extended/klipper/` werden bei beiden Varianten geladen. Sie dürfen nur Abschnitte verwenden, die bei beiden vorhanden sind, sofern die Einstellung, die diese Dateien anlegt, nicht auf eine Variante beschränkt ist.
