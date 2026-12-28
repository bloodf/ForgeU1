---
title: "Instrukcja instalacji"
---

# Instrukcja instalacji {#installation-guide}

Zainstaluj ForgeU1 na drukarce Snapmaker U1 z nośnika USB.

> **Ostrzeżenie**: Zainstalowanie niestandardowego oprogramowania układowego nie powoduje automatycznej utraty gwarancji. Gwarancja nie obejmuje jednak szkód spowodowanych jego instalacją lub użyciem ani szkód, które można im przypisać. Używasz na własne ryzyko. Szczegóły opisano w [warunkach użytkowania Snapmaker](https://www.snapmaker.com/terms-of-use).
>
> Niestandardowe oprogramowanie układowe jest przeznaczone dla osób z odpowiednią wiedzą techniczną. Przed rozpoczęciem upewnij się, że rozumiesz konsekwencje.

## Wymagania {#prerequisites}

- Nośnik USB sformatowany jako FAT32
- Plik oprogramowania układowego `.bin` pobrany z [wydań ForgeU1](https://github.com/bloodf/ForgeU1/releases)

## Kroki instalacji {#installation-steps}

1. **Pobierz oprogramowanie układowe**
   - Pobierz najnowszy plik `.bin` zgodny z profilem z [wydań ForgeU1](https://github.com/bloodf/ForgeU1/releases):
     - `U1_extended_<version>_upgrade.bin` dla standardowych instalacji
     - `U1_extended-afc_<version>_upgrade.bin` dla pełnego sprzętu AFC przez CAN (eksperymentalne)
     - `U1_extended-multiace_<version>_upgrade.bin` dla Anycubic ACE przez multiACE (eksperymentalne)

2. **Przygotuj nośnik USB**
   - Sformatuj nośnik USB jako FAT32
   - Skopiuj pobrany plik `.bin` do katalogu głównego nośnika USB

3. **Zainstaluj na drukarce**
   - Podłącz nośnik USB do drukarki
   - Na ekranie dotykowym drukarki przejdź do: `Settings` > `About` > `Firmware Version` > `Local Update`
   - Wybierz plik `.bin` z nośnika USB
   - Potwierdź instalację
   - Poczekaj na zakończenie aktualizacji. Drukarka uruchomi się ponownie

## Po instalacji {#post-installation}

Po zakończeniu instalacji drukarka automatycznie uruchomi się ponownie.

**Następne kroki:**
- [Dostęp przez SSH](ssh_access.md) - Uzyskaj dostęp do drukarki przez SSH
- [Konfiguracja oprogramowania układowego](firmware_config.md) - Dostosuj ForgeU1 w U1 Studio lub w `extended2.cfg`
- [Rozdzielone aktualizacje modułowe](modular_updates.md) - Stosuj mniejsze aktualizacje warstwy po pierwszym wgraniu bazowego pliku `.bin`
- [Obsługa kamer](camera_support.md) - Skonfiguruj strumieniowanie obrazu z kamer przez WebRTC
- [Zdalny ekran](remote_screen.md) - Włącz zdalny dostęp do ekranu i tryb samego podglądu
- [Konfiguracja tagów NFC i Spoolman](nfc_spoolman_setup.md) - Oznacz szpule tagami i śledź je w Spoolman
- [Wtyczki i narzędzia uzupełniające](plugins.md) - Skonfiguruj `u1control`, `spooler` i inne narzędzia uzupełniające

## Aktualizowanie istniejących instalacji {#updating-existing-installations}

Kompilacje ForgeU1 umieszczają `https://github.com/bloodf/ForgeU1` w `/etc/FIRMWARE_SOURCE_URL` i blokują sprawdzanie aktualizacji OTA z nadrzędnych projektów Snapmaker i `paxx12`. Drukarki ze starszym adresem URL `bloodf/SnapmakerU1-Extended-Firmware` w oprogramowaniu również mogą pobierać pliki wydań `bloodf/ForgeU1`. Aby zaktualizować oprogramowanie z poziomu konfiguracji:

1. Otwórz `http://<printer-ip>/firmware-config/` i przejdź do **Przegląd** lub **Aktualizacje i kopia zapasowa**.
2. Kliknij **Sprawdź dostępność aktualizacji modułowej**, aby znaleźć aktualizacje warstwy o rozmiarze ok. 8–15 MB dla tego samego systemu bazowego, lub **Sprawdź dostępność aktualizacji oprogramowania układowego**, aby znaleźć pełny obraz `.bin` (domyślnie używa `auto`, czyli `stable` w wydaniach i `rolling` w kompilacjach bieżących).
3. Jeśli jest dostępna aktualizacja dla profilu kompilacji, kliknij **Zainstaluj modułową warstwę rozszerzoną** lub **Zainstaluj aktualizację oprogramowania układowego**. Przed wgraniem mechanizm aktualizacji sprawdza prefiks repozytorium, rozmiar pliku i sumę SHA256.

Nadal możesz zaktualizować oprogramowanie lokalnie przez USB przy użyciu odpowiedniego pliku `.bin` z [wydań ForgeU1](https://github.com/bloodf/ForgeU1/releases).

## Przywracanie fabrycznego oprogramowania układowego {#reverting-to-stock-firmware}

Jeśli musisz przywrócić oryginalne oprogramowanie układowe Snapmaker:

1. Pobierz oficjalny plik `.bin` z [wiki Snapmaker U1](https://wiki.snapmaker.com/en/snapmaker_u1/firmware/release_notes)
2. Wykonaj te same kroki instalacji co powyżej

## Odzyskiwanie oprogramowania układowego {#flash-recovery}

Jeśli żadna z powyższych opcji odzyskiwania nie zadziałała i drukarka nie działa z powodu błędu (np. zatrzymała się na ekranie konfiguracji, jak w [zgłoszeniu #1028](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/1028)), możesz wgrać oprogramowanie bezpośrednio na płytę główną, postępując zgodnie z [procedurą odzyskiwania U1](https://github.com/paxx12-snapmaker-u1/u1-flash-recovery). Zrób to dopiero po wyczerpaniu wszystkich pozostałych możliwości, w tym po kontakcie z pomocą techniczną Snapmaker.

**Uwaga**: Odzyskiwanie przez bezpośrednie wgrywanie wiąże się z większym ryzykiem uszkodzenia drukarki, czy to przez fizyczne uszkodzenie płyty głównej, czy przez błędy podczas wykonywania procedury. Wgrywanie `.bin` bezpośrednio na płytę główną wykracza poza udokumentowane procedury i instrukcje rozwiązywania problemów Snapmaker. Działasz na własne ryzyko.

## Diagnostyka {#troubleshooting}

- **Aktualizacja nie powiodła się**: Upewnij się, że nośnik USB jest sformatowany jako FAT32
- **Nie znaleziono pliku**: Upewnij się, że plik `.bin` jest w katalogu głównym nośnika USB
- **Drukarka się nie uruchamia**: Spróbuj przywrócić fabryczne oprogramowanie układowe
- **Klipper nie uruchomił się**: Otwórz konfigurację oprogramowania układowego pod adresem `http://IP/firmware-config`, przejdź do **Działania** / **Odzyskiwanie** i wybierz **Przywróć domyślne ustawienia rozszerzone**. Spowoduje to zresetowanie ustawień rozszerzonych i ponowne uruchomienie drukarki.
- **Brak dostępu do interfejsu WWW lub zatrzymanie na ekranie konfiguracji**: Umieść pusty plik wyzwalający na nośniku USB w formacie FAT32 i uruchom drukarkę ponownie (patrz [Odzyskiwanie i resetowanie](firmware_config.md#recovery--reset) w [Konfiguracji oprogramowania układowego](firmware_config.md)):
  - `extended-recover.txt` — przywraca domyślną konfigurację rozszerzoną
  - `full-recover.txt` — czyści również `/oem/.printer_data` i `/oem/.debug` oraz uruchamia drukarkę ponownie, gdy `extended-recover.txt` nie wystarcza
  - `enable-ssh.txt` — włącza ponownie `[remote_access]` `ssh` przy uruchomieniu (można połączyć z `extended-recover.txt` lub `full-recover.txt`)
- **Problemy z interfejsem WWW lub połączeniem Wi-Fi**: W fabrycznych ustawieniach Wi-Fi na ekranie dotykowym drukarki włącz **Enable Maximum Compatibility** i połącz się ponownie
- Jeśli potrzebujesz dalszej pomocy, utwórz zgłoszenie w [repozytorium ForgeU1 na GitHubie](https://github.com/bloodf/ForgeU1/issues)
