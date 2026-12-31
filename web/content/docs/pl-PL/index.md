---
title: "ForgeU1"
---

# ForgeU1 {#forgeu1}

[![Najnowsze wydanie](https://img.shields.io/github/v/release/bloodf/ForgeU1)](https://github.com/bloodf/ForgeU1/releases/latest) [![Wydanie wstępne](https://img.shields.io/github/v/release/bloodf/ForgeU1?include_prereleases&label=pre-release)](https://github.com/bloodf/ForgeU1/releases)

[ForgeU1](https://github.com/bloodf/ForgeU1) to modułowe oprogramowanie układowe o otwartym kodzie źródłowym dla czterogłowicowej drukarki 3D Snapmaker U1, oparte na fabrycznym `2.2.0.262`. Dokumentacja jest dostępna na stronie [forgeu1.vercel.app](https://forgeu1.vercel.app).

ForgeU1 to fork [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware) na licencji `GPL-3.0-or-later`. ForgeU1 jest niezależnym projektem i nie jest powiązany ze Snapmakerem.

![Konfigurator oprogramowania układowego ForgeU1 Studio](screenshots/firmware-config.png)

> **Ostrzeżenie**: Zainstalowanie niestandardowego oprogramowania układowego nie powoduje automatycznej utraty gwarancji. Gwarancja nie obejmuje jednak szkód spowodowanych jego instalacją lub użyciem ani szkód, które można im przypisać. Używasz na własne ryzyko. Szczegóły opisano w [warunkach użytkowania Snapmaker](https://www.snapmaker.com/terms-of-use).
>
> Niestandardowe oprogramowanie układowe jest przeznaczone dla osób z odpowiednią wiedzą techniczną. Przed rozpoczęciem upewnij się, że rozumiesz konsekwencje.

## Pierwsze kroki {#getting-started}

### Instalacja {#installation}

Pobierz oprogramowanie z [wydań ForgeU1](https://github.com/bloodf/ForgeU1/releases). Przeczytaj [informacje o wydaniu](https://github.com/bloodf/ForgeU1/releases/latest) i postępuj według [instrukcji instalacji](install.md).

Otwórz **Pomoc i dokumentacja** w [Konfiguracji oprogramowania układowego](firmware_config.md), aby czytać angielskie instrukcje bez dostępu do sieci. Witryna, panel konfiguracji i Menedżer filamentu obsługują 15 języków.

### Wtyczki uzupełniające {#companion-plugins}

Korzystaj z ForgeU1 z narzędziami [U1 Control (`u1control`)](https://github.com/bloodf/u1control), [Spooler](https://github.com/bloodf/spooler), [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator), [Embedder](https://github.com/bloodf/embedder), [Orca Organizer](https://github.com/bloodf/orca_organizer), [Spoolancer](https://github.com/bloodf/spoolancer) i [PeekForge](https://github.com/bloodf/peekforge). Zobacz [Wtyczki i narzędzia uzupełniające](plugins.md).

### Kompilacja ze źródeł {#building-from-source}

Instrukcje dla Dockera znajdziesz w [przewodniku kompilacji](development.md). Witryna dokumentacji Next.js dla Vercel używa `web/`.

## Społeczność {#community}

Dołącz do [serwera Snapmaker na Discordzie](https://discord.com/invite/snapmaker-official-1086575708903571536) i odwiedź kanał **#u1-printer**, aby skontaktować się z innymi użytkownikami ForgeU1, wymienić się doświadczeniami i uzyskać pomoc.

## Funkcje {#features}

**WWW, API i konfiguracja:**

- [Konfiguracja oprogramowania układowego](firmware_config.md) - Dostosuj ForgeU1 przez interfejs WWW U1 Studio, korzystając z dokumentacji offline lub pliku `extended2.cfg`
- [Interfejsy API i kontrakty ForgeU1](u1_apis.md) - Uzgadnianie możliwości, API do obsługi RFID, kamer, stanu i AI, harmonogram druku, stabilizacja temperatury, tryb cichy i kontrole wstępne
- [Rozdzielone aktualizacje modułowe](modular_updates.md) - Aktualizuj warstwy rozszerzone (ok. 8–15 MB) i samodzielne aplikacje bez ponownego wgrywania bazowego `.bin`
- [Fluidd lub Mainsail](firmware_config.md#web) (do wyboru) - Wybierz preferowany interfejs WWW z motywami Snapmaker U1 Studio
- [Kanały aktualizacji oprogramowania układowego](firmware_upgrade.md) - Aktualizuj bezpośrednio z GitHub Releases ForgeU1 z weryfikacją SHA-256
- [Nazwa hosta drukarki](hostname.md) - Ustaw nazwę hosta używaną w DHCP i lokalnym DNS na podstawie nazwy drukarki lub własnej wartości
- [Wtyczki i narzędzia uzupełniające](plugins.md) - Wtyczki OrcaSlicer, sprzęt i narzędzia komputerowe dla ForgeU1

**Kamery i multimedia:**

- [Obsługa kamer](camera_support.md) - Obsługa kamer z akceleracją sprzętową i strumieniowaniem WebRTC z kamer wbudowanych i USB
- [Zdalny ekran](remote_screen.md) - Zdalnie wyświetlaj ekran drukarki i steruj nim, z opcjonalnym trybem samego podglądu
- [Interfejs dotykowy HelixScreen](helixscreen.md) - Zastąp fabryczny interfejs dotykowy niezależnym interfejsem HelixScreen dla Klippera
- [Tłumaczenia ekranu dotykowego](touchscreen_translations.md) – wybierz język polski, włoski lub portugalski albo prześlij własne tłumaczenie
- [HTTPS](https.md) – skonfiguruj certyfikaty serwera i opcjonalne uwierzytelnianie klienta
- [Syncthing](syncthing.md) – synchronizuj wybrane katalogi z zaufanymi urządzeniami
- [Zapytaj AI](assistant.md) – sprawdzaj stan drukarki i wyszukuj lokalne instrukcje z opcjonalnym modelem przeglądarki
- Obsługa filmów poklatkowych - Nagrywaj filmy poklatkowe z druku z automatycznym czyszczeniem plików
- [Narzędzie do odzyskiwania filmów poklatkowych](https://github.com/horzadome/snapmaker-u1-timelapse-recovery) - Odzyskuj filmy poklatkowe, których nie można odtworzyć

**Dostosowywanie Klippera:**

- [Własne pliki dołączane przez Klippera i Moonrakera](klipper_includes.md) - Dodawaj własne pliki konfiguracyjne przez Fluidd lub Mainsail
- [Makra cyklu druku Klippera](klipper_hooks.md) - Reaguj na `PRINT_START`, `PRINT_END` i `CANCEL_PRINT` bez modyfikowania fabrycznych makr
- [Korekcja nieprostopadłości](skew_correction.md) - Koryguj odchylenie osi X i Y od kąta prostego za pomocą `skew_correction` w Klipperze i makra cyklu druku
- [Dostosowania Klippera](tweaks.md) - Eksperymentalne [optymalizacje sterowników TMC](tweaks.md#tmc-autotune), [zmniejszony prąd](tweaks.md#tmc-reduced-current), [wybór stołu grzewczego](tweaks.md#heated-bed-type) i [przetwarzanie obiektów do siatki adaptacyjnej](tweaks.md#object-processing-for-adaptive-mesh)
- [Warstwa AFC-Lite](afc-lite.md) - Eksperymentalna warstwa zgodności interfejsu AFC dla Fluidd i Mainsail
- [Anycubic ACE przez multiACE](multiace.md) - Eksperymentalna obsługa Anycubic ACE w profilu wydania `extended-multiace`
- [Grzałka komory Panda Breath](panda_breath.md) - Integracja grzałki komory o mocy 300 W i filtra powietrza BIQU Panda Breath przez `heater_generic` w Klipperze
- [Podajniki filamentu](filament_feeders.md) - Wybór układu podajników, w tym dłuższego wstępnego wsuwania filamentu dla [BIQU PopStation mini](filament_feeders.md#biqu-popstation-mini), bez ręcznej edycji `filament_feed.py` ani `printer.cfg`
- [Ominięcie uszkodzonej głowicy](faulty_toolhead.md) - Tymczasowo pomija jeden uszkodzony termistor głowicy, aby nadal można było używać pozostałych głowic
- [Zmiana głowicy w trakcie druku](switch_print_extruder.md) - Ręcznie przenieś trwający druk na inną głowicę za pomocą `SWITCH_PRINT_EXTRUDER`
- [Głowica zapasowa](backup_toolhead.md) - Kontynuuj druk inną głowicą, gdy szpula się zablokuje lub skończy
- [Obsługa tagów RFID filamentu](design/rfid.md) - Obsługuje NTAG213/215/216 w [formacie OpenSpool](design/openspool.md)
- [Alternatywne wykrywanie filamentu](design/rfid.md#enabling-openrfid) - Alternatywne metody wykrywania z rozszerzoną obsługą szpul i tagów od Bambu, Creality, Anycubic i innych producentów
- [Integracja Spoolman](spoolman.md) - Automatyczna synchronizacja danych filamentu i śledzenie szpul przez Spoolman, rozpoznawanie szpul według ID lub UID karty RFID oraz [aplikacje społeczności](spoolman.md#apps) do oznaczania i powiązywania szpul
- [Konfiguracja tagów NFC i Spoolman](nfc_spoolman_setup.md) - Przewodnik krok po kroku po oznaczaniu szpul i śledzeniu ich w Spoolman

**Monitorowanie i powiadomienia:**

- [Monitorowanie](monitoring.md) - Integracja z Prometheus, Home Assistant, DataDog i innymi systemami monitorowania
- [Powiadomienia push](notifications.md) - Powiadomienia o druku, postępie i błędach ze zdjęciami z kamery i kodami błędów przez [ntfy](https://ntfy.sh), Gotify, [Pushover](https://pushover.net), Telegram, Discord, e-mail lub webhook. Ustawienia w konfiguracji oprogramowania układowego
- Powiadomienia Moonraker Apprise - Wysyłaj powiadomienia o druku do Discorda, Telegrama, Slacka i ponad 90 innych usług ([własne mechanizmy powiadomień](https://github.com/noon92/pushraker/blob/main/docs/guide.md#configuration-file))

**Dostęp zdalny:**

- [Dostęp zdalny przez VPN](vpn.md) - Bezpieczny dostęp zdalny przez Tailscale
- [Dostęp zdalny przez chmurę](cloud.md) - Usługa dostępu zdalnego do drukarek 3D przez chmurę

## Pomoc {#support}

Zgłaszaj [problemy z ForgeU1](https://github.com/bloodf/ForgeU1/issues) na GitHubie. Listę współtwórców wydania znajdziesz w [`HEROES.md`](https://github.com/bloodf/ForgeU1/blob/develop/HEROES.md).
