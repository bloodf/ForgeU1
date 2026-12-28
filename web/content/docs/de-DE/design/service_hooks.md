---
title: "Dienst-Hooks"
---

# Dienst-Hooks {#service-hooks}

Dieser Schnittstellenvertrag regelt Erweiterungen durch Firmware-Overlays. Funktionen erhalten eigene Hook-Dateien und müssen dafür die werkseitigen Init-Skripte der Dienste nicht patchen.

Die Init-Skripte von Klipper, Moonraker und LMD laden vor einer Dienstaktion optionale Shell-Hooks. So können Firmware-Funktionen und lokale Overlays die Dienste über einen festen Einstiegspunkt erweitern, ohne die werkseitigen Init-Skripte weiter zu patchen.

| Dienst | Hook-Verzeichnis |
| --- | --- |
| Klipper | `/etc/hooks/klipper.d/` |
| Moonraker | `/etc/hooks/moonraker.d/` |
| LMD | `/etc/hooks/lmd.d/` |

Jede lesbare Datei `*.sh` wird in lexikografischer Reihenfolge in die aktuelle Shell eingelesen. Der Hook erhält die Dienstaktion als `$1`: `start`, `stop` oder `restart`. Hooks verwenden dieselbe Shell-Umgebung wie das Init-Skript und können daher exportierte Umgebungsvariablen oder Dienstvariablen ändern, bevor der Dienst startet.

Verwende numerische Dateinamenpräfixe, wenn die Reihenfolge wichtig ist. Beispielsweise läuft `20-camera-selection.sh` nach `10-firmware-imposter.sh`.

## Beispiel {#example}

Erstelle `/etc/hooks/moonraker.d/10-example.sh`:

```sh
if [ "$1" = start ]; then
    export EXAMPLE_OPTION=enabled
fi
```

Hooks, die eine Aktion gezielt verhindern müssen, können `exit 0` verwenden. Das aufrufende Init-Skript endet damit erfolgreich. Verwende `exit` nicht für die normale Einrichtung, weil dadurch spätere Hooks und die werkseitige Dienstaktion ausfallen.
