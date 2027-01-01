---
title: "Głowica zapasowa"
---

# Głowica zapasowa {#backup-toolhead}

Kontynuuje druk inną głowicą, gdy szpula się zablokuje lub skończy.

Oprogramowanie fabryczne samo przełącza tylko wtedy, gdy szpula się skończy, i tylko na pasujący filament. Gdy szpula się splącze, wstrzymuje druk i czeka. Ta funkcja obejmuje także splątaną szpulę i pozwala wybrać zapas w innym kolorze lub innej marki.

Domyślnie jest wyłączona.

## Konfiguracja {#setup}

1. Na ekranie dotykowym włącz **Auto-Refill** i **Air Printing Detection**
2. Załaduj zapasową szpulę i ustaw jej filament na ekranie dotykowym
3. W Firmware Config otwórz **Snapmaker Components → Backup Toolhead** i wybierz tryb

![Backup Toolhead w ustawieniach Firmware Config](images/backup_toolhead_setting.png)

| Tryb | Działanie |
|---|---|
| Disabled | Zachowanie fabryczne |
| Automatic | Przełącza na głowicę z tą samą marką, typem i podtypem. Preferowany jest ten sam kolor. Inny kolor jest używany tylko wtedy, gdy pozwala na to fabryczne ustawienie automatycznego uzupełniania |
| Touchscreen | Jak wyżej, a gdy nie ma identycznej szpuli, pyta o zapas na ekranie dotykowym |

## Wybór na ekranie dotykowym {#choosing-on-the-touchscreen}

Liczba w kółku to numer głowicy, a kolor to załadowany w niej filament. Tekst jest w języku wybranym na ekranie dotykowym.

![Drukują dwie głowice, dla każdej wybrano zapas](images/backup_toolhead_start.png)

- **Na początku druku** każdy wiersz pokazuje drukującą głowicę i te, które mogą ją zastąpić. Jeśli któraś jest już zaznaczona, przejmie druk bez dotykania: wybrałoby ją fabryczne automatyczne uzupełnianie. Dotknij, aby ją potwierdzić lub wybrać inną. Druk nie czeka na odpowiedź, a pytanie zamyka się po minucie. Nie jest zadawane dla głowicy, która ma załadowaną identyczną szpulę jako zapas
- **Gdy wstrzymasz druk**, przez 20 sekund oferowane są pozostałe głowice. Dotknij jednej, aby z nią kontynuować, albo poczekaj, aby druk pozostał wstrzymany. Nowa głowica przejmuje też zapas wybrany na początku

  ![Druk jest wstrzymany, wybrano biały w głowicy 2](images/backup_toolhead_pause.png)

- **Gdy szpula się zatrzyma i nie jest znany żaden zapas**, druk zostaje wstrzymany, a pytanie pozostaje otwarte przez 10 minut
- **Podczas przełączania** ekran pokazuje, która głowica przejmuje druk. Dotknij, aby zamknąć

  ![Głowica 2 zatrzymała się, przełączanie na głowicę 4](images/backup_toolhead_switch.png)

Zapas wymaga tego samego typu filamentu (na przykład PLA i PLA) i tej samej dyszy. Wybór dotyczy tylko bieżącego druku.

Fabryczny interfejs ekranu dotykowego jest zatrzymany, gdy wyświetlane jest pytanie, a potem działa dalej. Jego pliki nie są zmieniane. Pytanie nie jest dostępne w [HelixScreen](helixscreen.md); tam funkcja działa jak w trybie automatycznym.

## Warto wiedzieć {#good-to-know}

> Po pauzie głowice same zaczynają się poruszać. Trzymaj ręce z dala od wnętrza drukarki.

- Splątana szpula może zostawić ślad na wydruku. Drukarka zauważa to po około 6 mm filamentu, więc ostatnie linie przed przełączeniem mogą być cienkie lub mieć przerwę
- Głowica, która się zatrzymała, nie jest ponownie używana jako zapas w tym samym druku
- Komunikat o splątaniu może pozostać na ekranie dotykowym, gdy druk trwa dalej

## Z `SWITCH_PRINT_EXTRUDER` {#with-switch_print_extruder}

[`SWITCH_PRINT_EXTRUDER`](switch_print_extruder.md) przenosi druk na inną głowicę z konsoli. Obu można używać razem:

- Pauza wywołana poleceniem nie otwiera pytania na ekranie dotykowym
- Jeśli polecenie zostanie wysłane, gdy pytanie jest otwarte, po rozpoczęciu polecenia dotknięcie nie przełącza już głowicy
- Zapas wybrany na początku zostaje przy starej głowicy. Jeśli nowa się zatrzyma, użyta zostanie pasująca głowica albo w trybie Touchscreen pojawi się pytanie
- Backup Toolhead oferuje tylko ten sam typ filamentu. Aby kontynuować z innym typem, użyj polecenia z `FORCE=1`

## Sprawdzanie działania {#checking-that-it-works}

Dziennik znajduje się w `/var/run/backup-toolhead.log`. Przez SSH to polecenie traktuje drukującą głowicę jako splątaną bez dotykania szpuli:

```bash
/etc/init.d/S99backup-toolhead test
```

Drukarka wstrzymuje druk, przełącza na zapas i kontynuuje.
