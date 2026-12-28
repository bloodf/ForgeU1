---
title: "Tłumaczenia ekranu dotykowego"
---

# Tłumaczenia ekranu dotykowego {#touchscreen-translations}

Wybierz wbudowane tłumaczenie lub prześlij własne teksty ekranu dotykowego i komunikaty błędów. Domyślnie drukarka używa fabrycznych języków.

| Opcja | Język |
|---|---|
| `stock` | Języki fabrycznego oprogramowania (domyślnie) |
| `pl-PL` | Polski |
| `it-IT` | Italiano (włoski) |
| `pt-PT` | Português (portugalski, Portugalia) |

## Wybór języka {#selecting-a-language}

1. Otwórz [U1 Studio](firmware_config.md).
2. W sekcji Komponenty Snapmaker wybierz język w opcji **Język ekranu dotykowego**.
   Interfejs dotykowy uruchomi się ponownie.
3. Wybierz English na ekranie dotykowym. Ekran wyświetli wybrany język.

Możesz też ustawić język ręcznie przez [SSH](ssh_access.md) w `extended/extended2.cfg` i uruchomić drukarkę ponownie:

```ini
[components]
gui_language: pl-PL
```

## Przesyłanie języka {#uploading-a-language}

1. Zacznij od fabrycznych plików angielskich z `/home/lava/resource/locales/en-GB.json`
   i `/home/lava/resource/text/exception_en-GB.json`. Wybierz **Używaj fabrycznych języków** przed skopiowaniem plików, aby pobrać oryginalny angielski tekst.
2. Nazwij pliki `<code>.json` i `exception_<code>.json`, używając tego samego
   oznaczenia języka w obu. Przykłady to `cs-CZ` i `sr-Latn-RS`. Nie można nadpisać angielskiego (`en-GB`) ani wbudowanych tłumaczeń. W pliku ekranu dotykowego ustaw `language_name` na nazwę wyświetlaną w U1 Studio.
3. Otwórz **Pliki językowe ekranu dotykowego** w ustawieniach U1 Studio. Wybierz oba
   pliki, kliknij **Prześlij pliki językowe**, a następnie **Włącz** zapisany język. Interfejs dotykowy uruchomi się ponownie. Wybierz English na ekranie dotykowym.

Użyj JSON w UTF-8 z unikatowymi kluczami, fabrycznymi typami wartości i taką samą liczbą symboli zastępczych `#` i `%` w każdym ciągu. Każdy plik może mieć do 256 KiB. Uzupełnij co najmniej połowę fabrycznych wpisów tekstowych w każdym pliku. Brakujące wpisy używają bieżącego fabrycznego tekstu angielskiego. Możesz przechować do 32 przesłanych języków.

Przed zastąpieniem aktywnego tłumaczenia wybierz inny język lub **Używaj fabrycznych języków**. Usunięcie aktywnego tłumaczenia najpierw przełącza ekran na języki fabryczne. Opcja **Chroń aktywny wydruk** blokuje zmiany i usuwanie języków podczas wydruku oraz wstrzymania.

Jeśli nie możesz otworzyć U1 Studio, wykonaj procedurę USB `extended-recover.txt` lub `full-recover.txt` z [instrukcji instalacji](install.md). Odzyskiwanie przywraca fabryczny wybór języka. Przesłane pliki pozostają na dysku i można je wybrać później.

## Ograniczenia {#limits}

- Wybrane tłumaczenie zastępuje tylko język angielski. Pozostałe fabryczne języki
  pozostają bez zmian, więc wybierz English na ekranie dotykowym, aby zobaczyć tłumaczenie.
- Tłumaczenie obejmuje tylko fabryczny interfejs Snapmaker. Nie obejmuje
  [HelixScreen](helixscreen.md), interfejsów WWW ani innych aplikacji. Przy wybranym interfejsie HelixScreen ustawienie nie wprowadza zmian.
- [Powiadomienia push](notifications.md) pobierają komunikaty błędów z tego samego
  pliku angielskiego, więc również są wysyłane w wybranym języku.
- Większość przesłanych języków korzysta z fabrycznych czcionek Roboto. Oznaczenia `ar-SA` i `ro-RO` używają
  wbudowanych czcionek dla arabskiego i rumuńskiego. Tekst zawierający inne nieobsługiwane znaki może być wyświetlany nieprawidłowo.

## Dodawanie języka {#adding-a-language}

Tłumaczenia można zgłaszać w pull requestach. Zasadę działania funkcji oraz sposób dodawania i aktualizowania języków opisuje [README nakładki](https://github.com/bloodf/ForgeU1/blob/develop/overlays/firmware-extended/43-feature-gui-i18n/README.md).

## Autorzy {#credits}

Mechanizm i polskie tłumaczenie przygotował xtronets ([#919](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/919)). Tłumaczenia włoskie i portugalskie przygotował u1lab ([#931](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/931)). Przesyłanie języków i dodatkowe czcionki oparto na zmianie [#1032](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/1032) z projektu nadrzędnego.
