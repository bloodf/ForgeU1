---
title: "Drittanbieter-Integrationen"
---

# Drittanbieter-Integrationen {#third-party-integrations}

Diese Firmware lädt Drittanbieter-Komponenten bei Bedarf herunter und prüft sie kryptografisch.

## Entwurfsprinzipien {#design-principles}

Größere externe Komponenten, die für den Grundbetrieb des Druckers entbehrlich sind, gehören nicht zum Firmware-Abbild. Für diese Komponenten gilt:

1. Sie werden bei Bedarf heruntergeladen, wenn du sie aktivierst.
2. Sie sind auf bestimmte Versionen festgelegt.
3. Sie werden anhand von SHA256-Prüfsummen geprüft.

Das verkleinert das Firmware-Abbild, ermöglicht unabhängige Aktualisierungen und hält optionale Funktionen vom Grundbetrieb getrennt.

## Aufbau der Implementierung {#implementation-pattern}

`extended-pkg` installiert externe Komponenten als gemeinsamer Paketmanager für alle Integrationen. Er lädt das Archiv herunter, prüft die Prüfsumme, entpackt es und setzt `latest` auf das neue Ziel. Eine Integration deklariert nur, *was* heruntergeladen wird, und zwar in einer Definitionsdatei, die `extended-pkg` aus `/usr/local/share/extended-pkg/<name>` einliest.

`extended-pkg` gehört zum Overlay `01-system-utils`. Jede Definition wird mit dem Overlay ausgeliefert, zu dem die Anwendung gehört.

### Beispiel {#example}

Die VPN-Integration (`extended-pkg tailscale`) zeigt diesen Aufbau:

```bash
PKG_LABEL="Tailscale"
PKG_VERSION=1.92.5
PKG_URL="https://pkgs.tailscale.com/stable/tailscale_${PKG_VERSION}_arm64.tgz"
PKG_SHA256=13a59c3181337dfc9fdf9dea433b04c1fbf73f72ec059f64d87466b79a3a313c
PKG_BINARIES="tailscale tailscaled"
```

Merkmale:
- Version fest auf `1.92.5` gesetzt
- Download aus dem Paket-Repository des Upstream-Projekts
- Fest hinterlegte SHA256-Prüfsumme zur Verifikation
- Im Firmware-Abbild nicht enthalten
- Installiert unter `/oem/apps/tailscale/tailscale-${PKG_VERSION}`, worauf `/oem/apps/tailscale/latest` verweist

### Paketdefinition {#definition-reference}

Drei Variablen sind Pflicht:

| Variable | Bedeutung |
| --- | --- |
| `PKG_VERSION` | Festgelegte Version. |
| `PKG_URL` | Archiv-URL – ein `.zip` oder ein mit gzip komprimiertes tar-Archiv. |
| `PKG_SHA256` | Erwartete Prüfsumme des Archivs. |

Die übrigen Variablen sind optional. Ihre Standardwerte leiten sich aus `<name>` ab:

| Variable | Standard | Bedeutung |
| --- | --- | --- |
| `PKG_LABEL` | `<name>` | Lesbarer Name für Meldungen. |
| `PKG_APP_DIR` | `/oem/apps/<name>` | Stammverzeichnis der Installation. |
| `PKG_PREFIX` | `<name>` | Verzeichnisname mit Version, ohne `-$PKG_VERSION`. Setze ihn, wenn das Archiv beim Entpacken nicht das Verzeichnis `<name>-<version>` erzeugt. |
| `PKG_STRIP_COMPONENTS` | `1` | Anzahl der führenden Verzeichnisebenen, die beim Entpacken wegfallen: `1` oder `0`. Setze `0`, wenn die Dateien direkt auf der obersten Archivebene liegen. |
| `PKG_BINARIES` | *(keiner)* | Pfade relativ zum Installationsverzeichnis. Sie müssen vorhanden und ausführbar sein, damit das Paket als installiert gilt. Ist der Wert leer, genügt das Verzeichnis. |
| `PKG_CLEAN_PATHS` | *(keiner)* | Weitere Pfade, die `clean` entfernt, etwa Zustandsverzeichnisse außerhalb des Installationsstamms. |
| `PKG_LEGACY_DIR` | *(keiner)* | Installationsverzeichnis aus der Zeit vor `latest`. Es bleibt bis zum nächsten Upgrade in Nutzung und wird entfernt, sobald das Upgrade es ersetzt. |

