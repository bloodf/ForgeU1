---
title: "SSH-Zugriff"
---

# SSH-Zugriff {#ssh-access}

Ab v1.2.0 kannst du den SSH-Zugriff direkt über die Druckeroberfläche aktivieren.

Öffne `Settings` > `Maintenance` > `Root Access` > Agree (zum Bestätigen nach unten scrollen) > `Open`.

SSH über die Weboberfläche des Druckers einstellen:

1. Öffne `http://<printer-ip>/firmware-config/` im Browser.
2. Scrolle zum Abschnitt für SSH-Zugriff und wähle eine Option:
   - `Enabled`: Anmeldung mit Passwort und öffentlichem Schlüssel
   - `Enabled (Public key only)`: Anmeldung nur mit öffentlichem Schlüssel, Passwortanmeldung deaktiviert
   - `Disabled`

## SSH per USB aktivieren {#enabling-ssh-via-usb}

Wenn die Ersteinrichtung nicht abgeschlossen werden kann oder Touchscreen und Weboberfläche nicht erreichbar sind, kannst du SSH mit einem FAT32-USB-Stick beim Start aktivieren. Das kann etwa nach dem Einsatz von `extended-recover.txt` oder `full-recover.txt` nötig sein, da beide `[remote_access]` `ssh` auf `false` zurücksetzen:

1. Lege auf einem FAT32-USB-Stick eine leere Datei namens `enable-ssh.txt` an
   (Unter Windows mit ausgeblendeten Dateierweiterungen wird auch `enable-ssh.txt.txt` erkannt).
2. Stecke den USB-Stick in den Drucker und starte ihn neu.
3. Beim Start setzt `S49extended-config` den Eintrag `[remote_access]` `ssh` auf `true` in
   `extended2.cfg`, löscht die Auslösedatei nur, wenn `[remote_access]` `ssh` beim erneuten Lesen `true` ergibt, schreibt ein Diagnoseprotokoll nach `enable-ssh-log.txt` auf dem USB-Stick (UTC-Zeitstempel, Ergebnis der SSH-Aktivierung und IPv4-Adressen auf `eth0` und `wlan0`) und synchronisiert den Datenträger. Falls `extended2.cfg` nicht gelesen werden kann oder `ssh` beim erneuten Lesen nicht `true` ergibt, bleibt `enable-ssh.txt` auf dem USB-Stick. `enable-ssh-log.txt` protokolliert den Fehler und schlägt `extended-recover.txt` vor.
4. Der Drucker wartet im Hintergrund bis zu 90 Sekunden auf eine Antwort von Dropbear und eine IPv4-Adresse. Im Protokoll zeigt `dropbear`, ob der Dienst antwortet, und `ssh_enable`, ob die Einstellung übernommen wurde. Warte 2 volle Minuten, bevor du den USB-Stick abziehst.
5. Ziehe den USB-Stick ab und lies bei Bedarf `enable-ssh-log.txt`,
   um das Ergebnis zu prüfen oder die IP-Adresse des Druckers zu ermitteln.

`enable-ssh.txt` setzt `ssh` immer auf `true`. Wenn `ssh` zuvor auf `pubkey_only` stand, überschreibt die Auslösedatei diese Einstellung. Die Anmeldung mit Passwort funktioniert wieder, bis du in der Weboberfläche erneut `Enabled (Public key only)` einstellst.

Du kannst `enable-ssh.txt` neben `extended-recover.txt` auf demselben USB-Stick ablegen, um die Konfiguration zurückzusetzen, ohne den SSH-Zugriff zu verlieren. Einzelheiten stehen unter [SSH per USB erneut aktivieren](firmware_config.md#re-enabling-ssh-via-usb).

## Zugangsdaten {#credentials}

- Benutzer: `root` / Passwort: `snapmaker`
- Benutzer: `lava` / Passwort: `snapmaker`

Mit `Enabled (Public key only)` werden diese Passwörter nicht akzeptiert. Melde dich mit einem Schlüssel an.

## Anmeldung mit öffentlichem Schlüssel einrichten {#setting-up-public-key-login}

Zum Hochladen des öffentlichen Schlüssels ist die Passwortanmeldung nötig. Führe diesen Schritt vor dem Wechsel zu `Enabled (Public key only)` aus:

1. Stelle SSH in der Weboberfläche auf `Enabled`.
2. Kopiere deinen öffentlichen Schlüssel mit dem oben genannten Passwort für jeden benötigten Benutzer auf den Drucker:

   ```bash
   ssh-copy-id -i ~/.ssh/id_ed25519.pub root@<printer-ip>
   ssh-copy-id -i ~/.ssh/id_ed25519.pub lava@<printer-ip>
   ```

   `ssh-copy-id` fügt den Schlüssel an `~/.ssh/authorized_keys` auf dem Drucker an. Diese Datei liegt in `/oem/printer_data/dropbear/` (siehe [Autorisierte Schlüssel](#authorized-keys)).
3. Melde dich mit dem Schlüssel an, um ihn zu prüfen:

   ```bash
   ssh root@<printer-ip>
   ```

4. Stelle SSH in der Weboberfläche auf `Enabled (Public key only)`.

Wenn du zu `Enabled (Public key only)` wechselst, bevor ein Schlüssel hochgeladen wurde, ist keine Anmeldung per SSH mehr möglich. Stelle SSH in der Weboberfläche wieder auf `Enabled` und lade einen Schlüssel hoch.

## Verbindung herstellen {#connecting}

```bash
ssh root@<printer-ip>
```

Ersetze `<printer-ip>` durch die IP-Adresse deines Druckers.

## Autorisierte Schlüssel {#authorized-keys}

Die öffentlichen Schlüssel für `root` und `lava` liegen in `/oem/printer_data/dropbear/`:

- `/oem/printer_data/dropbear/authorized_keys_root`
- `/oem/printer_data/dropbear/authorized_keys_lava`

Beim ersten Start von SSH wird `~/.ssh/authorized_keys` für jeden Benutzer als symbolischer Link auf die entsprechende oben genannte Datei angelegt. Dort hinzugefügte Schlüssel bleiben daher über Neustarts hinweg erhalten. Wenn `~/.ssh/authorized_keys` bereits als reguläre Datei existiert, bleibt sie unverändert und wird nicht nach `/oem` verschoben.

## Hostschlüssel {#host-key}

Der ed25519-Hostschlüssel liegt unter `/oem/printer_data/dropbear/dropbear_ed25519_host_key`. Wenn er fehlt, wird er mit `dropbearkey` erzeugt. Ein bereits unter `/etc/dropbear/dropbear_ed25519_host_key` vorhandener Schlüssel wird beim Start dorthin verschoben. Der Drucker behält damit denselben Hostschlüssel und SSH-Clients melden keine Schlüsseländerung.

## Passwörter ändern {#changing-passwords}

Aktiviere die dauerhafte Speicherung, damit geänderte Passwörter Neustarts überstehen. Siehe [Dauerhafte Datenspeicherung](data_persistence.md).

## Sicherheitshinweise {#security-considerations}

- SSH gewährt vollständigen Systemzugriff auf deinen Drucker
- Aktiviere SSH nur in vertrauenswürdigen Netzwerken
- Deaktiviere SSH nach Möglichkeit, wenn du es nicht brauchst
- Ändere nach der ersten Anmeldung die Standardzugangsdaten oder verwende die Anmeldung mit öffentlichem Schlüssel
