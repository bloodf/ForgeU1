---
title: "Syncthing"
---

# Syncthing {#syncthing}

Syncthing teilt Dateien wie G-Code zwischen vertrauenswürdigen Geräten. Die Funktion ist experimentell, standardmäßig aus und benötigt die Base-Firmware von ForgeU1 v1.1.0. Beim Aktivieren lädt ForgeU1 die festgelegte stabile Version für Linux arm64 herunter.

## Syncthing einrichten {#set-up-syncthing}

1. Aktiviere die Web-Authentifizierung in [Firmware Config](firmware_config.md) und melde dich bei Fluidd oder Mainsail an. Verwende ein vertrauenswürdiges Netzwerk.
2. Öffne bei inaktivem Drucker in Firmware Config **Integrationen** und aktiviere **Syncthing**. Der Download benötigt eine Internetverbindung.
3. Öffne den Link **Syncthing** oder rufe `/syncthing/` unter derselben Druckeradresse auf. Setze unter **Aktionen → Einstellungen → GUI** sofort einen Benutzernamen und ein Passwort für die Oberfläche. Syncthing startet ohne eigene GUI-Zugangsdaten. Ist die Web-Authentifizierung aus, können von Moonraker als vertrauenswürdig eingestufte Clients die Oberfläche erreichen, bevor du ein Passwort setzt.
4. Füge jedes Gerät mit seiner Geräte-ID hinzu und wähle einen eigenen Ordner für die Freigabe. Bewahre Druckerkonfiguration, Zugangsdaten und für den laufenden Druck benötigte Dateien außerhalb freigegebener Ordner auf. Kopple nur Geräte, denen du vertraust.

Die Oberfläche lauscht auf `127.0.0.1:8384`. Fluidd und Mainsail leiten `/syncthing/` weiter und prüfen die Moonraker-Berechtigung. Bei aktiver Web-Authentifizierung braucht der Browser eine gültige Moonraker-Anmeldung zusätzlich zu einer gegebenenfalls eingerichteten Syncthing-Anmeldung. Dienständerungen in Firmware Config beachten **Laufende Drucke schützen**.

## Ressourcen und Wiederherstellung {#resource-use-and-recovery}

Syncthing läuft auf dem Drucker als `lava`, auf einen CPU-Kern beschränkt, mit `nice 10` und einer cgroup-Speichergrenze von `192 MiB`. ForgeU1 verwaltet die Aktualisierungen. Große Scans und Übertragungen beanspruchen weiterhin CPU, Speicherplatz und Netzwerkbandbreite.

Der Zustand liegt in `/oem/printer_data/syncthing/`, einschließlich Geräteschlüssel, Konfiguration, Datenbank und Protokollen. Beim Deaktivieren entfernt die Firmware das heruntergeladene Programm. Zustand und freigegebene Dateien bleiben erhalten. Ist Syncthing aktiviert und fehlt das Programm beim Start, versucht ForgeU1 es im Hintergrund wiederherzustellen. Downloadfehler findest du in `/run/syncthing-download.log`.

Beide USB-Wiederherstellungsverfahren setzen Syncthing auf die Standardeinstellung „deaktiviert“ zurück. `extended-recover.txt` erhält außerdem den Syncthing-Zustand und die freigegebenen Dateien. Sichere deine Daten vor der Verwendung von `full-recover.txt`.

## Sicherheit der Version {#release-security}

ForgeU1 verwendet derzeit `2.2.0`. Die in [Syncthing #11021](https://github.com/syncthing/syncthing/pull/11021) verfolgte Korrektur der Dateisystem-Sandbox fehlt in dieser Version. ForgeU1 verwendet stabile Versionen. Beschränke die Synchronisierung auf eigene Ordner und vertrauenswürdige Geräte, bis die Korrektur in einer stabilen Version enthalten ist.
