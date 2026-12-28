---
title: "Cloud-Fernzugriff (experimentell)"
---

# Cloud-Fernzugriff (experimentell) {#cloud-remote-access-experimental}


Steuere deinen Drucker aus der Ferne über Cloud-Anbieter für Fernzugriff.

> **Hinweis:** Die Firmware lädt Cloud-Anbieter bei Bedarf herunter, sobald du sie aktivierst. Unter [Einbindung von Drittanbieter-Komponenten](design/third_party.md) steht, wie die Firmware externe Komponenten verwaltet.

> **Warnung:** Diese Funktion ist experimentell. Cloud-Dienste benötigen zusätzliche CPU-Leistung und zusätzlichen Arbeitsspeicher. Das kann bei laufenden Drucken die Druckqualität oder Zuverlässigkeit beeinträchtigen. Beobachte die Systemleistung.

## Unterstützte Anbieter {#supported-providers}

- **none**: Cloud-Zugriff aus (Standard)
- **octoeverywhere**: Fernzugriff über [OctoEverywhere.com](https://octoeverywhere.com)

## OctoEverywhere {#octoeverywhere}

- Von überall auf deinen Drucker zugreifen
- KI-Druckfehlererkennung und Benachrichtigungen
- Webcam-Stream und Zeitraffer
- Ohne Portweiterleitung oder VPN-Konfiguration

### Über die Weboberfläche von Firmware Config (empfohlen) {#using-firmware-config-web-ui-preferred}

Öffne [Firmware Config](firmware_config.md) und wechsle zu „Fernzugriff“. Wähle unter „Cloud-Anbieter“ OctoEverywhere. Firmware Config lädt das OctoEverywhere-Plugin automatisch herunter, installiert es und zeigt die Schritte zur Kontoverknüpfung an.

### Manuelle Einrichtung (erweitert) {#manual-setup-advanced}

**Schritt 1:** Lade OctoEverywhere herunter. Dafür brauchst du eine Internetverbindung:
```bash
ssh root@<printer-ip>
extended-pkg octoeverywhere download
```

**Schritt 2:** Bearbeite `extended/extended2.cfg` und setze `cloud`:
```ini
[remote_access]
cloud: octoeverywhere
```

**Schritt 3:** Starte den Cloud-Dienst:
```bash
/etc/init.d/S99cloud restart
```

**Schritt 4:** Lade `octoeverywhere.log` aus Mainsail oder Fluidd herunter, um die URL für die Kontoverknüpfung zu finden. Öffne die URL im Browser, um deinen Drucker mit deinem OctoEverywhere.com-Konto zu verknüpfen.

Hilfe findest du beim [OctoEverywhere-Support für den Snapmaker U1](https://octoeverywhere.com/s/snapmaker-u1).
