---
title: "Kanały aktualizacji oprogramowania układowego"
---

# Kanały aktualizacji oprogramowania układowego {#firmware-upgrade-channels}

ForgeU1 aktualizuje się bezpośrednio z GitHub Releases repozytorium [`bloodf/ForgeU1`](https://github.com/bloodf/ForgeU1/releases) przez konfigurację oprogramowania układowego i blokuje sprawdzanie aktualizacji OTA z nadrzędnych projektów Snapmaker i `paxx12`.

## Aktualizacje z GitHub Releases ForgeU1 {#forgeu1-github-releases-updates}

Każda kompilacja `bloodf/ForgeU1` (lokalna, dla pull requesta, bieżąca i wydaniowa) umieszcza `https://github.com/bloodf/ForgeU1` w `/etc/FIRMWARE_SOURCE_URL`, pomija `/etc/FIRMWARE_UPGRADE_URL` i odrzuca adresy URL lustrzanych serwerów nadrzędnego projektu `paxx12` podczas kompilacji (`01_store_version.sh`) i uruchamiania (`10-firmware-imposter.sh`). Istniejące drukarki z oprogramowaniem zapisującym starszy adres źródłowy `bloodf/SnapmakerU1-Extended-Firmware` nadal mogą pobierać zweryfikowane pliki wydań z `bloodf/ForgeU1`.

Ustaw kanał w sekcji **Integracje → Kanał aktualizacji oprogramowania układowego** w konfiguracji oprogramowania. Jest zapisywany w `extended/extended2.cfg`:

```ini
[components]
fork_upgrade: auto   # or: stable, testing, rolling, none
```

- **auto** (domyślnie) — sprawdza `rolling`, gdy `/etc/FULLVERSION` zawiera `-develop-`, a w kompilacjach wydaniowych sprawdza `stable`.
- **stable** — pyta `https://api.github.com/repos/<owner>/<repo>/releases/latest` o najnowszą kompilację spoza wydań wstępnych.
- **testing** — pyta `https://api.github.com/repos/<owner>/<repo>/releases?per_page=10` i wybiera najnowsze wydanie, które nie jest szkicem ani `rolling`.
- **rolling** — pyta `https://api.github.com/repos/<owner>/<repo>/releases/tags/rolling` o bieżącą kompilację `develop`.
- **none** — wyłącza sprawdzanie aktualizacji ForgeU1 i ukrywa **Sprawdź dostępność aktualizacji oprogramowania układowego**.

Mechanizm aktualizacji działa z poziomu konfiguracji oprogramowania układowego (`fork-firmware-upgrade.py`), używa `/usr/local/bin/curl` (gdy jest zainstalowane) z `--proto =https --proto-redir =https` i nie wymaga Snapmaker Cloud ani ponownego uruchomienia przy zmianie kanału:

1. **Sprawdź dostępność aktualizacji oprogramowania układowego** odczytuje `/etc/FIRMWARE_SOURCE_URL`, `/etc/BUILD_PROFILE` (`extended`, `extended-afc` lub `extended-multiace`) i `/etc/FULLVERSION`, dobiera plik `U1_<profile>_*_upgrade.bin` do bieżącego profilu, sprawdza zgodność adresu pobierania z dozwolonym prefiksem `bloodf/ForgeU1` lub z prefiksem repozytorium GitHub skonfigurowanym w urządzeniu, odczytuje rozmiar w bajtach i skrót SHA256 z tabeli `## Checksums` w informacjach o wydaniu, porównuje wersję wydania z `/etc/FULLVERSION` i zapisuje `/run/fork-upgrade/pending.json` w katalogu o uprawnieniach `0700`, gdy aktualizacja jest dostępna.
2. **Zainstaluj aktualizację oprogramowania układowego** pojawia się, gdy istnieje `/run/fork-upgrade/pending.json`, sprawdza zgodność `pending.json` z `/etc/BUILD_PROFILE` i dozwolonym prefiksem repozytorium `releases/download/` na `github.com`, pobiera dopasowany plik `.bin` wyłącznie przez HTTPS, porównuje dokładny rozmiar w bajtach i skrót SHA256 ze sprawdzonymi metadanymi wydania (w razie rozbieżności usuwa plik tymczasowy i przerywa), a następnie uruchamia `/home/lava/bin/systemUpgrade.sh upgrade all /userdata/firmware_upgrade.bin`.

W konfiguracji oprogramowania układowego i w API aktualizacji ekranu dotykowego akapity i punkty listy z sekcji `## Notice` pojawiają się przed listą zmian w wydaniu. Przeczytaj te ostrzeżenia przed instalacją obrazu bazowego lub warstwy modułowej.

W kompilacjach ze starszą opcją **Zainstaluj aktualizację oprogramowania układowego** drukarka sprawdza zapisany adres URL pobierania przed uruchomieniem `curl`. Akceptuje tylko pliki wydań dostępne przez HTTPS w repozytorium GitHub wskazanym w pliku `/etc/FIRMWARE_SOURCE_URL`. Jeśli tego pliku nie ma, używa repozytorium `bloodf/ForgeU1`.

Zarówno `firmware-upgrade-install`, jak i `fork-firmware-upgrade-install` ustawiają `block_while_printing: true`, dzięki czemu konfiguracja oprogramowania układowego odmawia rozpoczęcia aktualizacji podczas aktywnego wydruku.

Implementacja znajduje się w [`overlays/firmware-extended/40-feature-upgrade-firmware`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/40-feature-upgrade-firmware).

Informacje o mniejszych aktualizacjach o rozmiarze ok. 8–15 MB, bez ponownego wgrywania pełnego obrazu `.bin`, znajdziesz w sekcji [Rozdzielone aktualizacje modułowe oprogramowania układowego](modular_updates.md).

## Oprogramowanie układowe MCU {#mcu-firmware}

Oprogramowanie fabryczne przy każdej aktualizacji wgrywa oprogramowanie głównego MCU i każdego MCU głowicy. Po włączeniu **Integracje → Pomiń aktualne MCU przy wgrywaniu** (`[components] skip_current_mcu_flash: true` w `extended/extended2.cfg`), `systemUpgrade.sh` najpierw odczytuje bieżącą wersję każdego MCU i pomija te, na których już działa wersja z pliku aktualizacji. Przyspiesza to aktualizacje między kompilacjami z tą samą bazą fabryczną. Nadal aktualizowane są MCU z inną wersją lub z wersją, której nie można odczytać.

Domyślnie (`skip_current_mcu_flash: false`) `systemUpgrade.sh` wgrywa oprogramowanie wszystkich MCU tak samo jak oprogramowanie fabryczne.

```ini
[components]
skip_current_mcu_flash: false   # or: true
```

Aktualizację wykonuje dotychczasowe oprogramowanie układowe, dlatego opcja zaczyna działać od następnej aktualizacji.

Implementacja znajduje się w [`overlays/firmware-extended/45-feature-skip-current-mcu`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/45-feature-skip-current-mcu).

## Punkt końcowy OTA interfejsu dotykowego {#touchscreen-gui-ota-endpoint}

Po zalogowaniu do Snapmaker Cloud oprogramowanie fabryczne okresowo pyta `https://id.snapmaker.com/api/device/firmware/latest` o dostępność nowej kompilacji.

ForgeU1 przekierowuje sprawdzanie aktualizacji `unisrv` przez `libfirmware-imposter.so` (`10-firmware-imposter.sh`) do `https://forgeu1.vercel.app/api/device/firmware/latest` (chyba że `[components] fork_upgrade` ma wartość `none`). Wysyła tylko parametry kompilacji bez danych osobowych: `channel`, `version`, `fullversion` (bazowe `/etc/FULLVERSION`), `build_version` i `build_profile`. `libfirmware-imposter.so` usuwa nagłówek `Authorization` ze zmodyfikowanego żądania `/latest` oraz z kolejnych żądań do tego samego źródła (np. `/api/device/firmware/upgrade_desc` i `/api/device/firmware/current`).

ForgeU1 pomija `/etc/FIRMWARE_UPGRADE_URL`, ukrywa starszą opcję `components.upgrade` w konfiguracji oprogramowania układowego i odrzuca adresy URL serwerów lustrzanych `paxx12` / `snapmakeru1-extended-firmware.pages.dev` podczas kompilacji i uruchamiania.
