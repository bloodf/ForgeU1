<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# HTTPS {#https}

HTTPS ist standardmäßig aus. Aktiviere es in **Firmware Config → Einstellungen → Fernzugriff → HTTPS-Zertifikat**. HTTPS gilt für Fluidd, Mainsail, Firmware Config und die zugehörigen nginx-Proxys, darunter Kameras, Syncthing und der KI-Assistent. Die bestehenden Einstellungen zur Web-Authentifizierung gelten weiterhin.

Ist HTTPS aktiviert, öffne den Drucker auf Port 443 mit `https://` und einem Namen, den das Serverzertifikat abdeckt. Externe Anfragen an Port 80 werden zu HTTPS weitergeleitet. ACME-Challenge-Anfragen sind ausgenommen. Lokale Druckerdienste können weiterhin HTTP über Loopback nutzen.

Änderungen an den HTTPS-Einstellungen starten nginx neu. Die Seite, über die du die Änderung gespeichert hast, kann dabei die Verbindung verlieren. Öffne den Drucker dann unter der neuen URL. Wähle **Deaktiviert**, um zu HTTP zurückzukehren und die Pflicht für Clientzertifikate aufzuheben. Während des Druckens sind die Einstellungen und die Aktion zum Aktualisieren des Zertifikats gesperrt. Automatische ACME-Verlängerungen laden das Zertifikat neu, ohne nginx neu zu starten.

Dieser Schutz gilt nur für Datenverkehr über nginx. Direkte Dienstports, etwa Moonraker auf Port 7125 und RTSP-Kamerastreams, behalten ihre Protokolle und Zugriffsregeln. Nutze für Moonraker die Einstellung **Nur Drucker**, wenn alle Moonraker-Clients über nginx zugreifen können. Stelle Slicer und andere Clients auf die HTTPS-URL um und richte sie so ein, dass sie dem Zertifikat vertrauen.

## Zertifikatsdateien {#certificate-files}

Lege das Verzeichnis in einer autorisierten SSH-Sitzung als Root an und installiere die für deinen Modus nötigen Dateien. Bewahre die ursprünglichen Schlüsseldateien und Zugangsdaten außerhalb freigegebener oder synchronisierter Speicher auf.

```sh
install -d -m 0700 /oem/forgeu1-https
install -m 0600 /path/to/fullchain.pem /oem/forgeu1-https/fullchain.pem
install -m 0600 /path/to/key.pem /oem/forgeu1-https/key.pem
```

Alle Eingabedateien unter `/oem/forgeu1-https` müssen reguläre Dateien mit Root als Eigentümer und dem Dateimodus `0600` sein. Setze zuerst `umask 077`, wenn du direkt in diesem Verzeichnis eine JSON-Datei anlegst. Das Verzeichnis enthält auch das aktive Zertifikat und die ACME-Kontoschlüssel. Schließe es von freigegebenen Speichern und von Backups aus, die andere lesen können.

### Selbstsigniert {#self-signed}

Wähle **Selbstsigniert**, um ein ein Jahr gültiges Zertifikat anzulegen. Es deckt den Hostnamen des Druckers, seinen Namen `.local` und Loopback ab. Ergänze vor dem Aktivieren alle weiteren verwendeten DNS-Namen oder festen IP-Adressen in `settings.json`:

```json
{
  "names": ["printer.example.net", "192.0.2.10"]
}
```

Kopiere das öffentliche Zertifikat über deine vertrauenswürdige SSH-Verbindung aus `/oem/forgeu1-https/active/fullchain.pem`. Importiere es in den Zertifikatsspeicher deines Browsers oder Geräts, sofern dieser das unterstützt. Du kannst den SHA-256-Fingerabdruck mit dem Zertifikat vergleichen, das der Browser anzeigt:

```sh
openssl x509 -in /oem/forgeu1-https/active/fullchain.pem -noout -fingerprint -sha256
```

Wähle **Aktionen → Dienste → HTTPS-Zertifikat aktualisieren**, um das Zertifikat nach dem Hinzufügen eines Namens oder vor Ablauf neu zu erzeugen. Richte auf jedem Client das Vertrauen in das neue Zertifikat ein.

### Manuell {#manual}

Installiere `fullchain.pem` mit dem Serverzertifikat gefolgt von den Zwischenzertifikaten und `key.pem` mit dem passenden unverschlüsselten PEM-Schlüssel. Trage die von den Clients verwendeten Namen oder IP-Adressen in die Zertifikatserweiterung „Subject Alternative Name“ ein. Liste eigene Hostnamen unter `names` in `settings.json` auf, damit Firmware Config diese Hosts akzeptiert. Wähle **Manuelles Zertifikat**. Führe nach dem Ersetzen der Dateien **HTTPS-Zertifikat aktualisieren** aus, um das neue Paar zu laden.

### ACME {#acme}

