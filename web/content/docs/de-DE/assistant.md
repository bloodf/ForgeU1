---
title: "KI fragen"
---

# KI fragen {#ask-ai}

„KI fragen“ ist ein experimenteller Bereich zur Fehlerbehebung für den Snapmaker U1. Er zeigt eine Momentaufnahme des Druckerstatus mit reinem Lesezugriff und kurze Anleitungen aus der ForgeU1-Dokumentation. Diese Anleitungen funktionieren ohne Internetzugriff und ohne Browsermodell.

## Bereich aktivieren {#enable-the-panel}

1. Öffne **Firmware Config → Einstellungen → Integrationen**.
2. Aktiviere **KI fragen (experimentell)**, während der Drucker inaktiv ist.
3. Lade Fluidd, Mainsail oder Firmware Config neu und öffne **KI fragen**.

Die Einstellung ist standardmäßig aus. Deaktiviere sie und lade offene Drucker-Tabs neu, um den Bereich zu entfernen.

## Lokale Hilfe suchen {#find-local-guidance}

Stelle eine Frage zu einem pausierten Druck, einem Druckkopffehler, dem Kamerastream, der ersten Schicht oder einem RFID-Tag. Wähle **Lokale Hilfe suchen**, um den Drucker im aktuellen Tab zu prüfen. Lässt du die Frage leer, erscheint die Momentaufnahme. Bei einem pausierten oder fehlgeschlagenen Druck kann eine passende Anleitung erscheinen.

Die Momentaufnahme enthält den Druckstatus, den aktiven Druckkopf sowie die Ist- und Solltemperaturen der Heizungen. Ein Istwert unter dem Sollwert kann beim Aufheizen normal sein. Vergleiche ihn mit dem laufenden Temperaturverlauf in der Übersicht. Notiere bei Fehlern den vollständigen Code auf dem Druckerbildschirm.

Die Hilfe erkennt Stichwörter in der Sprache des Bedienfelds und auf Englisch. Im Zustand `standby` meldet Klipper keinen aktiven Druck. Eine Kalibrierung kann noch laufen.

Wenn die Web-Authentifizierung aktiv ist, melde dich vor der Nutzung an. Können Moonraker oder Klipper keinen Status melden, bleiben die lokalen Anleitungen verfügbar, sobald der Bereich geladen ist.

## Browsermodell fragen {#ask-the-browser-model}

**Lokale KI fragen** übergibt die Frage, die gefilterte Momentaufnahme und eine passende lokale Anleitung an die eingebaute Browser-API `LanguageModel`. Jeder Klick erlaubt eine Anfrage. Der Browser muss die API auf einer sicheren Seite anbieten und das Modell bereits bereitstellen. Die lokale Hilfe funktioniert auch über unverschlüsseltes HTTP an der LAN-Adresse des Druckers.

Der Assistent startet keine Downloads. Wenn im Browser kein Modell installiert ist, der Browser die Anfrage ablehnt oder das Modell nach 20 Sekunden noch nicht geantwortet hat, nutze die lokale Hilfe. Modellantworten können Fehler enthalten. Vergleiche sie mit der Druckeranzeige und der verlinkten ForgeU1-Anleitung.

## Daten und Ressourcen {#data-and-resource-use}

Fragen sind auf 480 Zeichen begrenzt. Pro Anfrage liest der Assistent den Status über eine einzelne fest vorgegebene Moonraker-Abfrage. Unbekannte Felder verwirft er, darunter Dateinamen, Protokolle und Freitext-Statusmeldungen. Lass Passwörter und andere vertrauliche Angaben aus Fragen weg.

Der Drucker liefert statische Dateien aus und leitet die Statusabfrage über seinen vorhandenen Webserver weiter. Die Suche nach Anleitungen und die Modellausführung laufen im Browser. Der Assistent hat kein Anbieterkonto, keinen API-Schlüssel und keine Cloud-Verbindung. Er speichert keinen Gesprächsverlauf und leert den Bereich beim Schließen. Er kann keine Druckerbefehle senden oder Einstellungen ändern.

Der Speicherbedarf des Browsermodells hängt von deinem Gerät und Browser ab. Der Speicherbedarf auf dem Drucker bei gleichzeitigem Betrieb anderer optionaler Komponenten wurde noch nicht gemessen.
