---
title: "Hostname des Druckers"
---

# Hostname des Druckers {#printer-hostname}

Wenn der Drucker per DHCP eine IP-Adresse anfordert, kann er dem Router den werkseitigen Hostnamen (`U1`), den eingestellten Druckernamen oder einen eigenen Namen übermitteln. Die meisten Heimrouter übernehmen den Hostnamen ins lokale DNS. So erreichst du den Drucker unter einer Adresse wie `http://workshop-u1.home.lan`, ohne seine IP-Adresse zu kennen.

Dieser Fork verwendet standardmäßig **Werkseinstellung (U1)**. Das Verhalten entspricht damit der Originalfirmware, bis du in Firmware Config einen automatischen oder eigenen Hostnamen einstellst.

## Modi {#modes}

Stelle den Modus in [Firmware Config](firmware_config.md) unter **Einstellungen > Netzwerk > Hostname** oder in `extended/extended2.cfg` unter `[network]` ein:

```ini
[network]
hostname_mode: stock   # stock (default), auto, or custom
# hostname: shop-printer
```

- **Werkseinstellung (U1)** (`stock`, Standard): Der Systemhostname bleibt `U1` und der Hintergrunddienst zur Erkennung von Namensänderungen läuft nicht. Beim Wechsel von `auto` oder `custom` zurück zu diesem Modus stellt der Drucker `U1` wieder her und erneuert seine DHCP-Lease.
- **Automatisch (Druckername)** (`auto`): Der Drucker leitet aus dem am Touchscreen oder in Fluidd eingestellten Druckernamen einen gültigen Hostnamen ab und überwacht Namensänderungen. Nach einer Umbenennung übernimmt er den neuen Hostnamen innerhalb weniger Sekunden und erneuert seine DHCP-Lease.
- **Benutzerdefiniert…** (`custom`): Verwendet den in `[network] hostname` hinterlegten festen Hostnamen aus 1–63 Buchstaben, Ziffern oder Bindestrichen.

## Drucker umbenennen {#renaming-the-printer}

Unter **Automatisch (Druckername)** wandelt der Drucker seinen Namen in ein gültiges Hostname-Label nach RFC 1123 um:

- Großbuchstaben werden kleingeschrieben
- Apostrophe entfallen
- Leerzeichen und andere Zeichen werden zu `-`
- Aufeinanderfolgende `-` werden zusammengefasst und `-` am Anfang und Ende entfernt
- Das Ergebnis wird auf 63 Zeichen gekürzt

| Druckername | Hostname |
|--------------|----------|
| `U1` (Standard) | `u1` |
| `Kim's U1 #2` | `kims-u1-2` |
| `Workshop U1` | `workshop-u1` |
| `打印机` | `u1` (kein gültiges Zeichen übrig) |

## Einrichtung in Firmware Config {#configuring-in-firmware-config}

1. Öffne [Firmware Config](firmware_config.md).
2. Öffne **Einstellungen > Netzwerk > Hostname** und wähle **Werkseinstellung (U1)**, **Automatisch (Druckername)** oder **Benutzerdefiniert…**.
3. Gib unter **Benutzerdefiniert…** einen Hostnamen aus 1–63 Buchstaben, Ziffern oder Bindestrichen ein.

![Einstellung für den Hostnamen in Firmware Config](screenshots/hostname-setting.png)

![Eingabe eines benutzerdefinierten Hostnamens](screenshots/hostname-custom.png)

Um einen vorhandenen benutzerdefinierten Hostnamen zu ändern, wähle erst **Werkseinstellung (U1)** oder **Automatisch (Druckername)** und dann erneut **Benutzerdefiniert…**.

Oben in Firmware Config zeigt der Abschnitt **Netzwerk** den aktuellen Hostnamen. Liefert der Router eine DNS-Domäne, hängt die Firmware sie an. Beispiel: `workshop-u1.home.lan`.

![Aktueller Hostname im Netzwerkstatus](screenshots/hostname-status.png)

Wird der Name nicht aufgelöst, prüfe die Router-Einstellungen. Manche Router tragen DHCP-Hostnamen nicht ins DNS ein. Bei anderen musst du eine Einstellung wie „DHCP-Hostnamen registrieren“ oder „Lokales DNS“ aktivieren.
