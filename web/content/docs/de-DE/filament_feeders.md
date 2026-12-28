---
title: "Filamentzuführungen"
---

# Filamentzuführungen {#filament-feeders}

Hier wählst du die Anordnung des Filamentvorschubs am U1. Die Varianten unterscheiden sich vor allem in der **Vorladelänge**. Sie gibt an, wie weit die Feeder das Filament beim Einführen zum Druckkopf schieben. Die werkseitigen 950 mm passen zu den eingebauten Feedern des U1. Sitzen die Feeder weiter vom Druckkopf entfernt, muss die Vorladelänge größer sein. Sonst erreicht das Filament den Druckkopf nicht.

Für längere Wege steigt die Obergrenze von `preload_length` in `klippy/extras/filament_feed.py` von 1500 mm auf 2500 mm. Die höhere Grenze gilt immer. Der Standardwert bleibt bei 950 mm und ändert sich erst, wenn du einen längeren Wert einstellst.

## Konfiguration {#configuration}

Wähle die Feeder-Anordnung in der Weboberfläche von Firmware Config unter **Snapmaker-Komponenten → Filamentvorschub**:

| Option | Vorladelänge | Verwendung |
|---|---|---|
| Standard | 950 mm (werkseitig) | Eingebaute Feeder an ihrer Position am U1 |
| BIQU PopStation mini | 2000 mm | Feeder in einer [BIQU PopStation mini](#biqu-popstation-mini) |

Wählst du eine andere Option als **Standard**, verknüpft die Firmware eine Konfigurationsdatei in `extended/klipper/`. Sie überschreibt `preload_length` für `[filament_feed left]` und `[filament_feed right]` und startet danach Klipper neu. `printer.cfg` bleibt unverändert. Bei einem Downgrade auf Firmware ohne diese Funktion entfernt sie beim nächsten Start automatisch die Verknüpfung.

> **Wähle eine andere Option als „Standard“ nur, wenn du die passende Hardware eingebaut hast.**
> Bei werkseitig montierten Feedern kann eine größere Vorladelänge das Filament mit zu viel Kraft
> in den Druckkopf schieben.

## BIQU PopStation mini {#biqu-popstation-mini}

Die [BIQU PopStation mini](https://neo.bttwiki.com/en/docs/more-series/pop-module/popstation-mini/) ist eine Station zur Filamentlagerung und -zufuhr unter dem U1. Die Feeder des U1 werden in die Schublade der Station versetzt.

Laut BIQU-Anleitung meldest du dich per SSH an, führst `touch /oem/.debug` aus, erhöhst die Grenze in `filament_feed.py` auf 2500 und setzt `preload_length: 2000` in `printer.cfg`. Updates der Originalfirmware überschreiben diese Änderungen. Mit ForgeU1 genügt es, **Snapmaker-Komponenten → Filamentvorschub → BIQU PopStation mini** zu wählen.

## Eigene Vorladelänge {#custom-preload-length}

Passt keine Option zu deinem Filamentweg, lass **Filamentvorschub** auf **Standard** und lege über Fluidd oder Mainsail eine eigene Datei in `extended/klipper/` an. Siehe [Eigene Includes für Klipper](klipper_includes.md):

```cfg
[filament_feed left]
preload_length: 2000

[filament_feed right]
preload_length: 2000
```

Gültig sind Werte von 600 bis 2500. Starte Klipper nach dem Speichern neu.

## Fehlerbehebung {#troubleshooting}

**Das Filament erreicht den Druckkopf nicht:** Prüfe, ob die Einstellung **Filamentvorschub** zu deiner Hardware passt. Verwendest du eine eigene Datei, muss sie in `extended/klipper/` liegen und auf `.cfg` enden.

**Klipper startet mit einem `preload_length`-Fehler nicht:** Der Wert liegt außerhalb von 600–2500 mm.
