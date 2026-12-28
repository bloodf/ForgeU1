---
title: "Podajniki filamentu"
---

# Podajniki filamentu {#filament-feeders}

Wybiera konfigurację podajników filamentu używaną przez U1. Główna różnica między konfiguracjami to **długość wstępnego podawania**, czyli odległość, na jaką podajniki popychają filament w stronę głowicy po włożeniu. Fabryczne 950 mm odpowiada wbudowanym podajnikom U1. Jeśli podajniki znajdują się dalej od głowicy, wstępne podawanie musi być dłuższe, aby filament do niej dotarł.

Aby obsłużyć dłuższe ścieżki, górny limit `preload_length` w `klippy/extras/filament_feed.py` podniesiono z 1500 mm do 2500 mm. Limit obowiązuje zawsze. Fabryczna wartość domyślna 950 mm pozostaje bez zmian, więc wyższy limit ma znaczenie dopiero po ustawieniu większej wartości.

## Konfiguracja {#configuration}

Wybierz konfigurację podajników w panelu Konfiguracja oprogramowania układowego w sekcji **Komponenty Snapmaker → Podajniki filamentu**:

| Opcja | Długość wstępnego podawania | Zastosowanie |
|---|---|---|
| Domyślna | 950 mm (fabryczna) | Fabryczne rozmieszczenie podajników U1 |
| BIQU PopStation mini | 2000 mm | Podajniki zamontowane w [BIQU PopStation mini](#biqu-popstation-mini) |

Wybranie opcji innej niż **Domyślna** tworzy dowiązanie pliku konfiguracyjnego w `extended/klipper/`, który nadpisuje `preload_length` dla `[filament_feed left]` i `[filament_feed right]`, a następnie uruchamia ponownie Klippera. `printer.cfg` pozostaje bez zmian. Po powrocie do wersji oprogramowania bez tej funkcji dowiązanie zostanie automatycznie usunięte przy kolejnym uruchomieniu.

> **Wybieraj opcję inną niż domyślna tylko z odpowiednim sprzętem.**
> Przy fabrycznym rozmieszczeniu podajników zbyt długie wstępne podawanie może mocno wepchnąć filament
> do głowicy.

## BIQU PopStation mini {#biqu-popstation-mini}

[BIQU PopStation mini](https://neo.bttwiki.com/en/docs/more-series/pop-module/popstation-mini/) to stacja do przechowywania i podawania filamentu umieszczana pod U1. Podajniki U1 przenosi się do szuflady stacji.

Instrukcja BIQU wymaga połączenia przez SSH, wykonania `touch /oem/.debug`, zwiększenia limitu w `filament_feed.py` do 2500 i ustawienia `preload_length: 2000` w `printer.cfg`. Fabryczne aktualizacje oprogramowania nadpisują te zmiany. W ForgeU1 pomiń te kroki i wybierz **Komponenty Snapmaker → Podajniki filamentu → BIQU PopStation mini**.

## Własna długość wstępnego podawania {#custom-preload-length}

Jeśli żadna opcja nie pasuje do ścieżki filamentu, pozostaw **Podajniki filamentu** na opcji **Domyślna** i utwórz własny plik w `extended/klipper/` przez Fluidd lub Mainsail (zobacz [Własne pliki konfiguracyjne Klippera](klipper_includes.md)):

```cfg
[filament_feed left]
preload_length: 2000

[filament_feed right]
preload_length: 2000
```

Dozwolone są wartości od 600 do 2500. Po zapisaniu uruchom ponownie Klippera.

## Diagnostyka {#troubleshooting}

**Filament zatrzymuje się przed głowicą:** sprawdź, czy opcja **Podajniki filamentu** odpowiada sprzętowi. Jeśli używasz własnego pliku, sprawdź, czy znajduje się w `extended/klipper/` i ma rozszerzenie `.cfg`.

**Klipper nie uruchamia się i zgłasza `preload_length`:** wartość jest spoza zakresu 600–2500 mm.