Braucht eine Definition weitere Installationsschritte, kann sie Folgendes definieren:

```bash
pkg_post_install() {
    local staging=$1
    ...
}
```

Der Hook arbeitet nach dem Entpacken im temporären Installationsverzeichnis, bevor die Installation an den Zielort verschoben wird. Ein Rückgabewert ungleich null bricht die Installation ab. OctoEverywhere erstellt darüber seine virtuelle Python-Umgebung.

### Eine Integration hinzufügen {#adding-an-integration}

1. Lege eine Definition ab unter
   `overlays/firmware-extended/<overlay>/root/usr/local/share/extended-pkg/<name>` und setze mindestens `PKG_VERSION`, `PKG_URL` und `PKG_SHA256`.
2. Setze `PKG_BINARIES`, damit `check` vollständige von unvollständigen Installationen unterscheiden kann.
3. Rufe `extended-pkg <name> download` aus der Firmware-Config-Aktion des Overlays auf
   und `extended-pkg <name> exec <binary>` überall dort, wo die App gestartet wird.
4. Dokumentiere die Komponente gemäß den Anforderungen unten.

`extended-pkg` selbst sollte keine Änderungen benötigen. Wenn doch, steuere das Verhalten über einen neuen Parameter `PKG_*`, ohne einen Sonderfall für den App-Namen einzubauen.

## Feste Versionen {#strict-versioning}

Jede externe Komponente ist auf eine bestimmte Version festgelegt:
- Die Versionsnummer steht fest in der Paketdefinition.
- Es gibt keine automatischen Updates.
- Ein Upgrade erfordert ein Firmware-Update mit neuer Version und Prüfsumme.
- Dieselbe Firmware-Version lädt dieselbe Version der externen Komponente herunter.

Downloads werden mit SHA256-Prüfsummen geprüft. Schlägt die Prüfung fehl, bricht die Installation ab.

## Schnittstelle des Paketmanagers {#package-manager-interface}

`extended-pkg <name> <command>` stellt folgende Befehle bereit:

- `check` – prüfen, ob die Komponente installiert ist
- `needs_upgrade` – melden, ob die installierte Version von der festgelegten abweicht
- `download` – Komponente herunterladen, prüfen und installieren
- `upgrade` – Komponente erneut herunterladen und über die vorhandene Installation installieren
- `clean` – installierte Komponente entfernen
- `exec <binary> [args...]` – eine Binärdatei der installierten Komponente ausführen

## Anforderungen an die Dokumentation {#documentation-requirements}

Dokumentiere Drittanbieter-Komponenten in der passenden Datei der Kategorie (z. B. `docs/vpn.md`, `docs/cloud.md`). Gib Folgendes an:

1. **Sachliche technische Beschreibung** – erkläre ohne Werbesprache, was die Komponente tut
2. **Installationsanleitung** – beschreibe, wie die Komponente aktiviert und heruntergeladen wird
3. **Konfiguration** – führe notwendige Einrichtungsschritte und Einstellungen auf
4. **Nutzung** – beschreibe, wie die installierte Komponente verwendet wird
5. **Einschränkungen** – führe bekannte Grenzen und Probleme auf
6. **Verweis auf dieses Dokument** – verlinke für technische Einzelheiten auf diesen Entwurf

Die Dokumentation bleibt sachlich und neutral. Verzichte auf Werbematerial und subjektive Aussagen.
