---
title: "Zmiany w forku"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Zmiany w forku {#fork-changes}

[ForgeU1](https://github.com/bloodf/ForgeU1) to fork `GPL-3.0-or-later` projektu [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware). Łączy fabryczne oprogramowanie układowe Snapmaker U1 `2.2.0.262` z poprawkami społeczności i zmianami przeniesionymi z `Snapmaker/u1-klipper` i `Snapmaker/u1-moonraker`. ForgeU1 działa niezależnie od Snapmaker.

## Tożsamość forka i konfiguracja kompilacji {#fork-identity-and-build-configuration}

- **Repozytorium**: `bloodf/ForgeU1` (wcześniej `bloodf/SnapmakerU1-Extended-Firmware`, informacje w [README.md](../README.md), [RELEASE.md](../RELEASE.md) i [RELEASE.dev.md](../RELEASE.dev.md)).
- **Fabryczna wersja bazowa**: `2.2.0.262` (`U1_2.2.0.262_20261207151246_upgrade.bin`, skonfigurowana w [vars.mk](../vars.mk)).
- **Schemat wersjonowania**: Wydania używają wersjonowania semantycznego (`vMAJOR.MINOR.PATCH`, od `v1.0.0`, domyślnie `FORGEU1_VERSION` w [vars.mk](../vars.mk)) za pośrednictwem [`scripts/next_version.sh`](../scripts/next_version.sh) i [`scripts/generate_changelog.py`](../scripts/generate_changelog.py). Pomijają starsze tagi `*-paxx12-*` z projektu źródłowego. Ręcznie uruchamiane podglądowe kompilacje rolling używają `v<next>-develop-<sha>`, a pull requesty używają `v<next>-pr<num>`. `GET /firmware-config/api/capabilities` zachowuje `"fork": "bloodf"` i `"codename": "bloodf"` dla zgodności z `u1control`.
- **Aktualizacje OTA**: Każda kompilacja zapisuje `https://github.com/bloodf/ForgeU1` (`FORK_SOURCE_URL` w [vars.mk](../vars.mk)) w `/etc/FIRMWARE_SOURCE_URL` i odrzuca serwery lustrzane aktualizacji `paxx12` z projektu źródłowego podczas kompilacji i rozruchu. Drukarki z wgranym już `bloodf/SnapmakerU1-Extended-Firmware` mogą nadal pobierać pliki wydań `bloodf/ForgeU1`. Opcja **Kanał aktualizacji oprogramowania układowego** w Konfiguracji oprogramowania układowego ma domyślną wartość `auto` (`stable` w wydaniach, `rolling` w kompilacjach rolling). Obsługuje `testing` i `none`, przed wgraniem sprawdza prefiks repozytorium, profil kompilacji, rozmiar i sumę SHA-256 oraz używa `/usr/local/bin/curl` z przekierowaniami wyłącznie przez HTTPS. Nadal można używać aktualizacji lokalnej z USB opisanej w [Przewodniku instalacji](install.md).
- **Ograniczenie wdrożeń Cloudflare Pages**: [`.github/workflows/cloudflare_pages.yaml`](../.github/workflows/cloudflare_pages.yaml) działa wyłącznie w `paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`, więc wypchnięcie zmian do forka nie uruchamia wdrażania dokumentacji projektu źródłowego.
- **Synchronizacja z projektem źródłowym**: Zmiany z projektu źródłowego trafiają do forka przez `git merge upstream/develop`. Pliki określające tożsamość forka i gałęzie przeniesionych pull requestów pozostają na wierzchu commitów źródłowych.

## ForgeU1 develop {#forgeu1-develop}

- W `64-app-openrfid` OpenRFID rozpoznaje kod materiału Creality `01004` jako Hyper Stardust PLA. Zarówno dla temperatury, jak i czasu suszenia podaje `0`, ponieważ profil nie określa danych o suszeniu.
- HelixScreen zaktualizowano z `1.1.6` do `1.1.7`. Nowa wersja zawiera poprawki z projektu źródłowego dla ekranów input shapera i śrub stołu w U1 oraz blokuje ruch głowicy z ekranu ruchu podczas wydruku. Jeśli HelixScreen jest już zainstalowany, po aktualizacji firmware uruchom **Zaktualizuj HelixScreen** w Firmware Config. Nie przetestowano na fizycznej drukarce U1.
- Pushraker `0.4.10` zastępuje `0.4.9`, ogranicza pamięć szablonów powiadomień i wysyła powiadomienia także dla plików G-code o nietypowym czasie, wadze lub nazwie.

## ForgeU1 1.3.0 {#forgeu1-130}

Aby zaktualizować mechanizm odczytu manifestów w `extended-module`, zainstaluj pełny plik Base `.bin` dla swojego profilu. Tej wersji nie przetestowano jeszcze na fizycznej drukarce U1.

- Eksperymentalny profil `extended-multiace` korzysta teraz z multiACE `2.02`. Firmware Config i instalator ignorują lokalne ustawienia wskazujące starsze wersje, takie jak `2.01.1`. Zaktualizuj pakiet osobno, gdy drukarka jest bezczynna. Drukarka uruchomi się ponownie.
- W `64-app-openrfid` OpenRFID rozpoznaje teraz o 72 identyfikatory marek TigerTag więcej (łącznie 210), a szablon `vendor` wyświetla odpowiadające im nazwy. Dla tych 72 wcześniej nieznanych marek zmienia się `unique_id`, co ma znaczenie dla własnych eksporterów.
- Identyfikator materiału TigerTag 10222 (MABS) jest teraz rozpoznawany i zgłaszany jako `ABS`. Pozostałe mapowania materiałów są bez zmian. Temperatury nadal pochodzą z tagu. MABS i ABS mają teraz różne wartości `unique_id`.
- W `64-app-openrfid` `headers` w sekcji `[webhook_exporter]` pliku `openrfid_user.cfg` przyjmuje teraz obiekt JSON z tekstowymi nazwami i wartościami, na przykład `headers = {"X-Source": "OpenRFID"}`. Jeśli nagłówki nie są potrzebne, pomiń tę opcję lub użyj `{}`. Pusta opcja, `null` lub inna nieprawidłowa wartość blokuje tylko ten webhook, a usługa działa dalej. Błędy wysyłania są zapisywane w logu bez adresu URL.
- W `64-app-openrfid` OpenRFID zachowuje teraz tryb koloru (`MULTI_MODE`) z tagów Snapmaker M1, dzięki czemu gradienty nie są wyświetlane jako kolory segmentowe.
- W `64-app-openrfid` OpenRFID zgłasza teraz pusty podtyp dla tagów Snapmaker M1 z kodem podtypu 0, tak jak oryginalny firmware, zamiast `Reserved`. `unique_id` się nie zmienia.
- W Firmware Config zapisane ustawienie jest potwierdzane zaraz po ponownym wczytaniu ustawień, bez czekania na wolniejsze sprawdzanie stanu lub aktualizacji.

## ForgeU1 1.2.0 {#forgeu1-120}

Zainstaluj pełny obraz Base (`.bin`) dla swojego profilu, aby zaktualizować SSH, skrypty rozruchowe, pliki binarne kamery, eksporter Prometheus, narzędzia HTTPS i `rsync`. Tej wersji nie przetestowano jeszcze na fizycznej drukarce U1.

- `64-app-openrfid` zawiera `OpenRFID#40` (układ OpenTag3D 2.004, dzięki czemu tagi 2.004 nie zapisują już ostrzeżenia o nowszej wersji) oraz `OpenRFID#31` (aktualizację bazy danych TigerTag, która dodaje 17 materiałów i 20 marek).
- Hooki usług uruchamiane jako root (`38-feature-spoollink`, `46-feature-u1-apis`, `60-app-camera`) i trwałość Wi-Fi (`49-feature-wifi-persistence`) przygotowują pliki tymczasowe w dostępnym tylko dla roota katalogu `/oem/.hook-tmp` (`0700`), poza katalogami należącymi do `lava`. Hooki kamery przypinają istniejącą konfigurację twardym dowiązaniem przed skopiowaniem kopii zapasowych `.bak`.
- `S49extended-config` i `S49modular-layer` synchronizują pliki domyślne za pomocą `sync-extended-config`, pomijając ścieżki, w których `printer_data`, `config`, `extended` lub podfolder są dowiązaniami symbolicznymi, a odzyskiwanie pomija każdy istniejący wpis `extended.backup.N`, w tym dowiązania symboliczne. Przywracanie konfiguracji w `firmware-config.py` przygotowuje pliki w dostępnym tylko dla roota katalogu `/oem/.firmware-config-restore` (`0700`), używa `lchown` i odmawia dowiązań symbolicznych w miejscach przygotowania lub podmiany. Uruchomiony jako root, `extended-config.py` odrzuca konfiguracje będące dowiązaniami symbolicznymi i wywołuje `fchown` tylko dla plików blokady, które sam utworzył na wyłączność. Przy odczycie i blokowaniu odrzuca też pliki niebędące zwykłymi plikami, takie jak FIFO. CI dla pull requestów uruchamia `test_extended_config_sync.py`.
- `67-app-monitoring` aktualizuje `prometheus-klipper-exporter` do `v0.19.0`, który zawiera upstream kolektory U1, i zachowuje walidację szesnastkową koloru filamentu z ForgeU1. Pozostałe odczyty ekstrudera są eksportowane także wtedy, gdy `temperature` brakuje lub ma wartość `null`; brakujące pola są pomijane, a zgłoszone zera zachowywane.
- `60-app-camera` odrzuca nadmiarowe klatki V4L2 przed kodowaniem, dzięki czemu strumienie kamery wewnętrznej utrzymują żądaną liczbę klatek na sekundę.
- Skrypty init zdalnego ekranu, OpenRFID, chmury, VPN i eksportera Prometheus zgłaszają `FAIL`, gdy nie da się uruchomić demona, a `extended-pkg` zgłasza błąd, gdy nie może usunąć pakietu.
- `30-feature-ssh` przechowuje `authorized_keys_root` i `dropbear_ed25519_host_key` w dostępnym tylko dla root katalogu `/oem/dropbear/` (`0700`), poza należącym do `lava` katalogiem `/oem/printer_data/`. Istniejące pliki są przenoszone jednorazowo, a stare dowiązania symboliczne `/root/.ssh/authorized_keys` przekierowywane. `authorized_keys_lava` pozostaje w `/oem/printer_data/dropbear/`. Magazyny kluczy, które nie są zwykłymi plikami, na przykład FIFO lub katalogi, są odrzucane, aby `S50dropbear` nie zawiesił się przy starcie. [Dostęp SSH](ssh_access.md) opisuje, jak ponownie wygenerować przeniesiony klucz hosta.
- Hooki usług uruchamiane jako root (`60-app-camera`, `38-feature-spoollink`, `46-feature-u1-apis` i `69-app-helixscreen`) sprawdzają, czy na ścieżkach `printer_data` nie ma dowiązań symbolicznych, i zapisują pliki konfiguracyjne atomowo przez pliki tymczasowe. Zapobiega to nadpisaniu przez dowiązanie symboliczne i wyjściu rekurencyjnego `chown` poza drzewo.
- Starszy `18_firmware_upgrade.yaml` przechowuje stan oczekującej aktualizacji w dostępnym tylko dla root katalogu `/run/firmware-upgrade` (`0700`) zamiast w `/tmp`. `export-extended-config` tworzy kopie zapasowe za pomocą `tarfile` z Pythona, pomijając twarde dowiązania między różnymi właścicielami oraz dowiązania symboliczne wskazujące poza `extended/` i `/usr/local/share/`.
- CI dla żądań scalenia uruchamia `test_init_launch.py`, `test_dropbear_keys.py` (także z oryginalnym `S50dropbear`), `test_camera_hooks.py`, `test_fps_pacer.py`, `test_moonraker_hook.py`, `test_config_backup.py` oraz zestawy `#941` sprawdzające miniatury Moonrakera w podkatalogach (`test_metadata_thumbnails_941.py` i `test_metadata_thumbnails_941_slic3rpe.py`).
- `64-app-openrfid` zawiera `OpenRFID#28`, poprawkę temperatury stołu z `OpenRFID#32` i poprawki obsługi wielu kolorów z `OpenRFID#37`. Gdy `bed_temp` nie jest ustawione, OpenTag3D używa `min_bed_temp` lub `max_bed_temp`. TigerTag zwraca temperaturę stołu zapisaną w tagu zamiast `0`. OpenSpool pomija wartości `additional_color_hexes`, które nie są listami, i uwzględnia wszystkie zdekodowane kolory przy obliczaniu skrótu dla `unique_id`.
- CI dla żądań scalenia uruchamia `spool_history_test.py`, `test_openrfid_wrapper.py`, `test_helixscreen_wifi_hook.py` i `test_multiace_config_sanitizer.sh`. Pętla testów zainstalowanego pakietu OpenRFID pomija samodzielny test wrappera.
- `48-feature-https` aktualizuje `acme.sh` do `3.1.8` i `dnspython` do `2.9.2`. `forgeu1-https` żąda kluczy `ec-384` i korzysta z etapowej rotacji kluczy `acme.sh` podczas `--issue`, dzięki czemu zaplanowane odnowienia migrują istniejące certyfikaty `ec-256` bez `--force`.
- `01-system-utils` buduje `rsync` `3.2.9` (3.2 LTS) ze źródeł z OpenSSL 3, obejmując poprawki bezpieczeństwa i ochrony danych z wersji `3.2.8` oraz `3.2.9` przy zachowaniu protokołu 31.

- `octoeverywhered` odczytuje klucz API Moonrakera we własnym procesie. Klucz nie trafia do argumentów startowych JSON, środowiska, dzienników uruchamiania ani do `syslog`. Usługa tworzy brakujący plik `octoeverywhere.conf` z uprawnieniami `0600`, odrzuca dowiązania symboliczne i przerywa uruchamianie, jeśli zapis konfiguracji usługi pomocniczej się nie powiedzie. Jeśli OctoEverywhere działał z włączonym uwierzytelnianiem Moonrakera, po aktualizacji wygeneruj nowy klucz API Moonrakera.
- `15_settings_security.yaml` przekazuje nowe hasło konta `admin` w Moonrakerze do `curl` przez standardowe wejście (`--data-binary @-`) zamiast w wierszu poleceń. `extended-config.py` otwiera pliki blokad z flagą `O_NOFOLLOW` i zamyka deskryptor w razie błędu. `S49extended-config` usuwa zerwane dowiązania symboliczne przed skopiowaniem domyślnych plików, dzięki czemu przywraca `extended2.cfg` przed odzyskiwaniem dostępu SSH przez USB.
- `30-helixscreen.sh` przed dostępem do pliku sprawdza, czy `/oem/printer_data/gui/wpa_supplicant.conf` lub którykolwiek z katalogów nadrzędnych jest dowiązaniem symbolicznym. Nadaje zapisanej konfiguracji Wi-Fi uprawnienia `0600` i nie uruchamia ponownie `wpa_supplicant`, jeśli `chmod` lub `chown` zwróci błąd.
- `S99openrfid` przekazuje ścieżkę `/var/run/openrfid.cfg` do skryptu `openrfid.py`, który zapisuje połączoną konfigurację z flagą `O_NOFOLLOW` i ustawia uprawnienia pliku na `0600`. Otwiera katalog dzienników z flagami `O_DIRECTORY | O_NOFOLLOW`, sprawdza `openrfid.log` za pomocą `fstat` i pomija dowiązania symboliczne podczas rotacji o północy oraz usuwania starych kopii zapasowych. Jeśli zapis do pliku zostanie odrzucony, komunikaty nadal trafiają do `syslog` i `stderr`.
- `OpenRFID#47` OpenRFID ponawia odczyt pustego UID do dotychczasowego limitu. Żądania odebrane podczas skanowania zachowują pełną liczbę prób.
- `#725` SpoolLink zapisuje zużycie w milimetrach dla każdej szpuli w historii zadań Moonraker (`spool_usage`). Moonraker stosuje strategię `basic` do śledzenia tego pola historii.
- `#1031` Diagnostyka SSH przez USB czeka w tle do 90 sekund na komunikat identyfikacyjny Dropbear i adres IPv4 o zasięgu globalnym na interfejsie `eth0` lub `wlan0` (z DHCP lub statyczny).
- `#1023` `#981` Firmware Config sprawdza `if_config` we własnym procesie i używa najwyżej dwóch wątków do odczytu.
- `stream-webrtc` dodaje `"iceServers": []` do ofert, aby Fluidd `v1.39.0` przekazywał kandydatów ICE otrzymanych później.
- `#553` `#1029` Poradniki opisują wszystkie pięć samodzielnych pakietów, w tym Syncthing `v2.2.0`. Wyjaśniają, jak U1 nagrywa filmy poklatkowe wbudowaną kamerą i jak `fix_timelapse` może odzyskać istniejące klatki.
- Wszystkie programy aktualizujące zachowują każdą sekcję `## Notice`. Starszy klient OTA sprawdza źródłowy adres URL oprogramowania przed pobraniem.
- Wersja samodzielnego pakietu OctoEverywhere zmienia się z `5.4.1` na `5.5.2`.
- `OpenRFID#36` OpenRFID odczytuje drugi i trzeci kolor z etykiet TigerTag.
- `OpenRFID#42` OpenRFID rozpoznaje wszystkie 18 fabrycznych typów materiałów Snapmaker, w tym `PEBA` i `TPE`.
- `#1034` Testy SpoolLink wymagają ścisłego wyszukiwania komponentów i sprawdzają, czy ponowny odczyt karty przywraca szpulę bez komponentu `spoolman` w Moonraker.

## ForgeU1 1.1.0 {#forgeu1-110}

- ForgeU1 zawiera zmiany z `upstream/develop` do rewizji `cf0fc0d8` włącznie. Zachowuje HelixScreen `1.1.6` i własnego asystenta zamiast `#1026`.
- Obraz Base `1.1.0` umożliwia wznawianie transmisji RTSP osobno dla każdego klienta i dodaje metryki Prometheus dla czterech hotendów, aktywnego narzędzia i kanałów podajników.
- Konfiguracja oprogramowania układowego i Menedżer filamentu korzystają ze wspólnego ustawienia języka w przeglądarce. Panele WWW i witryna obsługują 15 języków, w tym hebrajski. [Przewodniki offline](firmware_config.md) pozostają po angielsku. [Własne tłumaczenia ekranu dotykowego](touchscreen_translations.md) opierają się na `#1032` z projektu źródłowego.
- SpoolLink i Menedżer filamentu pobierają wyniki Spoolman strona po stronie, również powyżej 1000 szpul. OpenRFID odczytuje drugi kolor dwukolorowych tagów Bambu we właściwej kolejności bajtów (`OpenRFID#50`).
- Nieudana zmiana głowicy zeruje licznik czasu. [Inteligentne przygotowanie dyszy przy zmianie głowicy](u1_apis.md#smart-toolchange-prime) (`u1-klipper#21`), przyspieszenie wentylatora sterowników (`#932`) i szybkie chłodzenie dyszy (`#903`) wymagają ręcznego włączenia. Przed użyciem sprawdź zgodność płyty i zachowanie drukarki podczas druku.
- [Reguły urządzeń USB](data_persistence.md#usb-device-rules) wymagają osobnego włączenia i korzystają z ograniczonego formatu reguł (`#1046`, `#1047`). Zapisane sieci Wi-Fi pozostają dostępne po ponownym uruchomieniu (`#592`). Dane diagnostyczne ukrywają wartości `psk`. Wewnętrzna kamera domyślnie ustawia ekspozycję automatycznie (`#862`).
- Zainstaluj nowy obraz bazowy, aby korzystać z [HTTPS](https.md) (`#848`), [Syncthing](syncthing.md) (`#1042`) i Pushraker `0.4.9` (`#1048`). HTTPS i Syncthing są domyślnie wyłączone. Pushraker ogranicza zużycie pamięci podczas odczytu dużych plików wydruku.
- Ręczna ekspozycja kamery, zapamiętywanie sieci Wi-Fi i Ask AI również wymagają obrazu bazowego `1.1.0`. Na starszych wersjach zbieraj dane diagnostyczne w Firmware Config. Wiersz poleceń nadal używa starego filtra.
- [Zapytaj AI](assistant.md) to osobna funkcja działająca w trybie tylko do odczytu. Używa lokalnych przewodników i opcjonalnego modelu w przeglądarce. Nie uruchamia modelu na drukarce i nie zawiera kodu z `paxx12/ai-assistant`.
- Narzędzie pakujące zasoby na hoście obsługuje liczby całkowite z ustawionym najstarszym bitem i krótkie nazwy plików. Kontrole pull requestów kompilują również `extended-paxx12`.

## Zintegrowane pull requesty z projektu źródłowego {#integrated-upstream-pull-requests}

Poniższe pull requesty z projektu źródłowego zintegrowano z forkiem `develop`. Zastosowanie wszystkich poprawek Klippera, `fluidd.cfg` i Moonrakera sprawdzono w trybie próbnym na fabrycznych źródłach `2.2.0`. Przed codziennym użyciem nadal trzeba przeprowadzić testy na drukarce.

| PR | Tytuł | Uwagi |
|---|---|---|
| `#853` | `fix: do not copy stray Python caches into the image` | W [`scripts/create_firmware.sh`](../scripts/create_firmware.sh). |
| `#1025` | `OpenRFID: carry PR #49 (Moonraker subscription retry) until merged` | OpenRFID ponawia subskrypcję w Moonrakerze podczas uruchamiania. |
| `#827` | `Remote screen: proxy /screen/stream` | Zobacz [Zdalny dostęp do ekranu](remote_screen.md). |
| `#1027` | `Match the Firmware Config button by hostname and open it in a new tab` | Porównuje nazwy hostów z pominięciem portów w `topbar.js`. |
| `#993` | `Run Firmware Config read commands in a small thread pool` | Z testami jednostkowymi. |
| `#950` | `Wait for Firmware Config settings to refresh after saving` | Zachowuje potwierdzenia operacji podczas odświeżania i przerywa odczyty po przekroczeniu limitu czasu. |
| `#963` | `41-feature-generic-purifier: drop the exhaust fan M106 mapping (#706)` | Rozszerzono do `printer_v2.cfg` (`gd32h757`) i dodano testy jednostkowe. |
| `#930` | `fix(klipper): allow PCTG on a 0.2 mm nozzle` | `09_pctg_allowed_on_02_nozzle.patch` |
| `#869` | `Patch Klipper: Resume after a skipped object (u1-klipper#22)` | `10_exclude_object_manual_move.patch` |
| `#1013` | `Expire SpoolLink card cache entries after 14 days` | Zobacz [Integracja ze Spoolman](spoolman.md). |
| `#748` | `feat(spoollink): implement resilience and recovery guardrails` | Poprawia obsługę błędów HTTP i przywraca kanał po ponownym połączeniu ze Spoolman. |
| `#987` | `feat(spoollink): mirror loaded spools to Spoolman location` | Zastępuje lokalizację przy załadowaniu. Przy rozładowaniu czyści tylko `<printer> T<n>`. |
| `#999` | `SpoolLink/RFID: combined stacked changes for bulk review (#952 #954 #955 #957 #965 #967)` | Przeniesiono tylko kody podtypów OpenRFID 9–18, obsługę nieznanych podtypów oraz `2.2.0` `Gradient` (`19`). |
| `#999` (`6d5ae7e5`) | `openrfid: derive SKU from card UID` | Stała niezerowa wartość `SKU` pozwala `print_task_config` zachować zmiany szpul OpenSpool. |
| `#942` | `Add configurable RFID holder mapping` | Mapowanie uchwytów, blokowanie podglądu zmiany szpuli i zgłaszanie nieudanego restartu. |
| `#938` | `Wait for the park detector to settle before post-park/pre-pick checks` | `09_park_detector_settle.patch` |
| `#787` | `Synchronize part cooling fan (M106/M107) with the motion queue` | `09_fan_gcode_sync.patch`: zachowuje nieprzeskalowaną prędkość przy zmianach głowicy. |
| `#929` | `fix(klipper): check mixed nozzle diameters per file tool, not per head` | `09_nozzle_diameter_per_tool.patch` |
| `#989` | `Fix false Top Cover disconnect warning after Klipper restart` | Przeniesiono do `11-patch-klipper` jako `11_purifier_startup_detection.patch`. Fabryczne `2.2.0` nadal zawiera błąd. |
| `#750` | `fix(moonraker): strip unescaped quotes in slicer metadata` | Tylko poprawka Moonrakera, bez zmiany `toolchange_guard.cfg` w Klipperze. |
| `#960` | `12-patch-moonraker: fix .thumbs paths for G-code in subdirectories (#941)` | Odświeża również poprawkę miniatur `extended-afc`. |
| `#971` | `12-patch-moonraker: fix .thumbs paths for UFP thumbnails in subdirectories (sibling of #941)` | `03-metadata-thumbnail-subdir-path-cura.patch` |
| `#937` | `Add pubkey_only SSH mode and persistent SSH keys` | Klucze `root` i klucz hosta są przechowywane w `/oem/dropbear/` (przeniesione z `/oem/printer_data/dropbear/`); klucze `lava` pozostają w `/oem/printer_data/dropbear/`. Zobacz [Dostęp SSH](ssh_access.md). |
| `#891` | `Start lmd with the stock camera on an unknown [camera] internal value` | Przeniesiono na bazę `libv4l2-imposter.so`. |
| `#896` | `fix(gui): redirect DRM connector status blanking to backlight bl_power` | `14-patch-gui-screen` (`libgui-screen-fix.so`) wyłącza również odpytywanie złączy DRM. |
| `#933` | `Add Fluidd camera mods: zoom and status overlay` | Zobacz [Obsługa kamery](camera_support.md). |
| `#962` | `AFC Lite + full AFC add-on: refuse the combination that halts Klipper (#709)` | Zobacz [Kompilacja ze źródeł](development.md). |
| `#1010` | `Update multiACE to v2.01` | Zobacz [multiACE](multiace.md). |
| `#763` | `Park safely when pausing a print-by-object job` | Ponownie przeniesiono na fabryczne `2.2.0` `fluidd.cfg`: `INNER_PAUSE` omija wyższe ukończone obiekty, a `INNER_RESUME` najpierw przesuwa `XY`. |
| `#1043` | `Add a skew correction guide for extended/klipper/` | Zobacz [Korekcja odchylenia osi](skew_correction.md). |
| `#1052` | `Print start: make the start steps work from any slicer` | `02-extruders-used-from-file.patch`. Te trzy ustawienia są zablokowane podczas druku. Zobacz [Kroki na starcie wydruku](tweaks.md#print-start-steps). |
| `#1054` | `feat: add SWITCH_PRINT_EXTRUDER to move a running print to another toolhead` | Nowa nakładka `43-feature-switch-print-extruder`. Pominięto commit PR przypinający Pushraker (fork ma już `0.4.10`). Zobacz [Zmiana głowicy w trakcie druku](switch_print_extruder.md). |
| `#1056` | `Add a backup toolhead for stuck and empty spools` | Nowa nakładka `44-feature-backup-toolhead`, domyślnie wyłączona. Fork ignoruje pauzę wywołaną przez `SWITCH_PRINT_EXTRUDER` i zabezpiecza plik przywracania. Zobacz [Głowica zapasowa](backup_toolhead.md). |
| `OpenRFID#43` | `Runtime: don't drop a read request that arrives during export` | `07-runtime-keep-read-request-during-export.patch` |
| `OpenRFID#38` | `OpenSpool: read alpha as decimal number or hex string` | `08-openspool-numeric-alpha.patch` przeniesiono na bazę poprawki gradientu `05`. |

## Poprawki przygotowane dla projektu źródłowego (`wave-3`) {#upstream-targeted-fixes-wave-3}

Te gałęzie opierają się bezpośrednio na `upstream/develop` (`7a94b56a`) i zostały zintegrowane z forkiem `develop`:

| Zgłoszenie lub gałąź | Podsumowanie | Uwagi o integracji |
|---|---|---|
| `chore/helixscreen-1.1.4` | Aktualizacja dołączonego HelixScreen z `1.1.3` do `1.1.4` | Sprawdzono sumę SHA-256 i układ archiwum w `69-app-helixscreen` `extended-pkg/helixscreen` (powiązane z `#1012`/`#1021`). |
| `#977` (`fix/octoeverywhere-oom-supervision-977`) | Podniesienie limitu cgroup OctoEverywhere do `128M` i nadzór przez `fake-service --retry 5` | Zabezpiecza rotację logów, usuwa wadliwy filtr dopasowania `-u lava` w `S99cloud` i poprawia obsługę `$DIR`/`$STATE_DIR` w `octoeverywhered`. |
| `#1028` (`fix/usb-enable-ssh-1028`) | Obsługa `enable-ssh.txt` i wyzwalacza USB `enable-ssh.txt.txt` w `S49extended-config` | Ponownie włącza `[remote_access] ssh = true` przed uruchomieniem `S50dropbear`. Procedurę odzyskiwania opisano w [Konfiguracji oprogramowania układowego](firmware_config.md) i [Dostępie SSH](ssh_access.md). |
| `#986` (`fix/spoollink-direct-assign-986`) | Dodanie `POST /server/spoollink/assign` (`server.spoollink.assign`) i `status: "clear"` w Klipperze | Omija kolejkę G-code w Menedżerze filamentu. Używa awaryjnie `SET_SPOOL_ID` tylko dla `-32601`. Podczas czyszczenia nie uruchamia `FLOW_RESET_K`. |

Rozwiązano w `wave-4`: SpoolLink obsługuje teraz wartości specjalne `-` i `none` w polu `variant` Spoolman, aby jawnie ustawić pusty podtyp. Zachowuje wartość domyślną Snapmaker `Basic`, gdy formularz pozostawia `variant` puste lub ma wartość `'""'`.

## Zabezpieczenia, poprawki i przełączniki konfiguracji w etapie 4 {#wave-4-hardening-fixes-and-firmware-config-toggles}

- **Konfiguracja oprogramowania układowego**: `extended-config.py` używa parsera tolerującego nieprawidłowe dane, blokuje pliki i zapisuje je atomowo. Zaplecze WWW sprawdza pochodzenie żądań w ramach ochrony CSRF, wykonuje jedną operację naraz (`409`), chroni aktywny wydruk, obsługuje opcjonalne dane wejściowe oraz zapisuje i odtwarza kopie konfiguracji jako `.tar.gz`. Operacje działają we własnych cgroup i trwają po rozłączeniu klienta. `S49extended-config` przestaje zapętlać restarty z nośnikiem USB tylko do odczytu. Pliki dostrojenia v1 są usuwane przy `gd32h757`.
- **Działanie usług i diagnostyka**: `fake-service` ponawia uruchomienia usług z wykładniczo rosnącym odstępem, zerowanym po 60 s stabilnej pracy. Nadzoruje VPN, chmurę, zdalny ekran i eksporter Prometheus. Dodaje archiwum tar `extended-diag` z ukrytymi danymi poufnymi i panel stanu pamięci i cgroup, wykonuje `extended-pkg` atomowo z limitami czasu pobierania i odrzuca magazyny kluczy SSH będące dowiązaniami symbolicznymi.
- **Moonraker, OTA i kamera**: usuwa wyścig między `notify_klippy_ready` i `_klippy_started`, poprawia wyszukiwanie miniatur w podfolderach (również dla `extended-afc`), dodaje `fork-firmware-upgrade.py` (GitHub Releases z weryfikacją SHA-256), tryb strumienia kamery wewnętrznej i odnośniki do sterowania kamerą.
- **SpoolLink i RFID**: ogranicza liczbę kolorów do 5, przekazuje `SKU` tagu, wykonuje synchronizację lokalizacji kolejno dla każdego kanału i ponawia ją po odzyskaniu połączenia. Nie blokuje już uruchamiania Moonrakera. Dodaje ochronę przed powielonym UID (`#694`), kolory gradientowe i z kanałem alfa (`#818`), diagnostykę utraty identyfikatorów szpul (`#1003`), wartości specjalne `variant` (`#897`) i zachowanie `CARD_UID` (`#847`). Zawiera eksporter gniazda uniksowego z pull requesta OpenRFID `#45`. Menedżer filamentu oczyszcza argumenty G-code i wstrzymuje odpytywanie w ukrytych kartach.
- **Zabezpieczenia Klippera**: umożliwia konfigurowanie bezpiecznego wstrzymania druku obiekt po obiekcie, dodaje procedury cyklu życia z izolacją błędów (`print_hooks.py`), uruchamia `_CANCEL_PRINT_` po `TURN_OFF_HEATERS` i usuwa nieużywane ustawienia sterowników TMC z `tmc_autotune.cfg`.
- **CI i kompilacja**: poprawia dopasowywanie tagów w dzienniku zmian, informacje o wydaniach rolling i klucze pamięci podręcznej. Rozwiązuje komentarze w pull requestach według SHA commita, uruchamia więcej testów jednostkowych przy pull requestach, przypina `AFC-Klipper-Add-On` i dodaje `scripts/check_patches.sh` oraz `upstream_sync_check.yaml`.

### Nowe strony i przełączniki Konfiguracji oprogramowania układowego {#new-firmware-config-pages-and-toggles}

| Sekcja | Klucz lub ID | Opcja | Domyślnie |
|---|---|---|---|
| WWW | `protect_active_print` | Ochrona aktywnych wydruków (`true` / `false`) | `true` |
| WWW | `config_restore` | Przywracanie konfiguracji rozszerzonej (`true` / `false`) | `true` |
| Odzyskiwanie (operacja) | `export-extended-config` | Eksportuj kopię konfiguracji rozszerzonej (`tarfile`) | — |
| Kamera | `camera-internal-stream-mode` | Tryb strumienia kamery wewnętrznej (`webrtc` / `h264` / `mjpeg`) | `webrtc` |
| Kamera (odnośniki) | `internal-camera-controls`, `usb-camera-controls` | `/webcam/control`, `/webcam2/control` | — |
| Usługi (operacja) | `restart-cameras` | Uruchom ponownie strumienie kamery | — |
| Integracje | `fork-firmware-upgrade` | Aktualizacje oprogramowania układowego forka (GitHub) (`none` / `stable` / `rolling`) | `none` |
| Aktualizacje (operacje) | `fork-firmware-upgrade-check`, `fork-firmware-upgrade-install` | Sprawdź i zainstaluj aktualizację z GitHub Releases | — |
| Integracje | `spoolman_mirror_location` | Synchronizuj lokalizację w Spoolman (teraz widoczna, opcjonalne `PRINTER_NAME`) | `disabled` |
| Integracje | `spoolman_duplicate_uid_guard` | Ochrona przed powielonym UID (`#694`) | `true` |
| Integracje | `spoolman_extended_colors` | Rozszerzone metadane kolorów (`#818`) | `true` |
| Integracje | `spoolman_drop_logging` | Diagnostyka utraty identyfikatorów szpul (`#1003`) | `false` |
| Składniki Snapmaker | `openrfid_transport` | Transport między OpenRFID a Moonrakerem (`socket` / `http`) | `socket` |
| Preferencje druku | `pbo_safe_pause` | Bezpieczne wstrzymanie druku obiekt po obiekcie (`enabled_2mm` / `enabled_5mm` / `disabled`) | `enabled_2mm` |
| Dostosowania | `klipper_hooks` | Procedury cyklu życia Klippera (`enabled` / `disabled`) | `enabled` |
| Dostosowania | `wlan_powersave_disable` | Wyłącz oszczędzanie energii Wi-Fi (`true` / `false`) | `true` |
| Monitorowanie i diagnostyka | `service_supervisor` | Nadzór nad automatycznym restartem usług (`true` / `false`) | `true` |
| Monitorowanie i diagnostyka | `memory_status` | Rozszerzony panel stanu pamięci (`true` / `false`) | `true` |
| Stan | `memory` | Panel pamięci i cgroup (`ext/*`, `oom_kill`, `memory.peak`) | — |
| Rozwiązywanie problemów (operacja) | `collect-extended-diag` | Zbierz rozszerzone dane diagnostyczne (archiwum tar z ukrytymi danymi poufnymi) | — |

## Kontrakty `u1control`, niezależność AI od ekranu i modułowe API w etapie 7 {#wave-7-u1control-contracts-ai-screen-independence-and-modular-apis}

Schematy żądań i odpowiedzi oraz obiekty stanu Klippera opisano w [API i kontraktach ForgeU1](u1_apis.md). Wszystkie dodatki z etapu 7 mieszczą się w ścieżkach `04-modular-updates` (`U1_layer_*.tar.gz`).

- **Kontrakty**: nginx `auth_request` z `X-Api-Key`, JWT, ciasteczkiem lub tokenem jednorazowym, `block_while_printing: true` dla każdego ustawienia i każdej operacji, które restartują Klippera lub drukarkę, stan wyciągu oczyszczacza, stan SpoolLink oraz `GET /firmware-config/api/capabilities`.
- **API**: RFID z podglądem tagów NTAG213 tylko do odczytu, harmonogram wydruków, podsumowanie i wyniki kalibracji, dane o stanie drukarki, sterowanie kamerą i kontrola przed drukiem.
- **Obiekty i dostosowania Klippera**: `CHAMBER_SOAK`, `u1_pause_at_layer`, `U1_QUIET_MODE`, `u1_toolchange_stats` oraz wymagające ręcznego włączenia `phase_stepping_unlocked` i `adaptive_pa_coil`.
- **Wykrywanie wad przez AI**: działa z oboma wariantami ekranu (`25-ai-detection-guard.sh`, `17_defect_detection_webhooks_reply.patch`).

## Poprawki przeniesione z Snapmaker `u1-klipper` i `u1-moonraker` {#backported-fixes-from-snapmaker-u1-klipper-and-u1-moonraker}

| Źródłowy PR | Poprawka | Podsumowanie |
| --- | --- | --- |
| `Snapmaker/u1-klipper#39` | `18_filament_feed_phase3_duty_ramp.patch` | Zmienia `max(1.0, duty + 0.05)` na `min(1.0, duty + 0.05)`. Przy ponowieniu ładowania w fazie 3 wartość płynnie rośnie od `0.85` do `1.0`, bez skoku do `1.0`–`1.20`. |
| `Snapmaker/u1-klipper#37` | `19_flow_calibrator_keep_file_temp.patch` | Zachowuje zweryfikowaną temperaturę dyszy z pliku G-code w `FLOW_CALIBRATE`, nawet jeśli inne pole prędkości zostanie odrzucone. |
| `Snapmaker/u1-klipper#36` | `20_toolhead_max_z_status.patch` | Zgłasza `max_z_velocity` i `max_z_accel` w stanie `toolhead`, gdy są zdefiniowane w `self.kin`. |
| `Snapmaker/u1-klipper#28` | `21_exclude_object_lift_before_travel.patch` | Podnosi głowicę w osi Z przed pierwszym ruchem XY po opuszczeniu pominiętego obiektu (na bazie `#24`). |
| `Snapmaker/u1-klipper#27` | `22_print_task_config_keep_flow_on_runout.patch` | Zachowuje zmierzony współczynnik przepływu, gdy ten sam filament zostanie ponownie podany podczas pauzy spowodowanej jego brakiem. |
| `Snapmaker/u1-moonraker#14` | `09-job-state-copy-initial-print-stats.patch` | Kopiuje `result.get("print_stats", {})` przez `dict(...)`, aby zdarzenia wstrzymania i anulowania działały bez połączonego klienta WebSocket. |
| `Snapmaker/u1-moonraker#13` | `10-metadata-base-slicer-u1-parsers.patch` | Dodaje pięć brakujących atrap parsera `BaseSlicer` dla U1, aby slicery inne niż Orca, np. Cura, nie zgłaszały `AttributeError`. |
| `Snapmaker/u1-moonraker#8` | `11-cors-allow-x-request-id.patch` | Dodaje `X-Request-Id` do `Access-Control-Allow-Headers` w odpowiedziach CORS Moonrakera. |

Pominięto następujące zmiany z projektu Snapmaker: `u1-fluidd` (`1.36.2`, starsze od `v1.39.0` ForgeU1), `u1-moonraker#12` (konflikt z `extended-afc`, a `01_fix_unescaped_quotes.patch` już usuwa cudzysłowy), `u1-moonraker#11` (obecne już w fabrycznym `2.2.0`), `u1-klipper#19` i `u1-moonraker#16` (oznaczone jako przeznaczone wyłącznie do przeglądu), `u1-klipper#26` (zbiorczy pull request obejmujący 198 plików) i `u1-klipper#16` (nieprzetestowane ponowienie parkowania z ponownym bazowaniem XY).

Strony statyczne Menedżera filamentu nie mają `auth_request` w nginx, ponieważ przeglądarka podczas ładowania strony nie wysyła tokena Bearer i z `force_logins` otrzymałaby `401`. Dane nadal są przesyłane przez uwierzytelnione połączenie WebSocket Moonrakera.

## Aktualizacje aplikacji i przygotowanie wydania w etapie 5 {#wave-5-application-updates-and-release-readiness}

| Składnik | Poprzednia wersja | Nowa wersja | Uwagi |
|---|---|---|---|
| Fluidd (`62-app-fluidd`) | `v1.38.2` | `v1.39.0` | `01-sw-extended-pages.sh` obsługuje nowe `allowlist` nawigacji, dostępne wyłącznie w katalogu głównym. |
| `multiACE` (`mods/multiace`) | `v2.01` | `v2.01.1` | Wersja przedpremierowa z pilną poprawką z commita `ce7017c`. |
| `prometheus-klipper-exporter` (`67-app-monitoring`) | `9eacec28` | `7c0c8206` | Ustawia `GOTOOLCHAIN=auto`, ponieważ `go.mod` wymaga `go 1.25`. |
| `pandabreath-klipper` (`37-feature-chamber-heater`) | `2fc8c03b` | `28541550` | Zgodność z `v1.0.3` i `v1.0.4`. |
| `AFC-Klipper-Add-On` (`mods/afc`) | `9d18ca2b` | `790e74d4` | Pull request `#992` zmienia wyłącznie dokumentację. |

- [`.github/workflows/release.yaml`](../.github/workflows/release.yaml) uruchamia się dla tagów wersjonowania semantycznego lub ręcznie. Buduje `extended`, `extended-afc` i `extended-multiace`, dołącza warstwy modułowe i manifest aplikacji oraz tworzy informacje o wydaniu na podstawie [CHANGELOG.md](../CHANGELOG.md) wraz z sumami kontrolnymi.
- `extended-config.py` nadaje plikom blokad nazwy zaczynające się kropką, aby ukryć je we Fluidd.
- `extended-diag` ukrywa również klucze `auth` i dane uwierzytelniające wewnątrz adresów URL.
- `S99cloud` wymusza zakończenie cgroup OctoEverywhere, jeśli nie zamknie się w ciągu 10 s.
- `01-check-ssh-config.patch` odrzuca katalogi `.ssh` będące dowiązaniami symbolicznymi.

Rozwiązano również `#981` (brak pamięci w Konfiguracji oprogramowania układowego: pula odczytu, limit cgroup `64M` i `fake-service`), `#883` (`02-subscription-cache-exclusions.patch`), `#835` (kody podtypów `#999`) i `#792` (przełącznik **Zasilanie czytnika RFID (gniazda 3 i 4)**).

## Zmiany z projektu źródłowego, poprawki i przełączniki konfiguracji w etapie 6 {#wave-6-upstream-grabs-fixes-and-firmware-config-toggles}

- **Kompilacja i dokumentacja**: kompiluje `rsync 3.2.7` ze źródeł z OpenSSL 3 (`#970`, `#632`), dodaje kontrole wierszy shebang, zakończeń wierszy i środowiska kompilacji, atomowo zapisuje pobrane pliki w pamięci podręcznej (`#801`) oraz opisuje AllMyPrinters (`#1011`), pliki odzyskiwania (`#926`) i zgodność Wi-Fi (`#877`).
- **Klipper**: blokada Pressure Advance dla poszczególnych ekstruderów (`#745`), procentowe szerokości linii przy kalibracji przepływu i drukowaniu (`#824`), limit czasu uruchamiania oczyszczacza (`#989`), ręczna blokada i minimalna prędkość wentylatora wyciągowego (`#851`, `#895`), opcjonalne oczekiwanie na schłodzenie dla Panda Breath (`#708`, `#552`) oraz dostosowania z `#842`, `#766`, `#735` i `#913`. `14_resonance_tester_debug_shapers.patch` naprawia `TEST_RESONANCES` `TypeError`. Zmieniono inteligentną kalibrację przepływu (`#906`, `#556`), która współdzieli `[save_variables]` z `multiACE`.
- **Moonraker, uwierzytelnianie i kamera**: obsługa metadanych `#824`, alias nazwy hosta mDNS (`#975`) oraz ponowne uruchamianie i wyłączanie hosta z Fluidd przez warstwę zgodności `sudo` autorstwa Desterly (`#783`). Podczas druku te operacje są odrzucane z `409`. OctoEverywhere działa z uwierzytelnianiem WWW (`#752`). Strumienie kamery mogą wymagać logowania (`#653`). RTSP na `:8554` i `:8555` pozostaje otwarte.
- **SpoolLink i RFID**: usuwa kolizję `SET_SPOOL_ID` w `extended-afc`, obcina zbędne odstępy w nazwach materiałów i producentów (`#617`), odświeża zapisane karty ze Spoolman (`#902`), zachowuje podtyp tagu (`#366`), umożliwia przypisanie szpuli wybranej we Fluidd (`#617`) i opisuje `SPOOLMAN_CORS_ORIGIN` (`#703`). OpenRFID zyskuje kolory gradientowe OpenSpool (`#818`), materiały podporowe Bambu (`#762`) i opcjonalne czyszczenie szpuli bez tagu (`#999`). Opcjonalny zapis obsługuje tagi OpenSpool NTAG215 i NTAG216 (`#1030`).
- **System**: nazwa hosta urządzenia (`#979`), pomijanie wgrywania aktualnego oprogramowania mikrokontrolera (`#1024`), własny serwer sterujący Tailscale, np. Headscale (`#517`), i log diagnostyki SSH na USB (`#1031`).
- **Języki ekranu dotykowego**: polski, włoski i portugalski europejski (`#1007`, `#917`). Fabryczny plik binarny `gui` pozostaje bez zmian.

### Nowe ustawienia Konfiguracji oprogramowania układowego w etapie 6 {#new-wave-6-firmware-config-settings}

| Sekcja | Klucz lub ID | Opcja | Domyślnie |
|---|---|---|---|
| WWW | `host_power_actions` | Ponowne uruchamianie i wyłączanie hosta z Fluidd (`true` / `false`) | `true` |
| Dostęp zdalny | `protect_cameras` | Chroń strumienie kamery (`true` / `false`) | `false` |
| Dostęp zdalny | `vpn_login_server` | Opcjonalny adres serwera sterującego Tailscale (`LOGIN_SERVER`) | — |
| Sieć | `hostname_mode` / `hostname` | Nazwa hosta (`stock` / `auto` / `override`) | `stock` |
| Sieć | `mdns_hostname_alias` | Alias nazwy hosta mDNS (`true` / `false`) | `true` |
| Wykrywanie filamentu | `rfid_tag_writer` | Zapis tagów RFID (`true` / `false`) | `false` |
| Wykrywanie filamentu | `rfid_clear_stale` | Usuń przypisanie szpuli bez tagu (`true` / `false`) | `false` |
| Składniki Snapmaker | `gui_language` | Język ekranu dotykowego (`stock` / `pl-PL` / `it-IT` / `pt-PT`) | `stock` |
| Integracje | `skip_current_mcu_flash` | Pomiń wgrywanie aktualnego oprogramowania mikrokontrolera (`true` / `false`) | `false` |
| Integracje | `spoolman_cache_reconcile` | Czyszczenie pamięci podręcznej kart Spoolman (`true` / `false`) | `true` |
| Integracje | `spoolman_keep_tag_subtype` | Zachowaj podtyp tagu (`true` / `false`) | `true` |
| Integracje | `spoolman_fluidd_assign` | Przypisz szpulę wybraną we Fluidd (`true` / `false`) | `false` |
| Integracje | `panda_wait_cooldown` | Oczekiwanie na ostygnięcie komory z Panda Breath (`enabled` / `disabled`) | `enabled` |
| Preferencje druku | `smart_flow_calibration` | Inteligentna kalibracja przepływu (`disabled` / `enabled`) | `disabled` |
| Preferencje druku | `exhaust_manual_lock` | Ręczna blokada wentylatora wyciągowego (`disabled` / `enabled`) | `disabled` |
| Preferencje druku | `exhaust_min_speed` | Minimalna prędkość wentylatora wyciągowego (`0` / `10` / `20` / `30`) | `0` |
| Dostosowania | `host_temperature_sensor` | Czujnik temperatury płyty głównej (`disabled` / `enabled`) | `disabled` |
| Dostosowania | `z_accel` | Przyspieszenie osi Z (`stock` / `300` / `200` / `100`) | `stock` |
| Dostosowania | `idle_timeout` | Limit czasu bezczynności (`stock` / `600` / `1200` / `1800` / `3600`) | `stock` |
| Dostosowania | `gcode_arcs` | Rozdzielczość łuków (`stock` / `fine`) | `stock` |
| Dostosowania | `shaper_graphs` | Wykresy Input Shaper (`disabled` / `enabled`) | `disabled` |

### Dopracowanie etapu 6.1 i weryfikacja fabrycznego `2.2.0.262` {#wave-61-polish-and-stock-220262-verification}

- **Ochrona zasilania (`08-guard-power-during-print.patch`)**: `/machine/reboot` i `/machine/shutdown` zwracają `409`, gdy działa `systemUpgrade.sh` lub `rk_ota`, także wtedy, gdy Klipper jest niedostępny lub `protect_active_print` jest wyłączone.
- **Alias mDNS (`07-mdns-hostname-alias.patch`)**: w trybie nazwy hosta `stock` nie rejestruje `U1.local`, co zapobiega kolizjom przy kilku drukarkach. W innych trybach fabryczna nazwa `U1` wskazuje systemową nazwę hosta. Własne wartości `mdns_hostname` są zawsze rejestrowane.
- **Inteligentna kalibracja przepływu (`15_flow_calibrator_end_result.patch`)**: pomija kalibrację tylko wtedy, gdy docelowy ekstruder ma `current_k`, i zapisuje zastosowaną wartość.
- **Parsowanie NDEF (`12-add-ntag-raw-tag-access.patch`)**: ścisłe sprawdzanie działa tylko po włączeniu `[components] rfid_tag_writer`. Bez niego nadal można odczytywać starsze i sklonowane tagi.
- **Sprawdzono względem fabrycznego głównego systemu plików `2.2.0.262` (Docker, bez drukarki)**: pliki nazw hostów, `matplotlib 3.8.2`, `systemUpgrade.sh`, `nginx -t` z wszystkimi czterema chronionymi lokalizacjami kamery, kompilację `rsync 3.2.7` pod fabrycznym programem ładującym oraz poprawki `41-feature-generic-purifier` na `printer.cfg` i `printer_v2.cfg`.

## Synchronizacja z projektem źródłowym (`5f58921a`) i aktualizacje dołączonych aplikacji {#upstream-sync-5f58921a-and-bundled-app-updates}

- **Scalono `upstream/develop` (`5f58921a`)**: zawiera `Update HelixScreen to v1.1.4 (#1035)`.
- **HelixScreen `1.1.6`** (po `1.1.5`): obsługuje brak filamentu w U1, dodaje wybór głowicy na ekranie głównym i poprawia obsługę długiego pomiaru siatki stołu oraz ponawianie połączeń.
- **`prometheus-klipper-exporter` `v0.18.0`** (`61658f12`): dodaje opcjonalny moduł `snapmaker_purifier` do pomiarów górnej pokrywy.
- **Mainsail `v2.20.0` (`#1039`)**: przenosi zmiany z `1f26f66b`.
- **DragonBreath `v1.1.22`**: przywraca fabryczną krzywą temperatury NTC (usuwa odchylenie ok. 2°C) i filtruje pojedyncze skoki odczytu ADC PTC medianą z 3 próbek.
- **Komunikaty zapisu tagów RFID (`#1030`)**: przenosi zmiany z `01f49801`. `FILAMENT_TAG_PEEK` zgłasza brak tagu i błędy odczytu w konsoli, bez wyjątków na ekranie U1. `FILAMENT_TAG_WRITE` czeka na sprawdzenie tagu do `30 s`.
- **Obsługa odczytu NTAG213 (`#1033`)**: `13-read-ntag213.patch` zatrzymuje się na stronie 45, chyba że tag zgłasza NTAG215 lub NTAG216. Zobacz [Obsługa RFID](design/rfid.md).
- **Usuwanie przypisania szpuli bez tagu w SpoolLink (`#1034`)**: **Usuń przypisanie przy braku tagu** (`[spoolman] clear_missing_card`, domyślnie `true`).
- **Dokumentacja odzyskiwania po wgrywaniu (`#1037`)**: przenosi zmiany z `37437566` do [Przewodnika instalacji](install.md).
- **Klucze hosta SSH (`30-feature-ssh`)**: odrzuca klucz hosta Ed25519 będący dowiązaniem symbolicznym i wymusza `root:root` oraz `0600`.
- **Aktualizacje oprogramowania układowego wyłącznie z forka**: kompilacje i procedura rozruchowa odrzucają serwery lustrzane projektu źródłowego. `fork_upgrade` ma domyślną wartość `auto`. Zobacz [Aktualizacja oprogramowania układowego](firmware_upgrade.md).
- **Modułowe aktualizacje oprogramowania układowego z oddzielnymi warstwami (`04-modular-updates`)**: montowanie warstw tylko do odczytu przy dokładnej zgodności `BASE_VERSION`, nadpisywanie wyłącznie danych aplikacji, wycofanie po 2 niepotwierdzonych rozruchach i czyszczenie podczas odzyskiwania z USB. Zobacz [Modułowe aktualizacje oprogramowania układowego](modular_updates.md).

## Interfejs Snapmaker U1 Studio, pomoc offline i motywy Fluidd oraz Mainsail {#snapmaker-u1-studio-ui-offline-help-docs-and-fluiddmainsail-themes}

- Przebudowano [Konfigurację oprogramowania układowego](firmware_config.md). Zmiany obejmują jasną i ciemną paletę U1 Studio, responsywny pasek nawigacji, paletę poleceń (`/` lub `Ctrl+K`/`⌘K`), karty danych (System, Sieć, Zużycie eMMC, Pamięć), filtry zmienionych ustawień i kategorii, schemat zamiany uchwytów RFID `T0–T3` oraz panel wykonywania operacji z licznikiem czasu i logiem na żywo.
- Dodano dokumentację offline. `scripts/build_docs_bundle.py` pakuje ją do `docs-bundle.json` (przewodniki operatora i pełny indeks) oraz `docs-reference.json` (dokumentacja programistyczna i projektowa ładowana na żądanie). Renderer Markdown używa wyłącznie DOM i chroni przed XSS. Wyświetla dokumentację w widoku **Pomoc i dokumentacja** oraz w kontekstowym panelu pomocy.
- Dodano motywy U1 Studio dla Fluidd i Mainsail (`[web] theme`: `u1-dark`, `u1-light` lub `stock`, domyślnie `u1-dark`). Przycisk zatrzymania awaryjnego pozostaje intensywnie karmazynowy dla zachowania kontrastu. Nadal działają nadpisania użytkownika `.theme/` i `.fluidd-theme/`. Obie aplikacje używają logo `u1.svg` z czterema głowicami.

## Znane problemy projektu źródłowego `2.2.0` {#known-220-upstream-issues}

- **Utrata połączenia HelixScreen (`#1012`, `#1021`)**: otwarte zgłoszenia w projekcie źródłowym opisują rozłączanie się HelixScreen (`disconnected`) lub brak połączenia i aktualizacji w kompilacjach rolling `2.2.0` (`v2.2.0-paxx12-develop-f312e3a`, `v2.2.0-paxx12-develop-12cdc9c`). Etap 4 dodaje `03-fix-klippy-ready-state.patch` w `12-patch-moonraker`, aby usunąć wyścig `notify_klippy_ready` / `_klippy_started` ujawniający `startup` podczas powiadomień o gotowości. Przed włączeniem `gui: helixscreen` sprawdź HelixScreen na drukarce.
- **Okresowa utrata połączenia sieciowego (zgłoszenia `#973`)**: kilku użytkowników zgłosiło rozłączanie Wi-Fi lub sieci co 2–3 minuty oraz skoki czasu odpowiedzi ping powyżej `3000 ms` w kompilacjach `2.2.0.262`. Inni zgłaszali prawidłowe połączenie. Przed długimi wydrukami sprawdź stabilność połączenia na docelowej drukarce.
- **Dostosowania TMC i kompensacja drgań silników (nieprzetestowane)**: `32-feature-klipper-tweaks` (`tmc_autotune.cfg` i `tmc_current.cfg`) nadpisuje parametry sterowników TMC2240/TMC2209 na płytach głównych z TMC. Funkcja jest ukryta na płytach `gd32h757`. Zobacz [Dostosowania Klippera](tweaks.md) i [Wersje drukarki](design/printer_versions.md). Współdziałania tych ustawień z kompensacją drgań silników `2.2.0` nie sprawdzono na sprzęcie.
- **Wykrywanie nagromadzenia filamentu z `[camera] internal: paxx12` (nieprzetestowane)**: gdy `[camera] internal` ma wartość `paxx12`, `60-app-camera` uruchamia `lmd` z `libv4l2-imposter.so` (`1920x1080` NV12 przez `/tmp/capture-mipi-raw.sock` i `/dev/video11`). Fabrycznego wykrywania nagromadzenia filamentu `2.2.0` nie sprawdzono z usługą `paxx12` zastępującą kamerę.

## Lista kontroli bezpieczeństwa drukarki {#printer-safety-verification-checklist}

Wykonaj te kontrole na drukarce testowej przed codziennym używaniem kompilacji forka.

### Kontrole oczekujące dla wersji 1.2.0 {#pending-120-checks}

- Sprawdź przeniesienie kluczy SSH i logowanie po ponownym uruchomieniu. Przed powrotem do wersji `1.1.0` przygotuj inny sposób logowania, ponieważ ta wersja szuka kluczy w poprzedniej lokalizacji.
- Zmierz liczbę klatek na sekundę kamery wewnętrznej. Po zapisaniu ustawień Wi-Fi sprawdź, czy tylko `root` ma dostęp do `/oem/.hook-tmp` i czy po ponownym uruchomieniu połączenie Wi-Fi zostaje przywrócone.

### Kontrole oczekujące dla wersji 1.1.0 {#pending-110-checks}

Te kontrole wymagają zgody operatora i fizycznej drukarki. Lokalne testy ani emulacja ich nie potwierdzą.

- Sprawdź logowanie do Fluidd, chronione kamery, zdalny ekran i Konfigurację oprogramowania układowego przy uruchomionym i zatrzymanym Moonrakerze. Potwierdź odzyskiwanie dostępu HTTPS oraz uwierzytelnianie klientów.
- Zainstaluj aktualizację modułową na starszym obrazie bazowym. Sprawdź potwierdzanie aktualizacji, wycofanie po nieudanym rozruchu, odzyskiwanie z USB, ponowne łączenie z Wi-Fi i uprawnienia urządzeń USB.
- Porównaj czasy zmiany głowicy po nieudanej zmianie. Sprawdź przygotowanie dyszy, temperaturę precyzyjnego bazowania Z, wycieranie, przepłukiwanie, inteligentną kalibrację przepływu i przywracanie ustawień wentylatora po zakończeniu i anulowaniu wydruku.
- Sprawdź chłodzenie sterowników na obsługiwanych płytach, ręczne ustawienie ekspozycji kamery, wykrywanie filamentu nagromadzonego wokół dyszy, języki ekranu dotykowego i ponowne łączenie HelixScreen.
- Zapisz szczytowe zużycie pamięci w spoczynku i podczas drukowania przy transferach Syncthing. Porównaj zużycie pamięci drukarki z włączoną i wyłączoną funkcją Zapytaj AI. Osobno zmierz zużycie pamięci przeglądarki.

### Wgrywanie oprogramowania mikrokontrolerów {#mcu-flashing}

- Potwierdź, że docelowy profil kompiluje się bez nieścisłych dopasowań ani odrzuconych fragmentów poprawek (`./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin` i każdy profil moda).
- Zachowaj na nośniku USB FAT32 sprawdzony obraz fabryczny lub wcześniejszy obraz `.bin` do odzyskiwania.
- Po aktualizacji lokalnej z USB sprawdź, czy `mcu0` i wszystkie podłączone mikrokontrolery głowic (`head0`–`head3`) zgłaszają oczekiwane wersje. Potwierdź, że Klipper osiąga stan `ready` bez błędów `check-restore` w czasie rozruchu.

### Ruch {#motion}

- Sprawdź bazowanie `G28` oraz odkładanie i pobieranie wszystkich czterech głowic. Zwróć uwagę na fałszywe błędy czujnika zaparkowania (`#938`).
- Przetestuj pauzę i wznowienie po pominięciu obiektu (`#869`). Osobno sprawdź prześwit przy pauzie i wznowieniu druku obiekt po obiekcie, gdy wysoki obiekt jest już wydrukowany (`#763`).
- Jeśli włączasz `tmc_autotune.cfg` lub `tmc_current.cfg` na płytach głównych TMC, wykonaj krótkie wydruki. Sprawdź, czy przy kompensacji drgań `2.2.0` nie występują zgubione kroki, przesunięcia warstw, nietypowy hałas ani nagrzewanie silników. Potwierdź, że płyty główne `gd32h757` nie wczytują konfiguracji TMC.

### Temperatura i wentylatory {#thermal-and-fans}

- Sprawdź dokładność odczytu temperatury stołu i hotendu przy temperaturze otoczenia i temperaturze zadanej. Potwierdź, że `Heated Bed Type` (`Stock` lub `R3men Graphite Bed`) odpowiada zamontowanemu sprzętowi.
- Sprawdź zmiany prędkości wentylatora chłodzenia wydruku i czasy `M106`/`M107` przy zmianach głowicy (`#787`).
- Sprawdź `[fan_generic exhaust_fan]` i `[fan_generic circulation_fan]` (`#963`) oraz wykrywanie górnej pokrywy przy ponownych uruchomieniach Klippera (`#989`).

### Warunki rozpoczęcia druku {#print-start-gating}

- Prześlij pliki G-code w podkatalogach, w tym pliki z cudzysłowami w metadanych filamentu ze slicera i z miniaturami UFP. Sprawdź, czy miniatury i parametry rozpoczęcia druku są poprawnie odczytywane (`#750`, `#960`, `#971`).
- Sprawdź kontrolę różnych dysz (`#929`) i dopuszczenie PCTG w `0.2 mm` (`#930`) dla oczekiwanych przypisań głowic.
- Potwierdź, że `afc-lite` i pełnego moda `afc` nie można włączyć jednocześnie (`#962`). Sprawdź, czy [Procedury druku Klippera](klipper_hooks.md) uruchamiają się przy `PRINT_START`, `PRINT_END` i `CANCEL_PRINT`.

### Utrata dostępu SSH {#ssh-lockout}

- Przed przełączeniem na tryb `pubkey_only` (`#937`) sprawdź działanie dotychczasowego logowania SSH jako root i trwałe zapisanie kluczy publicznych.
- Sprawdź logowanie kluczem w nowej sesji terminala przed zamknięciem aktywnej sesji root.
- Potwierdź dostęp do [Konfiguracji oprogramowania układowego](firmware_config.md) przez HTTP na wypadek konieczności użycia `Reset Extended to Defaults`.

### Ekran {#display}

- Kilka razy uśpij i wybudź fabryczny ekran dotykowy. Potwierdź, że fizyczny ekran LCD wznawia pracę bez czarnego ekranu i błędów DRM/IOMMU (`#896`).
- Sprawdź, czy [Zdalny dostęp do ekranu](remote_screen.md) (`/screen/stream`, `#827`) wyświetla i odświeża obraz przy włączonym i wyłączonym podświetleniu fizycznego ekranu.
- Podczas testowania HelixScreen monitoruj stan połączenia z Moonrakerem i Klipperem między restartami i podczas bezczynności (`#1012`, `#1021`). Pozostaw `[camera] internal` ustawione na `paxx12` lub `snapmaker`, aby wystartowało `lmd`.

### Identyfikacja filamentu {#filament-identity}

- Sprawdź, czy wszystkie cztery gniazda podajnika wykrywają fabryczne tagi Snapmaker i tagi OpenRFID po rozruchu i ponownym uruchomieniu Klippera (`#1025`). Sprawdź kolejność fizycznych uchwytów i zachowanie przy ich zamianie (`#942`).
- Sprawdź dekodowanie podtypów Snapmaker (kody `#999` od 9 do 18, `Gradient` = 19 oraz użycie `Basic` dla nieznanego podtypu).
- Jeśli korzystasz ze Spoolman, sprawdź wygasanie kart w pamięci podręcznej po 14 dniach (`#1013`), wznowienie działania po restarcie Spoolman (`#748`) i synchronizację lokalizacji załadowanej szpuli (`#987`).