Füge das Objekt `acme` zu `settings.json` hinzu und wähle dann **ACME**. Standardmäßig verwendet die Firmware das Verzeichnis von Let's Encrypt. Der Drucker braucht funktionierendes DNS, die richtige Uhrzeit und Zugriff auf das ACME-Verzeichnis. Eine private CA kann eine eigene HTTPS-Verzeichnis-URL verwenden. Installiere für eine private Vertrauenskette das CA-Bundle als `/oem/forgeu1-https/acme-ca.pem` und richte auf jedem Client das Vertrauen in die ausstellende CA des Serverzertifikats ein.

```json
{
  "acme": {
    "domains": ["printer.example.net"],
    "challenge": "http-01",
    "email": "operator@example.net",
    "server": "https://acme-v02.api.letsencrypt.org/directory"
  }
}
```

Bei HTTP-01 muss die CA Port 80 des Druckers über jede für die Domain veröffentlichte DNS-Adresse erreichen. Verwende DNS-01, wenn der Drucker nicht über HTTP erreichbar ist oder du ein Wildcard-Zertifikat brauchst. Trage für ein Wildcard-Zertifikat den genauen Hostnamen des Druckers in die oberste Liste `names` ein, damit Firmware Config ihn akzeptiert. Setze für DNS-01 `challenge` auf `dns-01` und richte einen DNS-Server ein, der Updates nach RFC 2136 annimmt. Verwende einen TSIG-Schlüssel, der nur für die betreffenden `_acme-challenge`-TXT-Einträge berechtigt ist. Die CA muss diese Einträge abfragen können. Wenn eine private CA External Account Binding (EAB) verlangt, gib beide EAB-Felder an. Speichere die passenden Felder in `acme-secrets.json`:

```json
{
  "eab_kid": "account-key-id",
  "eab_hmac": "base64url-hmac-from-ca",
  "rfc2136": {
    "server": "dns.example.net",
    "port": 53,
    "zone": "example.net.",
    "key_name": "printer-acme.example.net.",
    "key_algorithm": "hmac-sha256",
    "key_secret": "base64-tsig-secret"
  }
}
```

Die Verlängerung läuft zweimal täglich. Wähle **HTTPS-Zertifikat aktualisieren**, um Änderungen am ACME-Verzeichnis, an Namen oder am Challenge-Verfahren vor der automatischen Verlängerung anzuwenden. Die Verlängerung liest die aktuellen Anmeldedateien. Schlägt die Ausstellung fehl, bleibt das aktive Zertifikat erhalten.

## Clientzertifikate {#client-certificates}

Mit mTLS prüft nginx bei HTTPS auch das Clientzertifikat. Beziehe ein Clientzertifikat mit privatem Schlüssel von einer CA, die du kontrollierst. Importiere beide in den Browser oder Client, meist als passwortgeschützte PKCS#12-Datei. Installiere als `/oem/forgeu1-https/client-ca.pem` nur das öffentliche CA-Bundle, dem nginx vertrauen soll.

1. Aktiviere HTTPS und prüfe, ob der Browser dem Serverzertifikat vertraut.
2. Wähle **Clientzertifikate → Vorabprüfung**. Öffne `https://<printer-name>/https-check` in dem Browser, mit dem du den Drucker verwaltest. Die Adresse leitet auf Port 4443 weiter, der nur die Vorabprüfung bereitstellt.
3. Wähle bei der Abfrage dein Clientzertifikat. Fahre nur fort, wenn die Prüfung `Client certificate verification: SUCCESS` meldet. Prüfe jeden Browser und Client, der Zugriff benötigt, bevor du mTLS verpflichtend machst.
4. Wähle **Erforderlich** und öffne erneut die normale HTTPS-URL. Port 4443 wird geschlossen. HTTPS-Clients benötigen ein Zertifikat, dem das bei der Vorabprüfung geprüfte CA-Bundle vertraut, sowie die von der vorhandenen Web-Authentifizierung verlangten Zugangsdaten.

Stelle vor dem Austausch der Client-CA sicher, dass du eine funktionierende Verwaltungssitzung hast. Wähle **Aus**, installiere das neue Bundle und wiederhole die Vorabprüfung, bevor du **Erforderlich** wählst.

## Wiederherstellung {#recovery}

Wenn HTTPS oder mTLS den Zugriff verhindert, lege eine leere Datei namens `https-recover.txt` im Stammverzeichnis eines USB-Laufwerks an und stecke es in den Drucker. Läuft nginx nicht, starte den Drucker mit eingestecktem Laufwerk neu. Die Wiederherstellung deaktiviert HTTPS und mTLS und stellt HTTP wieder her. Der Drucker entfernt die Markierungsdatei nach der Wiederherstellung. Die Zertifikatsdateien bleiben zur Fehlersuche und erneuten Einrichtung verfügbar.

Mit SSH-Zugriff als Root kannst du HTTP ohne USB-Laufwerk mit `/usr/local/sbin/forgeu1-https recover` wiederherstellen.
