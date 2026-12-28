---
title: "Reakcje na zdarzenia druku w Klipperze"
---

# Reakcje na zdarzenia druku w Klipperze {#klipper-print-hooks}

ForgeU1 modyfikuje `fluidd.cfg`, aby dodać obsługę funkcji wywoływanych przy `PRINT_START`, `PRINT_END` i `CANCEL_PRINT`. Funkcje i własne makra mogą reagować na zdarzenia druku bez modyfikowania fabrycznych makr.

## Zasada działania {#how-it-works}

Na końcu `PRINT_START`, a także w `PRINT_END` i `CANCEL_PRINT`, zmodyfikowane makro wywołuje `RUN_PRINT_HOOKS` (udostępnione przez `klippy/extras/print_hooks.py`), gdy wczytano `print_hooks`. Każde pasujące `gcode_macro` działa osobno. Jeśli wystąpi błąd, zostanie zapisany w dzienniku i wyświetlony w konsoli, a kolejne makra, `TURN_OFF_HEATERS` i `CANCEL_PRINT_BASE` będą mogły działać dalej.

| Zdarzenie | Prefiks makra | Moment wywołania |
|---|---|---|
| `PRINT_START` | `_PRINT_START_` | **po** oryginale |
| `PRINT_END` | `_PRINT_END_` | **przed** oryginałem |
| `CANCEL_PRINT` | `_CANCEL_PRINT_` | **po** `CANCEL_PRINT_BASE`, `M400` i `TURN_OFF_HEATERS` |

`_PRINT_END_` uruchamia się przed zaparkowaniem i wyłączeniem grzałek, aby makra porządkowe zdążyły się wykonać. `_CANCEL_PRINT_` uruchamia się po `CANCEL_PRINT_BASE`, `M400` i `TURN_OFF_HEATERS`, więc grzałki są już wyłączone podczas wykonywania makr anulowania.

Funkcję można włączyć i wyłączyć w panelu Konfiguracja oprogramowania układowego w sekcji **Modyfikacje → Reakcje na zdarzenia druku Klippera** (`[print_hooks] enabled` w `extended/klipper/01_print_hooks.cfg`).

## Rejestrowanie makra zdarzenia {#registering-a-hook}

Utwórz `gcode_macro` z odpowiednim prefiksem w dowolnym pliku `.cfg` wczytywanym przez Klippera. Zalecane miejsce to `extended/klipper/`.

```cfg
[gcode_macro _PRINT_START_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print started"

[gcode_macro _PRINT_END_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print ended"

[gcode_macro _CANCEL_PRINT_MY_FEATURE]
gcode:
    RESPOND TYPE=echo MSG="my feature: print cancelled"
```

Nie trzeba modyfikować istniejących makr. Klipper odnajduje makra zdarzeń w aktywnej konfiguracji podczas pracy.

## Kolejność wykonywania makr zdarzeń {#hook-ordering}

Makra zdarzeń są znajdowane przez `printer.lookup_objects('gcode_macro')` i wykonywane w kolejności alfabetycznej według nazw. Jeśli kolejność ma znaczenie, użyj liczbowego prefiksu w nazwie makra (np. `_PRINT_END_10_SPOOLMAN` lub `_PRINT_END_20_NOTIFY`).

## Przekazywanie parametrów {#passing-parameters}

Makra zdarzeń nie otrzymują parametrów. Jeśli makro potrzebuje wartości ze slicera (np. temperatury stołu), odczytaj ją z `printer.configfile.settings` lub ze współdzielonej zmiennej `gcode_macro`.

## Przykład oświetlenia komory {#example-cavity-led}

Włącz oświetlenie komory na początku druku i wyłącz je po zakończeniu lub anulowaniu.

```cfg
[gcode_macro _PRINT_START_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=1.0

[gcode_macro _PRINT_END_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0

[gcode_macro _CANCEL_PRINT_CAVITY_LED]
gcode:
    SET_LED LED=cavity_led WHITE=0
```
