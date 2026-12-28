---
title: "Push-Benachrichtigungen"
---

# Push-Benachrichtigungen {#push-notifications}

Meldungen zu Druck, Fortschritt, Fehlern und Filament mit Kamerabildern über ntfy, Pushover, Gotify, Telegram, Discord, E-Mail oder einen Webhook. Du kannst Text und Bild jeder Meldung bearbeiten und eigene Meldungen hinzufügen.

<img src="screenshots/pushraker-ntfy-complete.png" width="330" alt="Meldung zum Druckabschluss in der ntfy-App mit einer Aufnahme vor dem Parken des Druckkopfs">

*Meldung nach abgeschlossenem Druck*

[pushraker](https://github.com/noon92/pushraker) ist in die Firmware eingebaut. Es sendet erst nach der Einrichtung Meldungen. Öffne dazu **Push-Benachrichtigungen** über die Links oben in [Firmware Config](firmware_config.md) (`http://<printer>/notifications/`).

<img src="screenshots/pushraker-editor.png" alt="Editor für die Meldung zum Druckstart mit Titel, Inhalt, verfügbaren Werten, Bild und Vorschau">

*Editor für Benachrichtigungsvorlagen*

<img src="screenshots/pushraker-email.png" width="600" alt="E-Mail bei zu wenig Filament mit den Spulen in der vorgesehenen Reihenfolge">

*E-Mail bei zu wenig Filament*

## Bekannte Probleme {#known-issues}

1. Fehler (bis `pushraker` 0.4.7): Ist E-Mail als einziges Benachrichtigungsziel aktiviert, speichert die Einstellungsoberfläche die Änderungen nicht.\
   Abhilfe: Aktiviere unter `Push` die Push-Benachrichtigungen. Füge einen nicht vorhandenen `ntfy`-Server wie `https://example.invalid` hinzu oder klicke auf `Use public server`. Deaktiviere anschließend die Push-Benachrichtigungen und speichere. Über ntfy werden keine Meldungen gesendet. Das wurde anhand der Protokolle geprüft.

## pushraker-Dokumentation {#pushraker-documentation}

- [Einrichtung](https://github.com/noon92/pushraker/blob/main/docs/guide.md#setup)
- [Dienst auswählen](https://github.com/noon92/pushraker/blob/main/docs/guide.md#choosing-a-service)
- [Benachrichtigungen bearbeiten](https://github.com/noon92/pushraker/blob/main/docs/guide.md#templates)
- [Eigene Benachrichtigungen](https://github.com/noon92/pushraker/blob/main/docs/guide.md#custom-notifications)
- [Fehlerbehebung](https://github.com/noon92/pushraker/blob/main/docs/guide.md#troubleshooting)
- [Vollständige Anleitung](https://github.com/noon92/pushraker/blob/main/docs/guide.md)

Fragen und Ideen gehören in den [pushraker-Kanal](https://discord.com/channels/1086575708903571536/1561488591228510308) auf dem Snapmaker-Discord.
