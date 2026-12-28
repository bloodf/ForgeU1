---
title: "Syncthing"
---

# Syncthing {#syncthing}

Syncthing udostępnia pliki, np. G-code, między zaufanymi urządzeniami. Funkcja jest eksperymentalna, domyślnie wyłączona i wymaga oprogramowania ForgeU1 v1.1.0 Base. Po włączeniu ForgeU1 pobiera ustalone stabilne wydanie dla Linux arm64.

## Konfiguracja Syncthing {#set-up-syncthing}

1. Włącz uwierzytelnianie WWW w [Konfiguracji oprogramowania układowego](firmware_config.md) i zaloguj się do Fluidd lub Mainsail. Korzystaj z zaufanej sieci.
2. Gdy drukarka jest bezczynna, otwórz **Integracje** w panelu konfiguracji i włącz **Syncthing**. Pobieranie wymaga połączenia z internetem.
3. Otwórz odsyłacz **Syncthing** lub odwiedź `/syncthing/` pod tym samym adresem drukarki. W **Actions → Settings → GUI** od razu ustaw nazwę użytkownika i hasło interfejsu. Syncthing uruchamia się bez własnych danych logowania do interfejsu. Gdy uwierzytelnianie WWW jest wyłączone, klienci zaufani przez Moonrakera mogą otworzyć interfejs, zanim ustawisz hasło.
4. Dodaj każde urządzenie według jego identyfikatora i wybierz osobny katalog do udostępnienia. Trzymaj poza wspólnymi katalogami konfigurację drukarki, dane dostępowe i pliki potrzebne do trwającego druku. Paruj wyłącznie zaufane urządzenia.

Interfejs nasłuchuje na `127.0.0.1:8384`. Fluidd i Mainsail przekazują `/syncthing/` i sprawdzają uprawnienia w Moonrakerze. Gdy uwierzytelnianie WWW jest włączone, przeglądarka wymaga prawidłowego logowania do Moonrakera oprócz ewentualnego logowania do interfejsu Syncthing. Zmiany usługi w panelu konfiguracji podlegają opcji **Chroń aktywny wydruk**.

## Zużycie zasobów i odzyskiwanie {#resource-use-and-recovery}

Syncthing działa jako `lava` z przypisaniem do jednego procesora, `nice 10` i limitem pamięci cgroup `192 MiB` na drukarce. ForgeU1 zarządza aktualizacjami. Duże skanowania i transfery nadal zużywają czas procesora, pamięć masową i pasmo sieci.

Stan znajduje się w `/oem/printer_data/syncthing/` i obejmuje klucze urządzeń, konfigurację, bazę danych i dzienniki. Wyłączenie Syncthing usuwa pobrany program, ale zachowuje stan i udostępnione pliki. Jeśli Syncthing jest włączony, a programu brakuje przy uruchomieniu, ForgeU1 próbuje przywrócić go w tle. Błędy pobierania znajdziesz w `/run/syncthing-download.log`.

Oba tryby odzyskiwania przez USB przywracają domyślne wyłączenie Syncthing. `extended-recover.txt` zachowuje również stan Syncthing i udostępnione pliki. Przed użyciem `full-recover.txt` wykonaj kopię zapasową danych.

## Bezpieczeństwo wydania {#release-security}

ForgeU1 używa obecnie wydania `2.2.0`. To wydanie nie zawiera poprawki izolacji systemu plików opisanej w [Syncthing #11021](https://github.com/syncthing/syncthing/pull/11021). ForgeU1 korzysta ze stabilnych wydań. Ogranicz synchronizację do osobnych katalogów i zaufanych urządzeń, dopóki poprawka nie trafi do stabilnego wydania.
