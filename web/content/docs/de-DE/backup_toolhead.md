---
title: "Reserve-Druckkopf"
---

# Reserve-Druckkopf {#backup-toolhead}

Setzt einen Druck auf einem anderen Druckkopf fort, wenn eine Spule klemmt oder leer ist.

Die Originalfirmware wechselt nur dann selbst, wenn eine Spule leer ist, und nur zu passendem Filament. Wenn sich eine Spule verheddert, pausiert sie und wartet. Diese Funktion deckt auch die verhedderte Spule ab und lässt dich eine Reserve in einer anderen Farbe oder Marke wählen.

Sie ist standardmäßig deaktiviert.

## Einrichtung {#setup}

1. Aktiviere auf dem Touchscreen **Auto-Refill** und **Air Printing Detection**
2. Lade eine Reservespule und lege ihr Filament auf dem Touchscreen fest
3. Öffne in Firmware Config **Snapmaker Components → Backup Toolhead** und wähle einen Modus

![Backup Toolhead in den Einstellungen von Firmware Config](images/backup_toolhead_setting.png)

| Modus | Funktion |
|---|---|
| Disabled | Verhalten der Originalfirmware |
| Automatic | Wechselt zu einem Druckkopf mit gleicher Marke, gleichem Typ und Untertyp. Die gleiche Farbe wird bevorzugt. Eine andere Farbe wird nur verwendet, wenn die Auto-Refill-Einstellung der Originalfirmware dies erlaubt |
| Touchscreen | Wie oben, und fragt auf dem Touchscreen nach einer Reserve, wenn es keine identische Spule gibt |

## Auswahl auf dem Touchscreen {#choosing-on-the-touchscreen}

Die Zahl im Kreis ist die Nummer des Druckkopfs, die Farbe ist das darin geladene Filament. Der Text erscheint in der auf dem Touchscreen gewählten Sprache.

![Zwei Druckköpfe drucken, für jeden ist eine Reserve ausgewählt](images/backup_toolhead_start.png)

- **Wenn ein Druck startet**, zeigt jede Zeile einen druckenden Druckkopf und die Köpfe, die für ihn übernehmen können. Ist bereits einer markiert, übernimmt er ohne Antippen: Das Auto-Refill der Originalfirmware würde ihn wählen. Tippe, um ihn zu bestätigen oder einen anderen zu wählen. Der Druck wartet nicht auf die Antwort, und die Frage schließt sich nach einer Minute. Für einen Druckkopf, für den eine identische Spule als Reserve geladen ist, wird nicht gefragt
- **Wenn du einen Druck pausierst**, werden die anderen Druckköpfe 20 Sekunden lang angeboten. Tippe einen an, um mit ihm fortzufahren, oder warte, damit der Druck pausiert bleibt. Der neue Druckkopf übernimmt auch die Reserve, die du beim Start gewählt hast

  ![Der Druck ist pausiert, Weiß in Druckkopf 2 ist ausgewählt](images/backup_toolhead_pause.png)

- **Wenn eine Spule stoppt und keine Reserve bekannt ist**, wird der Druck pausiert und die Frage bleibt 10 Minuten offen
- **Während eines Wechsels** zeigt der Bildschirm, welcher Druckkopf übernimmt. Tippe, um die Anzeige zu schließen

  ![Druckkopf 2 gestoppt, Wechsel zu Druckkopf 4](images/backup_toolhead_switch.png)

Die Reserve benötigt denselben Filamenttyp (zum Beispiel PLA und PLA) und dieselbe Düse. Die Auswahl gilt nur für den aktuellen Druck.

Die originale Touchscreen-Oberfläche wird angehalten, solange die Frage angezeigt wird, und läuft danach weiter. Ihre Dateien werden nicht geändert. Mit [HelixScreen](helixscreen.md) ist die Frage nicht verfügbar; dort arbeitet die Funktion wie im automatischen Modus.

## Gut zu wissen {#good-to-know}

> Die Druckköpfe setzen sich nach der Pause von selbst in Bewegung. Halte die Hände aus dem Drucker.

- Eine verhedderte Spule kann eine Spur auf dem Druck hinterlassen. Der Drucker bemerkt sie nach etwa 6 mm Filament, daher können die letzten Linien vor dem Wechsel dünn sein oder eine Lücke haben
- Ein Druckkopf, der gestoppt hat, wird im selben Druck nicht erneut als Reserve verwendet
- Die Meldung zum verhedderten Filament kann auf dem Touchscreen bleiben, während der Druck weiterläuft

## Mit `SWITCH_PRINT_EXTRUDER` {#with-switch_print_extruder}

[`SWITCH_PRINT_EXTRUDER`](switch_print_extruder.md) verlegt einen Druck von der Konsole aus auf einen anderen Druckkopf. Beides kann zusammen verwendet werden:

- Die vom Befehl ausgelöste Pause öffnet die Frage auf dem Touchscreen nicht
- Wird der Befehl gesendet, während eine Frage offen ist, wechselt ein Antippen den Druckkopf nicht mehr, sobald der Befehl begonnen hat
- Eine beim Start gewählte Reserve bleibt beim alten Druckkopf. Stoppt der neue, wird ein passender Druckkopf verwendet, oder du wirst im Touchscreen-Modus gefragt
- Backup Toolhead bietet nur denselben Filamenttyp an. Um mit einem anderen Typ fortzufahren, verwende den Befehl mit `FORCE=1`

## Funktion prüfen {#checking-that-it-works}

Das Protokoll liegt in `/var/run/backup-toolhead.log`. Über SSH behandelt dieser Befehl den druckenden Druckkopf als verheddert, ohne eine Spule zu berühren:

```bash
/etc/init.d/S99backup-toolhead test
```

Der Drucker pausiert, wechselt zur Reserve und druckt weiter.
