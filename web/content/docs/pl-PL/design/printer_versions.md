---
title: "Wersje drukarki"
---

# Wersje drukarki {#printer-versions}

U1 występuje z dwiema płytami głównymi. `S60klipper` odczytuje model układu głównego mikrokontrolera i wybiera konfigurację Klippera. `S99firmware-config` odczytuje ten sam model i tworzy plik znacznika, dzięki któremu funkcje mogą rozróżniać płyty.

| Znacznik | Główny mikrokontroler | Konfiguracja Klippera | Sterowniki X, Y i Z |
|---|---|---|---|
| `/var/run/printer-v1` | `stm32f103xe` | `printer.cfg` | TMC2240 (X, Y), TMC2209 (Z) |
| `/var/run/printer-v2` | `gd32h757` | `printer_v2.cfg` | `mclib` |

Modelem układu jest wartość wypisana przez `/home/lava/bin/systemUpgrade.sh show-model mcu0`. Może się różnić od nazwy pliku oprogramowania układowego. Fabryczny plik dla `printer-v1` to `at32f403a.bin`, ale zgłasza `stm32f103xe`.

## Inne modele {#other-models}

Dla pozostałych modeli system nie tworzy znacznika i zapisuje ostrzeżenie z nazwą modelu. `S60klipper` nadal uruchamia na nich Klippera z `printer.cfg`. Aby obsłużyć nową płytę główną, dodaj jej model do `detect_printer_version` w `S99firmware-config` i do powyższej tabeli.

## Kiedy powstają znaczniki {#when-the-flags-exist}

- `S99firmware-config` tworzy jeden z nich przy każdym uruchomieniu, zanim wystartuje interfejs internetowy. Znaczniki znikają po ponownym uruchomieniu urządzenia.
- Jeśli modelu nie da się odczytać, np. dlatego, że Klipper jest zatrzymany, a mikrokontroler wyłączony, skrypt ponawia próbę przez około 5 sekund.
  Skrypt nie ponawia próby dla nierozpoznanego modelu.
- Jeśli skrypt nie potrafi rozpoznać płyty głównej, zapisuje ostrzeżenie i zachowuje znacznik z wcześniejszego uruchomienia, o ile istnieje.
- Bez znacznika funkcje przeznaczone dla jednej wersji pozostają ukryte.
- Klipper uruchamia się przed utworzeniem znaczników, więc nie używaj ich w procedurach `klipper.d`.

## Oznaczanie funkcji {#marking-a-feature}

Ustaw `if` w funkcji `firmware-config`, aby wyświetlać ją tylko dla jednej wersji:

```yaml
if: test -e /var/run/printer-v1
```

Używaj `printer-v2` dla funkcji płyty głównej `gd32h757`. Zawsze sprawdzaj obecność wymaganego znacznika. Nie sprawdzaj braku drugiego. Łącz go z innymi warunkami na liście albo za pomocą `any`/`all` (zobacz [funkcje Firmware Config](../development.md#firmware-config-functions)).

`if` tylko ukrywa ustawienie. Nie usuwa plików utworzonych wcześniej przez to ustawienie.

## Zmiana konfiguracji Klippera {#changing-the-klipper-config}

Poprawki `printer.cfg` nie stosują się do `printer_v2.cfg`. Zmień oba pliki i używaj wyprowadzeń zapisanych w każdym z plików fabrycznych. Obie płyty wczytują pliki z `extended/klipper/`. Mogą one używać tylko sekcji wspólnych dla obu wersji, chyba że ustawienie, które je tworzy, jest ograniczone do jednej wersji.
