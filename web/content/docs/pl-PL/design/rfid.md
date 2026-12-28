---
title: "Format RFID i budowa czytnika"
---

# Format RFID i budowa czytnika {#rfid-format--reader-design}

Snapmaker U1 automatycznie wykrywa właściwości filamentu, odczytując tagi RFID na szpulach. Tagi są odczytywane podczas ładowania filamentu do podajnika, a dane są czyszczone po wyjęciu filamentu.

**Obsługa przez oprogramowanie układowe:**
- **Fabryczne:** Mifare Classic 1K z zastrzeżonym formatem Snapmaker
- **Rozszerzone:** obsługuje własne tagi za pomocą OpenSpool, OpenRFID lub czytników zewnętrznych

Format danych OpenSpool i wykaz pól znajdziesz w sekcji [Format OpenSpool](openspool.md).

## Czytniki {#readers}

Formaty rozpoznawane przez poszczególne systemy wykrywania i czytniki.

| Czytnik | Autor | Sprzęt | Snapmaker | OpenSpool | Bambu | Creality | Anycubic | Elegoo | Qidi | OpenTag3D | TigerTag | SpoolEase | SpoolLink | Wsparcie |
|--------|--------|----------|-----------|-----------|-------|----------|----------|--------|------|-----------|----------|-----------|-----------|---------|
| Snapmaker (wbudowany, domyślny) | [Snapmaker](https://github.com/Snapmaker) | Wewnętrzny | ✅ | ✅ | – | – | – | – | – | - | – | – | ✅ | — |
| [OpenRFID](https://github.com/suchmememanyskill/OpenRFID) | [suchmememanyskill](https://github.com/suchmememanyskill) | Wewnętrzny | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | — |
| Zewnętrzny, wasikuss: [snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | Zewnętrzny, ESP32-C3 + PN532 | – | ✅ | – | – | – | - | – | – | – | – | – | — |
| Zewnętrzny, baze: [snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | Zewnętrzny, ESP32-C3 + PN532, wgrywanie z przeglądarki, [obudowa do wydrukowania](https://www.printables.com/model/1637071-remote-nfc-rfid-reader-for-snapmaker-u1) | – | ✅ | – | – | - | – | – | – | – | – | ✅ | — |

**Uwagi:**

- **SpoolLink** oznacza, że czytnik przekazuje UID tagu do drukarki nawet wtedy, gdy
  nie może odczytać danych tagu, np. z powodu nieznanego formatu, szyfrowania lub braku danych. [SpoolLink](../spoolman.md#apps) może wtedy rozpoznać szpulę po UID.
- Bambu i Creality wymagają podania kluczy szyfrowania. Zobacz
  [Konfigurację szpul Bambu i Creality](#enabling-openrfid) poniżej.
- Czytniki zewnętrzne znajdują się poza drukarką, np. na pojemniku do przechowywania filamentu,
  i zgłaszają tagi do U1 przez sieć. Aby użyć takiego czytnika, ustaw system wykrywania RFID na **Zewnętrzny**. Licencje: wasikuss MIT, baze CC BY-NC 4.0.

## Aplikacje {#apps}

Aplikacje społeczności do tworzenia i zapisywania tagów filamentu. Najszybciej zapiszesz tag za pomocą PrintTag-Web. Otwórz aplikację w Chrome na Androidzie, wpisz dane filamentu i przyłóż tag NTAG215 lub NTAG216 do telefonu. Działa też dowolna aplikacja zapisująca NDEF z danymi JSON (typ MIME `application/json`).

| Aplikacja | Autor | Platforma | Odczyt | Zapis | Tagi producentów | Kod źródłowy | Wsparcie |
|-----|--------|----------|-------|--------|--------------|--------|---------|
| [U1-RFID](https://github.com/DnG-Crafts/U1-RFID) | [DnG-Crafts](https://github.com/DnG-Crafts) | Android ([Google Play](https://play.google.com/store/apps/details?id=dngsoftware.u1rfid)) | OpenSpool | OpenSpool ze wszystkimi rozszerzonymi polami U1 | – | [GitHub](https://github.com/DnG-Crafts/U1-RFID) (kod źródłowy) | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)) | OpenSpool | OpenSpool | Bambu, Snapmaker, QIDI, Anycubic, Elegoo, Creality | [GitHub](https://github.com/ni4223/SpoolPainter) (GPL-3.0) | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![USA](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![UE](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![Cały świat](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Kod polecenia Snapmaker: `ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS ([beta w TestFlight](https://testflight.apple.com/join/Y4BmejQk) lub kompilacja ze źródeł) | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE. Dla Mifare Classic i nierozpoznanych tagów tylko UID | OpenSpool, OpenTag3D, ELEGOO, Anycubic ACE | ELEGOO, OpenTag3D, Anycubic ACE | [GitHub](https://github.com/marko-p/SpoolKid) (AGPL-3.0) | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) [![Wesprzyj](https://img.shields.io/badge/Sponsor-EA4AAA?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/marko-p) |
| [Aplikacja OpenSpool](https://github.com/spuder/OpenSpoolMobile) | [spuder](https://github.com/spuder) | Android, iOS | OpenSpool (podstawowe pola) | OpenSpool (podstawowe pola) | – | [GitHub](https://github.com/spuder/OpenSpoolMobile) (kod źródłowy) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://www.buymeacoffee.com/openspool) |
| [PrintTag-Web](https://printtag-web.pages.dev) | [paxx12](https://github.com/paxx12) | Android (Chrome, Web NFC) | OpenSpool, OpenPrintTag | OpenSpool, OpenPrintTag | – | [GitHub](https://github.com/paxx12/PrintTag-Web) (kod źródłowy) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/paxx12) |
| [NFC Tools](https://www.wakdev.com/en/apps/nfc-tools.html) | [wakdev](https://github.com/wakdev) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.wakdev.wdnfc)), iOS ([App Store](https://apps.apple.com/us/app/nfc-tools/id1252962749)) | OpenPrintTag, OpenTag3D, OpenSpool, dowolny NDEF | OpenPrintTag, OpenTag3D, OpenSpool, dowolny NDEF | – | Kod zamknięty | — |
| [TigerTag Studio Manager](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) | TigerSystem | Windows, macOS, Linux (komputer, zalecany czytnik NFC USB ACR122U) | TigerTag | TigerTag | – | [GitHub](https://github.com/TigerTag-Project/TigerTag-Studio-Manager) (MIT) | — |
| [TigerTag Connect](https://tigertag.io/) | TigerSystem | Android ([Google Play](https://play.google.com/store/apps/details?id=com.tigertag.connect)), iOS ([App Store](https://apps.apple.com/us/app/tigertag-rfid-connect/id6745437963)) | TigerTag | TigerTag | – | Kod zamknięty | — |
| [SpoolSense na iOS](https://spoolsense.org/) | SpoolSense | iOS ([App Store](https://apps.apple.com/us/app/spoolsense-nfc-filament-tags/id6789256550)) | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag | - | Kod zamknięty | - |
| [SpoolFlux](https://spoolflux.dingdongclick.de/) | SpoolFlux | iOS ([App Store](https://spoolflux.dingdongclick.de/)) | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag, Anycubic ACE | OpenPrintTag, OpenTag3D, OpenSpool, TigerTag, Anycubic ACE | - | Kod zamknięty | - |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS ([App Store](https://apps.apple.com/us/app/filaspool/id6762657898)), Android ([Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)) | OpenSpool, OpenPrintTag, OpenTag3D | OpenSpool, w tym `spool_id` i `subtype` | – | Kod zamknięty | — |

**Uwagi:**

- U1 może odczytywać własne tagi tylko z ForgeU1 lub rozszerzonym oprogramowaniem projektu nadrzędnego.
- PrintTag-Web wymaga Chrome na Androidzie (API Web NFC). Nie odczytuje ani nie
  zapisuje tagów na iOS, w Chrome na komputerze ani w innych przeglądarkach.
- Użyj **NFC Tools**, aby sprawdzić typ i rekordy NDEF istniejącego tagu.
- Aplikacje wiążące tagi ze szpulami w Spoolmanie wymieniono w sekcji
  [Integracja ze Spoolmanem](../spoolman.md#apps).

## Włączanie OpenRFID {#enabling-openrfid}

OpenRFID jest alternatywą dla wbudowanego wykrywania tagów filamentu Snapmaker i bazuje na projekcie [OpenRFID](https://github.com/suchmememanyskill/OpenRFID). Dodaje obsługę oznaczonych szpul wielu producentów.

Aby je włączyć, otwórz [Konfigurację oprogramowania układowego](../firmware_config.md), przejdź do **Komponenty Snapmaker → Wykrywanie filamentu** i wybierz **OpenRFID** lub **OpenRFID (wymuś producenta Generic)**.

- **OpenRFID** – filament jest rozpoznawany według marki i rodzaju. Snapmaker Orca ukrywa szpule, których nie rozpoznaje.
- **OpenRFID (wymuś producenta Generic)** – działa jak OpenRFID, ale oznacza szpule jako Generic, więc Snapmaker Orca zawsze je pokazuje.
- **Zewnętrzny** – wyłącza wbudowane czytniki, co przydaje się przy używaniu [czytników zewnętrznych](#readers).

| System | Domyślnie włączony | Uwagi |
|--------|-------------------|---------|
| Bambu | Nie | Wymaga dodatkowej konfiguracji (zobacz poniżej) |
| Creality | Nie | Wymaga dodatkowej konfiguracji (zobacz poniżej) |
| Anycubic | Tak | - |
| Snapmaker | Tak | - |
| Elegoo | Nie | Odczyt szpul Elegoo z tagiem RFID jest zawodny |
| [OpenSpool](https://openspool.io/) | Tak | - |
| [OpenTag3D](https://opentag3d.info/) | Tak | - |
| TigerTag | Tak | Działa w całości bez połączenia z siecią |
| Qidi | Tak | - |
| [SpoolEase](https://spoolease.io/) | Nie | Tagi NTAG NDEF. Włącz moduł odczytu, aby ich używać |

**Konfiguracja szpul Bambu i Creality**

Oznaczone tagiem szpule Bambu i Creality wymagają kluczy uwierzytelniających. Dodaj je do pliku konfiguracji użytkownika OpenRFID:

```
/oem/printer_data/config/extended/openrfid_user.cfg
```

Dla szpul **Bambu**:
```ini
[bambu_lab_tag_processor]
key = <your 32 hex character key>
```

Szpule Bambu „Support” są ładowane jako materiał podstawowy podany na tagu (`PETG`, `ABS`, `PA` lub `PLA`) z podtypem `Support`. Jeśli nie podano nazwy, używany jest `PLA`.

Dla szpul **Creality**:
```ini
[creality_tag_processor]
key = <your 32 hex character key>
encryption_key = <your 32 hex character key>
```

Po edycji uruchom ponownie drukarkę.

**Włączanie formatów tagów domyślnie wyłączonych**

Niektóre formaty tagów są domyślnie wyłączone, np. z powodu zawodnego odczytu. Włącz je w `/oem/printer_data/config/extended/openrfid_user.cfg`, usuwając prefiks `#` z wpisu modułu odczytu:

```
# [elegoo_tag_processor]
```

Tagi [SpoolEase](https://spoolease.io/) (NTAG NDEF) są obsługiwane, lecz domyślnie wyłączone. Aby ich używać, dodaj moduł odczytu do tego samego pliku:

```ini
[spoolease_tag_processor]
```

## Mapowanie uchwytów RFID {#rfid-holder-mapping}

W sekcji **Wykrywanie filamentu** cztery kafelki pokazują fizyczne uchwyty szpul widziane od przodu, od strony ekranu dotykowego, i przypisane do nich głowice. Wybierz dwa uchwyty, aby zobaczyć nowe przypisania, a następnie wybierz **Zastosuj zamianę**. Każda głowica ma przypisany dokładnie jeden uchwyt. Przyciski pozostaną nieaktywne, dopóki strona nie odczyta przypisań ponownie. Jeśli dziennik mówi, że ustawienie zapisano, ale usługa nie uruchomiła się ponownie, odśwież stronę i uruchom drukarkę ponownie przed drukowaniem. Powtórzenie zamiany cofnie zmianę.

Przypisania są zapisane w `extended2.cfg` i nie zależą od wybranego systemu wykrywania ani trybu multiACE.

- **Snapmaker:** żądanie odczytu dla głowicy trafia do przypisanego fizycznego uchwytu, a
  wynik jest zapisywany dla tej głowicy.
- **OpenRFID:** wygenerowane ustawienia gniazd czytnika kierują wybraną fizyczną antenę
  do przypisanej głowicy. Są wczytywane po `openrfid_user.cfg`, więc przypisania panelu mają pierwszeństwo przed własnymi sekcjami od `slot_0_reader` do `slot_3_reader` w tym pliku. Pozostałe opcje OpenRFID, np. klucze modułów odczytu tagów, pozostają bez zmian.
- **Zewnętrzny:** opcja **Kanały czytnika zewnętrznego** jest widoczna tylko przy
  zewnętrznym wykrywaniu. Czytniki zewnętrzne zwykle przekazują docelową głowicę w polu API `channel`. Domyślna opcja zachowuje to działanie. Wybierz **Uchwyt fizyczny (zastosuj przypisanie)** tylko wtedy, gdy czytnik wysyła indeks uchwytu.

Zmiana przypisania zapisuje ustawienie i uruchamia ponownie Klippera oraz OpenRFID, jeśli jest aktywny. Stosuj zmiany tylko wtedy, gdy drukarka nie drukuje.

## Moc czytnika RFID {#rfid-reader-power}

Informacje o wyborze ustawienia znajdziesz we [wskazówkach](../firmware_config.md#rfid-reader-power-slots-3-and-4).

Gniazda 3 i 4 współdzielą układ czytnika, podobnie jak gniazda 1 i 2. Różni się tylko wybór cewki. Przy wybranym gnieździe 3 cewka gniazda 4 może nadal wzbudzić tag z gniazda 4. Taki tag zakłóca właściwy odczyt lub odpowiada zamiast właściwego tagu. W [#792](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/792) szpula z tagiem w gnieździe 4 wpływała na gniazdo 3 z tagami NTAG, Mifare Classic (Bambu Lab) i Snapmaker. Nie zauważono odwrotnego zjawiska, gdy tag był po stronie piasty szpuli. Ze szpulą Snapmaker w gnieździe 3 zmniejszenie mocy tylko tego gniazda przerwało odczyt w gnieździe 4, dlatego zmniejsza się moc obu naraz. Zgłoszenie dotyczyło tylko gniazd 3 i 4.

`reduced` ustawia fabryczną opcję `rf_power` gniazd 3 i 4 na `low` (około jednej czwartej pełnej mocy: CWGsP 0x10, CWGsN 0x4, wartości działające według zgłoszenia ze sprzętu). `stock` niczego nie zmienia. Dotyczy wykrywania Snapmaker i OpenRFID. Ustawienie jest zapisane w `extended2.cfg`:

```ini
[rfid_power]
slot34: reduced
```

Brak lub nieprawidłowa wartość oznacza `stock` (w dzienniku pojawia się ostrzeżenie). Przy każdym uruchomieniu Klippera `extended/klipper/rfid_slot34_reduced.cfg` jest dowiązywany do zapisanej konfiguracji zmniejszonej mocy (tylko wykrywanie Snapmaker) lub usuwany. Przy zmniejszonej mocy OpenRFID stosuje ustawienia do głowic przypisanych do fizycznych uchwytów 3 i 4, także po zamianie między stronami. Wczytuje je przed `openrfid_user.cfg`, więc własne ustawienia mocy nadal mają pierwszeństwo.

Od wersji oprogramowania układowego 2.2.0 moduł `[fm175xx_reader]` Klippera ma osobne opcje `rf_power` dla każdego kanału (`max`, `high`, `medium`, `low`). `reduced` ustawia `soc_ch_2_rf_power` (gniazdo 3) i `soc_ch_1_rf_power` (gniazdo 4) na `low`. Fabryczne konfiguracje ustawiają wszystkie kanały na `max` poza `printer_v2.cfg`, które ustawia gniazdo 3 na `medium`. Na tych płytkach `stock` oznacza więc `medium` dla gniazda 3 przy wykrywaniu Snapmaker. Czytnik OpenRFID nie odczytuje tych opcji i używa pełnej mocy przy `stock`.

Zaawansowane: przy wykrywaniu Snapmaker własny plik w `extended/klipper/` o nazwie sortowanej po `rfid_slot34_reduced.cfg` może nadpisać pojedyncze wartości, np. `soc_ch_2_rf_power: medium` w sekcji `[fm175xx_reader]`. W OpenRFID ustaw `cw_gsp` lub `cw_gsn` dla `[gpio_enabled_rfid_reader slot_N_reader]` w `openrfid_user.cfg`.

## Polecenia ręczne {#manual-commands}

- Odczyt tagu: `FILAMENT_DT_UPDATE CHANNEL=<n>`
- Czyszczenie danych tagu: `FILAMENT_DT_CLEAR CHANNEL=<n>`
- Sprawdzanie bieżącego tagu: `FILAMENT_DT_QUERY CHANNEL=<n>`
- Rozpoznawanie lub zapisywanie tagu: zobacz [Zapisywanie tagów](#writing-tags)

## Usuwanie przypisania szpuli bez tagu {#clearing-a-spool-without-a-tag}

Po załadowaniu filamentu bez wykrytego tagu gniazdo zachowuje szpulę przypisaną wcześniej z tagu lub Spoolmana. Wybierz **Usuń przypisanie szpuli bez tagu → Włączone** w sekcji **Komponenty Snapmaker → Wykrywanie filamentu**, aby wyczyścić gniazdo. Ustawienie to `rfid_clear_stale` w sekcji `[components]` pliku `extended2.cfg`, domyślnie wyłączone.

- Dotyczy wykrywania Snapmaker podczas ładowania filamentu i przy każdym uruchomieniu
  Klippera. Szpula bez tagu przypisana przez Spoolmana jest więc usuwana przy każdym uruchomieniu Klippera
- Jeśli tag odpowiada, ale nie można go odczytać, gniazdo zachowuje przypisanie
- Filament ustawiony przez użytkownika pozostaje

## Zapisywanie tagów {#writing-tags}

Poniższe polecenia są domyślnie wyłączone. Ustaw **Zapis tagów RFID** na **Włączone** w [Konfiguracji oprogramowania układowego](../firmware_config.md) w sekcji **Komponenty Snapmaker → Wykrywanie filamentu**. Klipper uruchomi się ponownie. Ustawienie to `rfid_tag_writer` w sekcji `[components]` pliku `extended2.cfg`.

Przy wykrywaniu Snapmaker drukarka zapisuje tagi OpenSpool na NTAG215 i NTAG216 za pomocą własnego czytnika. Nie jest to dostępne przy wykrywaniu OpenRFID ani zewnętrznym, z wyłączonym czytnikiem Klippera. Polecenia zwracają wtedy `built-in RFID reader is disabled`. `CHANNEL` przyjmuje wartości od `0` do `3` i wskazuje ten sam kanał co `FILAMENT_DT_UPDATE`.

```text
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_TAG_WRITE CHANNEL=0 UID=04A1B2C3D4E5F6 TYPE=PLA COLOR=FF0000 BRAND=Generic SUBTYPE=Basic MIN_TEMP=190 MAX_TEMP=220 BED_MIN_TEMP=50 BED_MAX_TEMP=60
; wait for "channel 0: tag 04A1B2C3D4E5F6 written" in the console
FILAMENT_TAG_PEEK CHANNEL=0
FILAMENT_DT_UPDATE CHANNEL=0
```

- `FILAMENT_TAG_PEEK CHANNEL=<n>` podaje `UID` tagu, jego typ,
  zawartość (`empty`, `OpenSpool <brand> <type> <subtype> #<colour>` lub `other data`) i możliwość zapisu. Czytnik przerywa odczyt po 60 s. Jeśli na kanale nie ma tagu, odpowiada `channel <n>: no tag`. Brak tagu, błąd odczytu i przekroczenie limitu czasu są zgłaszane w konsoli jako komunikaty, ponieważ błąd polecenia powoduje wyjątek drukarki na ekranie U1. Tylko odmowa wykonania, np. z powodu zajętego czytnika lub aktywnego wydruku, stanowi błąd polecenia
- `FILAMENT_TAG_WRITE CHANNEL=<n> UID=<hex> TYPE=<type> COLOR=<RRGGBB>` zapisuje
  jeden rekord OpenSpool. Opcjonalne parametry: `BRAND` (domyślnie `Generic`), `SUBTYPE`, `MIN_TEMP`, `MAX_TEMP`, `BED_MIN_TEMP`, `BED_MAX_TEMP`, `ALPHA` (od 0 do 255), `WEIGHT` (g), `DIAMETER` (mm), `ADDITIONAL_COLORS` (do 4, `RRGGBB` oddzielone przecinkami), `OVERWRITE=1`. `UID` i kolory przyjmują tylko cyfry szesnastkowe. Kolory mogą mieć opcjonalne `#`, a `UID` opcjonalne separatory `:`. Polecenie zwraca `writing tag <UID> (<n> pages)`, gdy tag przejdzie kontrole i rozpocznie się zapis stron, albo zwraca odmowę. Po zakończeniu wypisuje jeden wynik w konsoli. Jeśli kontrole trwają dłużej niż 30 s, polecenie zwraca `checking tag <UID>`, a wynik trafia do konsoli w ten sam sposób. Po 120 s czytnik przerywa zapis na następnym etapie i zgłasza niepowodzenie. Jeśli ostatnia strona została już zapisana, zapis kończy się powodzeniem. Odczyt wstępny lub zapis przerwany po upływie limitu kończy się komunikatem `state` `failed`
- `FILAMENT_TAG_CANCEL` przerywa trwający zapis przed następną stroną. Odczytu wstępnego
  nie można anulować. Zajmuje kolejkę G-code do zakończenia

Czytnik odrzuca nowe polecenia, dopóki nie zakończy poprzedniego zadania, także po przekroczeniu limitu czasu.

Postęp jest dostępny w obiekcie drukarki `filament_tag_writer`: `state` (`idle`, `peek`, `writing`, `done`, `failed`, `cancelled`), `channel`, `uid`, `progress`, `total` i `message`.

Zapisany tag nie jest ładowany do gniazda filamentu. Uruchom `FILAMENT_DT_UPDATE CHANNEL=<n>`, aby odczytać go jak zwykły tag.

Zasady:

- Polecenia są odrzucane, jeśli `print_stats` nie zgłasza `standby`, `complete`,
  `cancelled` lub `error`. Stan, limit czasu i `FILAMENT_TAG_CANCEL` są sprawdzane po uruchomieniu polecenia, przed każdym wyborem tagu i każdym odczytem kontrolnym oraz tuż przed każdym zapisem strony. Nie ma blokady rozpoczęcia druku. Druk rozpoczęty w trakcie zapisu strony zostanie wykryty przed następną, więc zapis jednej strony, w tym końcowy zapis strony 4, może nałożyć się na początek druku
- `UID` musi odpowiadać wartości zgłoszonej przez `FILAMENT_TAG_PEEK`. Tylko wybudzenie zakończone
  przez licznik czasu układu czytnika bez odpowiedzi i bez błędu oznacza brak tagu. Kolizja, także zgłoszona razem z upływem czasu, zakończenie wybudzenia przez limit czasu hosta, przekroczenie czasu po odpowiedzi tagu lub inny błąd kończą zadanie bez ponownej próby
- Zapis strony lub jej odczyt kontrolny są ponawiane po odpowiedzi NAK, braku odpowiedzi lub odczytaniu
  nieprawidłowych danych. Kolizja lub inny błąd kończy zadanie bez ponownej próby, pozostawiając tag w stanie opisanym poniżej
- Kanały `0` i `1` współdzielą układ czytnika, podobnie jak `2` i `3`. Drugi
  kanał z pary nie może odpowiedzieć lub musi podać `UID` innego tagu. Ten sam tag, kolizja lub błąd powodują odmowę
- Zapisywane są tylko NTAG215 i NTAG216. `GET_VERSION` musi mieć wartość
  `0004040201001103` lub `0004040201001303`, a kontener możliwości `E1 10 3E 00` lub `E1 10 6D 00`. Czytnik odrzuca NTAG213, inne tagi podobne do NTAG, MIFARE Classic, tagi z ustawionymi bitami blokady, ochroną hasłem zaczynającą się w obszarze danych kontenera możliwości (poniżej strony 128 w NTAG215 lub 222 w NTAG216), włączonym odwzorowaniem UID lub licznika, nieczytelnymi stronami konfiguracji albo `UID` zaczynającym się od `E1`
- Przy ponawianiu zapisu czytnik ponownie wybiera tag, sprawdza drugi kanał
  i porównuje `GET_VERSION`, strony od 0 do 3, blokadę i strony konfiguracji z pierwszą kontrolą. Obszar danych musi zawierać sprawdzoną zawartość z już zapisanymi stronami, a ponawiana strona stare lub nowe dane. Każda inna zawartość oznacza inny tag
- Zapis obejmuje tylko strony od 4 do 127, co ogranicza rekord do 496 bajtów w obu
  typach. Strony od 0 do 3, bajty blokady oraz strony konfiguracji i hasła nigdy nie są zapisywane
- Tag z istniejącymi danymi jest odrzucany bez `OVERWRITE=1`. Za pusty uznaje się tag,
  którego TLV przed znacznikiem końca to wyłącznie NULL, rekordy sterowania blokadą i pamięcią z jednobajtową długością o wartości 3 oraz puste komunikaty NDEF, i który nie jest rozpoznawany jako OpenSpool. Kontrola odczytuje cały obszar danych wskazany przez kontener możliwości, 496 bajtów w NTAG215 lub 872 w NTAG216, chociaż zapis obejmuje tylko strony od 4 do 127
- Przed pierwszym zapisem nowy rekord jest sprawdzany razem ze
  stronami od 0 do 3 tagu i danymi po rekordzie. Najpierw czyszczona jest strona 4, potem zapisywane są strony od 5 wzwyż, a na końcu strona 4. Dla każdego planowanego zapisu czytnik sprawdza każdą kombinację starych i nowych bajtów strony tak jak przy zwykłym odczycie (strony od 0 do 134). Wynikiem muszą być stare dane, brak danych lub nowy rekord. Do czyszczenia strony 4 wybierana jest pierwsza poprawna opcja: `03 00 FE 00`, `FE 00 00 00`, `FE FE FE FE` lub pozostawienie strony bez zmian do końca. Jeśli nowy rekord nie daje się odczytać albo żaden wariant czyszczenia nie przejdzie kontroli, zadanie kończy się bez zmiany tagu
- Każda strona jest odczytywana kontrolnie po zapisie, a cały rekord jest
  ponownie odczytywany i analizowany na końcu. Zapis zatrzymany w trakcie, także przy częściowo zapisanej stronie, pozostawia tag odczytywany jak wcześniej, jako pusty lub jako nowy rekord. `filament_protocol_ndef` czyta kontener możliwości na stronie 3 pełnego obrazu tagu, więc bajty `UID` wyglądające jak ten kontener są pomijane. Analiza kończy się przy zastrzeżonym typie TLV lub rekordzie sterowania blokadą albo pamięcią o długości innej niż 3. Odrzucany jest komunikat NDEF wykraczający poza obszar danych wskazany przez kontener możliwości. Komunikat NDEF mieszczący się w tym obszarze, ale wykraczający poza odczytaną część, czyli ponad 520 bajtów w zwykłym odczycie NTAG216, zwraca kompletne rekordy
- Ramka WRITE czeka 25 ms na odpowiedź tagu, czyli dłużej niż 10 ms, których może wymagać zapis
  pamięci EEPROM w NTAG
- Dostęp do tagu odbywa się w wątku czytnika pomiędzy zwykłymi odczytami. Nie
  zmienia gniazda filamentu ani `CARD_EVENT_TIME`

## Diagnostyka {#troubleshooting}

**Tag nie został wykryty:**
- Sprawdź, czy to NTAG213/215/216 lub Mifare Classic 1K. Sprzęt U1 nie obsługuje tagów ISO15693
  (OpenPrintTag)
- Umieść tag w odległości 1–3 cm od anteny czytnika
- Upewnij się, że tag jest od strony obudowy U1. Właściwa strona szpuli zależy od tego, po której stronie drukarki jest zamontowana
- Fabryczny tag producenta, np. Bambu Lab, zazwyczaj zakłóca odczyt własnego tagu. Możesz zakleić fabryczny tag taśmą aluminiową
- Ręczny odczyt tagu: `FILAMENT_DT_UPDATE CHANNEL=<n>`, a następnie `FILAMENT_DT_QUERY CHANNEL=<n>`
- Przy problemach z OpenRFID otwórz **Dzienniki** w Fluidd i pobierz `openrfid.log`

**Tagi NTAG nie są odczytywane:**
- Obsługa NTAG213/215/216 wymaga ForgeU1. Fabryczne oprogramowanie obsługuje
  tylko Mifare Classic 1K w zastrzeżonym formacie Snapmaker
- NTAG213 ma obszar danych o pojemności 144 bajtów. Jeśli nie zawiera rekordu rozpoznawanego przez drukarkę,
  tag nadal zgłasza swoje `CARD_UID`
