---
title: "Konfiguracja tagów NFC i Spoolmana"
---

# Konfiguracja tagów NFC i Spoolmana {#nfc-tags--spoolman-setup-guide}

<sub>autor: [ni4223](https://github.com/ni4223)</sub>

Umieść tag NFC na szpuli, a drukarka rozpozna ją po załadowaniu i uzupełni markę, materiał oraz kolor. [Spoolman](https://github.com/Donkie/Spoolman) będzie śledził, ile filamentu pozostało.

**Chcesz tylko, aby drukarka rozpoznawała szpule?** Spoolman nie jest potrzebny. Wykonaj kroki z sekcji 1, następnie w sekcji 3 ustaw funkcję Wykrywanie filamentu na OpenRFID i pozostaw integrację ze Spoolmanem wyłączoną. Potem przejdź od razu do [sekcji 5](#5-writing-tags-without-spoolman).

## Spis treści {#contents}

- [1. ForgeU1](#1-forgeu1)
- [2. Spoolman](#2-spoolman)
- [3. Włączenie Spoolmana i wykrywania filamentu](#3-enable-spoolman-and-filament-detection)
- [4. Zapisywanie tagów za pomocą aplikacji](#4-writing-tags-with-the-app)
- [5. Zapisywanie tagów bez Spoolmana](#5-writing-tags-without-spoolman)
- [6. Menedżer filamentu](#6-filament-manager)

## 1. ForgeU1 {#1-forgeu1}

Pobierz oprogramowanie układowe ze [strony wydań ForgeU1](https://github.com/bloodf/ForgeU1/releases). Rozwiń **Assets** i pobierz plik z końcówką `_upgrade.bin` o rozmiarze około 260 MB. Pomiń pliki z kodem źródłowym.

Integrację OrcaSlicera z profilami RFID i Spoolmanem opisano w sekcji [Dodatkowe wtyczki i narzędzia](plugins.md) (`u1control`, `spooler`, `spoolancer`).

***Do wykonania tej instrukcji potrzebny jest ForgeU1 lub wersja projektu nadrzędnego v1.6.0 albo nowsza.***

![Pliki wydania w GitHubie](screenshots/github-releases.png)

### Instalowanie oprogramowania układowego {#installing-the-firmware}

Zobacz [Instrukcję instalacji](install.md).

Będąc przy drukarce, włącz tryb zaawansowany. Domyślnie jest wyłączony, a będzie potrzebny później do strony ustawień. Na ekranie dotykowym przejdź do **Ustawień** i wybierz **Konserwacja**:

![Ustawienia z wyróżnioną pozycją Konserwacja](screenshots/advanced-mode-1-maintenance.png)

Następnie wybierz **Tryb zaawansowany**, włącz go i uruchom drukarkę ponownie:

![Konserwacja z wyróżnioną pozycją Tryb zaawansowany](screenshots/advanced-mode-2-advanced-mode.png)

## 2. Spoolman {#2-spoolman}

Pomiń tę sekcję, jeśli chcesz tylko, aby drukarka rozpoznawała szpule. Zobacz uwagę na początku instrukcji.

Spoolman to baza danych filamentów. Uruchamiasz ją samodzielnie poza oprogramowaniem układowym. U mnie działa na Raspberry Pi, ale może to być NAS, stary laptop, minikomputer lub komputer stacjonarny. Wystarczy, żeby działał podczas drukowania, bo bez niego drukarka nie ma skąd pobrać danych.

Skonfiguruj go teraz według [instrukcji instalacji Spoolmana](https://github.com/Donkie/Spoolman/wiki/Installation). Po instalacji strona WWW będzie dostępna pod adresem `http://<server-ip>:7912`. Otwórz ją przed powrotem do tej instrukcji.

Drukarka łączy się ze Spoolmanem przez sieć, więc serwer musi być osiągalny również z drukarki. Nadaj mu stały adres IP lub zarezerwuj go na routerze. Po zmianie adresu drukarka przestanie znajdować szpule i nie wyświetli ostrzeżenia.

## 3. Włączenie Spoolmana i wykrywania filamentu {#3-enable-spoolman-and-filament-detection}

Otwórz `http://<printer-ip>/firmware-config/` w przeglądarce. Adres IP drukarki znajdziesz w ustawieniach sieci na ekranie dotykowym. Ma postać podobną do `192.168.1.50`. Jeśli strona się nie otwiera, tryb zaawansowany nie jest jeszcze włączony. Wróć do sekcji 1.

![Sprawdzanie adresu IP drukarki](screenshots/printer-ip.png)

W panelu Konfiguracja oprogramowania układowego przejdź do **Ustawienia → Integracje**.

![Ustawienia konfiguracji oprogramowania układowego](screenshots/snapmaker-components.png)

**Wykrywanie filamentu.** Ustaw **OpenRFID**. Odczytuje znacznie więcej formatów tagów niż fabryczny czytnik, w tym tagi producentów Bambu, Elegoo, Creality i innych. Szczegóły znajdziesz w sekcji [Format RFID i budowa czytnika](design/rfid.md).

**AFC Lite w Fluidd i Mainsail.** Ustaw **Włączone**. We Fluidd lub Mainsail pojawią się cztery tory z informacją, która szpula jest załadowana w każdym z nich. Zobacz [AFC-Lite](afc-lite.md).

**Integracja ze Spoolmanem.** Ustaw **Włączone** i wpisz adres Spoolmana z sekcji 2 wraz z `http://` i portem:

```
http://192.168.1.100:7912
```

Przed zapisaniem drukarka sprawdza, czy Spoolman jest osiągalny. Jeśli pojawi się błąd, sprawdź adres i upewnij się, że Spoolman działa. Po zapisaniu Klipper i Moonraker uruchomią się samoczynnie ponownie i będą dostępne po kilku sekundach. Drukarka nie wymaga restartu.

## 4. Zapisywanie tagów za pomocą aplikacji {#4-writing-tags-with-the-app}

Kup tagi **NTAG215** lub **NTAG216**.

***Szpula SnapSpeed dołączona do U1 ma już tag Snapmaker, więc możesz sprawdzić odczyt i przypisywanie, zanim dotrą kupione tagi.***

Poniższe kroki korzystają z mojej aplikacji [SpoolPainter](https://play.google.com/store/apps/details?id=com.spoolpainter.app).

Inne aplikacje społeczności oferujące podobne funkcje wymieniono na [stronie aplikacji społeczności](spoolman.md#apps).

### Połączenie aplikacji ze Spoolmanem {#point-the-app-at-spoolman}

Otwórz **Ustawienia**, wklej adres Spoolmana i wybierz **Zapisz**.

### Oznaczenie nowej szpuli {#tag-a-new-spool}

1. Wpisz **markę**, **materiał** i **kolor**.
2. Przyłóż pusty tag do telefonu.

Aplikacja utworzy szpulę w Spoolmanie i zapisze tag w jednym kroku.

### Oznaczenie szpuli zapisanej już w Spoolmanie {#tag-a-spool-thats-already-in-spoolman}

1. Otwórz listę wyboru szpuli i wpisz tekst w polu wyszukiwania. Możesz szukać według materiału, marki
   lub koloru.
2. Wybierz szpulę i przyłóż tag do telefonu.

| Ustawienia | Nowa szpula | Wyszukiwanie |
|---|---|---|
| ![Adres URL Spoolmana w ustawieniach SpoolPainter](screenshots/spoolpainter-settings.png) | ![Ekran główny SpoolPainter](screenshots/spoolpainter-main.png) | ![Wyszukiwanie na liście szpul](screenshots/spoolpainter-search.png) |

### Tag po obu stronach szpuli {#put-a-tag-on-each-side}

Czytnik znajduje się wewnątrz obudowy drukarki, więc odczyta tylko tag skierowany w jego stronę. Po pierwszym zapisie aplikacja zaproponuje sparowanie drugiego tagu.

*Tagów można używać ponownie bez usuwania poprzedniego powiązania. Jeśli tag należy do innej szpuli, aplikacja zapyta przy zapisie i przeniesie powiązanie.*

### Tagi producentów {#vendor-tags}

Odczyt tagów Bambu, Snapmaker, QIDI, Anycubic, Elegoo i Creality uzupełnia formularz. Parowanie odbywa się na podstawie UID, bez zapisywania danych na układzie tagu.

Tagi Bambu i Creality wymagają jednorazowej konfiguracji każdej marki w **Ustawieniach**.

<img src="screenshots/spoolpainter-vendor-tag.png" width="330" alt="Dane z tagu producenta wczytane do formularza">

## 5. Zapisywanie tagów bez Spoolmana {#5-writing-tags-without-spoolman}

Drukarka może rozpoznawać szpule bez Spoolmana. Pozostaw pusty adres Spoolmana w **Ustawieniach**. Listy wyboru szpul i filamentów znikną, a pozostaną pola danych filamentu.

Uzupełnij je, wybierz **Write to NFC** i przyłóż tag do telefonu. Drukarka odczyta dane filamentu bezpośrednio z tagu. Bez Spoolmana nie ma ewidencji szpul ani śledzenia pozostałej masy.

<img src="screenshots/spoolpainter-no-spoolman.png" width="330" alt="SpoolPainter bez skonfigurowanego połączenia ze Spoolmanem">

## 6. Menedżer filamentu {#6-filament-manager}

Otwórz `http://<printer-ip>/filament/`, aby sprawdzić, co rozpoznała drukarka. Każdy ekstruder ma kartę z odczytaną marką, materiałem i kolorem oraz oznaczeniem źródła danych: tagu, Spoolmana lub wpisu ręcznego.

![Menedżer filamentu](screenshots/filament-manager.png)

**Odczytaj tagi szpul** ponownie odczytuje wszystkie cztery kanały. Przydaje się po wymianie szpuli, aby sprawdzić odczyt tagu. Jeśli Spoolman jest podłączony, na każdej karcie znajduje się też przycisk **⊕ Szpula** do ręcznego wyboru.
