---
title: "Procedury rozszerzające usługi"
---

# Procedury rozszerzające usługi {#service-hooks}

Ten kontrakt określa sposób rozszerzania oprogramowania układowego przez nakładki. Zastępuje poprawki fabrycznych skryptów startowych osobnymi plikami procedur utrzymywanymi przez autorów poszczególnych funkcji.

Skrypty startowe Klippera, Moonrakera i LMD wczytują opcjonalne procedury powłoki przed wykonaniem operacji na usłudze. Stanowią one stały punkt rozszerzeń dla funkcji oprogramowania układowego i lokalnych nakładek bez potrzeby dodawania dalszych poprawek do fabrycznych skryptów startowych.

| Usługa | Katalog procedur |
| --- | --- |
| Klipper | `/etc/hooks/klipper.d/` |
| Moonraker | `/etc/hooks/moonraker.d/` |
| LMD | `/etc/hooks/lmd.d/` |

Każdy plik `*.sh` dostępny do odczytu jest wczytywany w kolejności leksykograficznej. Procedura otrzymuje operację na usłudze jako `$1`: `start`, `stop` lub `restart`. Procedury współdzielą środowisko powłoki skryptu startowego, więc mogą zmieniać eksportowane zmienne środowiskowe lub zmienne usługi przed jej uruchomieniem.

Jeśli kolejność ma znaczenie, używaj numerycznych prefiksów nazw plików. Na przykład `20-camera-selection.sh` uruchamia się po `10-firmware-imposter.sh`.

## Przykład {#example}

Utwórz `/etc/hooks/moonraker.d/10-example.sh`:

```sh
if [ "$1" = start ]; then
    export EXAMPLE_OPTION=enabled
fi
```

Procedury, które celowo zatrzymują operację, mogą używać `exit 0`. Polecenie kończy wywołujący skrypt startowy z kodem powodzenia. Nie używaj `exit` przy zwykłej konfiguracji, ponieważ blokuje uruchomienie kolejnych procedur i wykonanie fabrycznej operacji na usłudze.
