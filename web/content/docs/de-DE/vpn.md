---
title: "VPN-Fernzugriff (experimentell)"
---

# VPN-Fernzugriff (experimentell) {#vpn-remote-access-experimental}

Steuere deinen Drucker über einen VPN-Anbieter aus der Ferne.

> **Hinweis:** Die Firmware lädt VPN-Anbieter bei Bedarf herunter, sobald du sie aktivierst. Unter [Einbindung von Drittanbieter-Komponenten](design/third_party.md) steht, wie die Firmware externe Komponenten verwaltet.

> **Warnung:** Diese Funktion ist experimentell. VPN-Dienste benötigen zusätzliche CPU-Leistung und zusätzlichen Arbeitsspeicher. Das kann bei laufenden Drucken die Druckqualität oder Zuverlässigkeit beeinträchtigen. Schalte das VPN beim Drucken aus oder beobachte die Systemleistung.

## Unterstützte Anbieter {#supported-providers}

- **none**: VPN aus (Standard)
- **tailscale**: Druckerzugriff in deinem [Tailnet](https://tailscale.com)

## Tailscale {#tailscale}

- Von überall vollen Zugriff auf deinen Drucker erhalten
- Ohne Portweiterleitung

### Über die Weboberfläche von Firmware Config (empfohlen) {#using-firmware-config-web-ui-preferred}

Öffne [Firmware Config](firmware_config.md), wechsle zu „Fernzugriff“ und wähle Tailscale unter „VPN-Anbieter“. Die Firmware lädt Tailscale automatisch herunter und installiert es.

### Manuelle Einrichtung (erweitert) {#manual-setup-advanced}

Für die Einrichtung von Tailscale brauchst du [SSH-Zugriff](ssh_access.md) auf den Drucker.

**Schritt 1:** Lade Tailscale herunter. Dafür brauchst du eine Internetverbindung:
```bash
ssh root@<printer-ip>
extended-pkg tailscale download
```

**Schritt 2:** Bearbeite `extended/extended2.cfg` und setze `vpn`:
```ini
[remote_access]
vpn: tailscale
```

**Schritt 3:** Starte den VPN-Dienst:
```bash
/etc/init.d/S99vpn restart
```

**Schritt 4:** Melde dich mit dem [Befehl tailscale up](https://tailscale.com/kb/1241/tailscale-up) an deinem Tailnet an:
```bash
tailscale up

# show your tailscale IP
tailscale status | grep lava
100.95.6.132     lava               username@  linux    -
```

Mit `tailscale up --ssh` kannst du [Tailscale SSH](https://tailscale.com/kb/1193/tailscale-ssh) aktivieren und dich über Tailscale statt mit SSH-Passwörtern oder -Schlüsseln authentifizieren.

### Optional SSL-Zertifikate aktivieren {#optional-enable-ssl-certificates}

Tailscale kann mit [Tailscale Serve](https://tailscale.com/kb/1312/serve) SSL-Zertifikate von Let's Encrypt für deinen Drucker erzeugen:

```bash
tailscale serve --bg 80
# to disable: tailscale serve reset
```

Sicher aufrufen unter `https://lava.${YOUR_TAILNET}.ts.net/`

Beim ersten Aufruf dauert es etwa eine Minute, bis das Zertifikat erstellt ist.

Erfahrene Nutzer können [Funnel](https://tailscale.com/kb/1223/funnel) aktivieren, um Fluidd und Mainsail im öffentlichen Internet erreichbar zu machen. Aktiviere es nur, wenn du die Folgen für die Sicherheit sicher einschätzen kannst.
