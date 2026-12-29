---
title: "Dauerhafte Datenspeicherung"
---

# Dauerhafte Datenspeicherung {#data-persistence}

Die Snapmaker-Firmware setzt zur Stabilität standardmäßig alle Systemänderungen beim Neustart zurück.

## Regeln für USB-Geräte {#usb-device-rules}

Lass bei einem USB-Hub oder seriellen Adapter die dauerhafte Speicherung von Systemänderungen und den Debugmodus des Touchscreens aus. Lege `/oem/printer_data/config/extended/udev.d/` an und speichere dort eine reine Textdatei mit der Endung `.rules`. Verwende eine oder beide der folgenden Zeilen. Ersetze `2148` und `7022` durch die vierstelligen Hexadezimalwerte für die Hersteller- und Produkt-ID deines Hubs. Verwende Kleinbuchstaben.

```text
SUBSYSTEM=="usb", ATTR{idVendor}=="2148", ATTR{idProduct}=="7022", ATTR{power/control}="on"
SUBSYSTEM=="tty", KERNEL=="ttyUSB*", GROUP="lava", MODE="0660"
```

Die erste Zeile schaltet Autosuspend für passende USB-Geräte aus. Die zweite gewährt der Gruppe `lava` Lese- und Schreibzugriff auf serielle USB-Anschlüsse. Halte dich genau an die Leerzeichen, die Reihenfolge der Felder und die Anführungszeichen. Leerzeilen und Kommentare, die mit `#` beginnen, sind erlaubt. Verwende höchstens 16 reguläre Dateien mit je 4096 Byte und insgesamt höchstens 16 verschiedene Regeln. Links, ausführbare Befehle und andere Regeln führen dazu, dass alle Regeln übersprungen werden.

Aktiviere bei inaktivem Drucker in Firmware Config **Einstellungen > Anpassungen > Regeln für USB-Geräte** und starte dann neu. Die Einstellung ist standardmäßig deaktiviert. Beim Aktivieren prüft die Firmware die Dateien und setzt `/oem/.persist_udev`. Bei jedem Start prüft die Firmware sie erneut, bevor Klipper startet, und schreibt die Regeln nach `/run/udev/rules.d/`. Änderungen und das Deaktivieren werden beim Neustart wirksam. Die USB-Wiederherstellung und die Rücksetzfunktionen zur Fehlerbehebung entfernen das Kennzeichen.

## Dauerhafte Speicherung für das System aktivieren {#enable-system-persistence}

So behältst du Änderungen auf Systemebene unter `/etc` bei, etwa SSH-Passwörter oder autorisierte Schlüssel:

```bash
touch /oem/.debug
```

So stellst du den ursprünglichen Systemzustand wieder her:

```bash
rm /oem/.debug
reboot
```

## Druckerdaten {#printer-data}

Das Verzeichnis `/home/lava/printer_data` bleibt unabhängig von `/oem/.debug` immer erhalten.

## SSH-Schlüssel {#ssh-keys}

SSH-Schlüssel bleiben unabhängig von `/oem/.debug` bei Neustarts und Firmware-Updates erhalten:

- `/oem/dropbear/` enthält die autorisierten Schlüssel für `root` und den ed25519-Hostschlüssel. Nur `root` kann das Verzeichnis öffnen
- `/oem/printer_data/dropbear/authorized_keys_lava` enthält die autorisierten Schlüssel für `lava`

Frühere Versionen haben alle in `/oem/printer_data/dropbear/` gespeichert. Die `root`-Schlüssel und der Hostschlüssel werden beim ersten Start von SSH nach dem Update einmalig nach `/oem/dropbear/` verschoben. Siehe [SSH-Zugriff](ssh_access.md#authorized-keys).

## Firmware-Updates {#firmware-upgrades}

**Firmware-Upgrades löschen das System-Overlay und entfernen `/oem/.debug`.**

Nach dem Update kannst du die dauerhafte Speicherung bei Bedarf wieder aktivieren:

```bash
touch /oem/.debug
```
