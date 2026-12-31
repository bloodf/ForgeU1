---
title: "Zmiana głowicy w trakcie druku"
---

# Zmiana głowicy w trakcie druku {#switch-print-toolhead}

`SWITCH_PRINT_EXTRUDER` ręcznie przenosi trwający druk na inną głowicę, na przykład aby dokończyć wydruk z białego PETG z drugiej szpuli białego PETG, zanim skończy się pierwsza.

```gcode
SWITCH_PRINT_EXTRUDER EXTRUDER=1
```

Wyślij polecenie z konsoli Fluidd lub Mainsail, gdy druk trwa lub jest wstrzymany. Polecenie:

1. Wstrzymuje druk, jeśli trwa. Pauza parkuje głowicę tak jak zwykła pauza.
2. Ustawia na nowej głowicy temperaturę starej i wyłącza starą.
3. Do końca wydruku przypisuje nowej głowicy wszystkie kolory drukowane przez starą.
4. Wznawia druk tak, jak fabryczne automatyczne uzupełnianie po skończeniu się filamentu: zmienia głowicę, ładuje i przeczyszcza filament, wyciera dyszę i kontynuuje.

Wykonuje te same kroki co fabryczne automatyczne uzupełnianie (`INNER_AUTO_REPLENISH_FILAMENT`), z tym że głowica jest podana, a nie wybierana według filamentu i koloru.

## Parametry {#parameters}

| Parametr | Opis |
|-----------|-------------|
| `EXTRUDER` | Głowica, na której druk ma być kontynuowany, od `0` do `3` (T1 do T4 na ekranie) |
| `FORCE` | `1` pozwala użyć głowicy z innym lub nieustawionym typem albo podtypem filamentu. Nowa głowica nadal otrzymuje temperaturę starej |

## Kiedy polecenie odmawia {#when-it-refuses}

Polecenie niczego nie zmienia i zgłasza błąd, gdy:

- żaden druk nie trwa albo druk właśnie się kończy
- trwa ładowanie lub rozładowywanie filamentu
- wskazana głowica już drukuje
- głowica ma inną średnicę lub typ dyszy
- głowica nie ma filamentu albo jej filament nie jest załadowany
- typ lub podtyp filamentu jest inny albo nieustawiony, a nie podano `FORCE=1`
- polecenie wysłano z pliku G-code zamiast z konsoli
- druk nie zatrzymuje się na pauzie, na przykład wewnątrz wykluczonego obiektu
