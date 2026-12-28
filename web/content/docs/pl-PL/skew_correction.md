---
title: "Korekcja przekoszenia"
---

# Korekcja przekoszenia {#skew-correction}

Wersja Klippera dla U1 zawiera moduł `skew_correction` (`klippy/extras/skew_correction.py` w [Snapmaker/u1-klipper](https://github.com/Snapmaker/u1-klipper)). W rozszerzonym oprogramowaniu układowym można go włączyć z `extended/klipper/` i wczytywać korekcję przed każdym wydrukiem za pomocą [makra zdarzenia druku](klipper_hooks.md).

## Pomiar {#measure}

Utwórz `extended/klipper/skew_correction.cfg` zawierający tylko ten wiersz i uruchom ponownie Klippera:

```cfg
[skew_correction]
```

Spowoduje to wczytanie modułu bez korekcji i udostępni polecenia korekcji przekoszenia. Wydrukuj kwadrat kalibracyjny i zmierz suwmiarką przekątne `AC` i `BD` oraz bok `AD`, zgodnie z [instrukcją korekcji przekoszenia](https://www.klipper3d.org/Skew_Correction.html) Klippera. Następnie wpisz w konsoli poniższe polecenie z własnymi wymiarami w mm:

```
CALC_MEASURED_SKEW AC=141.6 BD=141.1 AD=100.0
```

Polecenie wypisuje przekoszenie w radianach i stopniach, nie zmieniając ustawień.

## Konfiguracja {#configure}

Dodaj w tym samym pliku profil z wartością w radianach w `xy_skew` oraz makra zdarzeń:

```cfg
[skew_correction]

[skew_correction u1]
xy_skew: 0.003537
xz_skew: 0
yz_skew: 0

[gcode_macro _PRINT_START_SKEW]
gcode:
    SKEW_PROFILE LOAD=u1

[gcode_macro _PRINT_END_SKEW]
gcode:
    SET_SKEW CLEAR=1

[gcode_macro _CANCEL_PRINT_SKEW]
gcode:
    SET_SKEW CLEAR=1
```

Uruchom ponownie Klippera. Korekcja obowiązuje od końca `PRINT_START` do początku `PRINT_END` lub `CANCEL_PRINT`. W trakcie druku możesz ją sprawdzić poleceniem `GET_CURRENT_SKEW`.

## Uwagi {#notes}

- W makrze zdarzenia użyj `SKEW_PROFILE LOAD` zamiast `SET_SKEW XY=...`. W module U1 polecenie `SET_SKEW XY=...` nie resetuje pozycji `gcode_move`, więc następny ruch bez podania obu osi `X` i `Y` może przesunąć głowicę w osi X. Polecenia `SKEW_PROFILE LOAD` i `SET_SKEW CLEAR=1` resetują tę pozycję
- Podczas zmiany głowicy w `extruder.py` głowicę przesuwa polecenie `toolhead.manual_move`, które omija przekształcenia `gcode_move`. Te ruchy nie są korygowane
- Przy błędzie druku `[virtual_sdcard]` uruchamia `CANCEL_PRINT` (`on_error_gcode` w `fluidd.cfg`), dzięki czemu makro anulowania usuwa korekcję. Wstrzymanie druku pozostawia korekcję aktywną
- Aby powtórzyć pomiar, usuń makro `_PRINT_START_SKEW`, uruchom ponownie Klippera i wydrukuj kwadrat

## Zobacz także {#see-also}

- [Własne pliki konfiguracyjne Klippera i Moonrakera](klipper_includes.md)
- [Reakcje na zdarzenia druku w Klipperze](klipper_hooks.md)
