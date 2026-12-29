---
title: "Integracja Spoolman"
---

# Integracja Spoolman {#spoolman-integration}

Automatyczna synchronizacja danych filamentu i śledzenie szpul za pomocą [Spoolmana](https://github.com/Donkie/Spoolman).

> Jeśli robisz to pierwszy raz, zobacz
> [Konfigurację tagów NFC i Spoolmana](nfc_spoolman_setup.md).

## Funkcje {#what-it-provides}

- Wyszukuje szpulę w Spoolmanie według ID szpuli lub UID tagu RFID i stosuje
  jej dane (producenta, materiał, wariant i kolor) do kanału ekstrudera.
- Automatycznie wiąże UID tagów RFID ze szpulami, więc odczyt
  znanego tagu ładuje dane filamentu bez ręcznej obsługi.
- Usuwa przypisanie szpuli odczytanej z tagu, gdy kolejny odczyt kanału
  nie wykryje tagu. Dzięki temu ekran i aktywna szpula nie wskazują już zdjętej szpuli. Szpula przypisana przez `SET_SPOOL_ID` przy braku tagu pozostaje przypisana. To samo dotyczy szpuli, której tag odpowiedział, ale nie dał się odczytać. Decyduje opcja **Usuń przypisanie szpuli przy braku tagu** (`clear_missing_card` w sekcji `[spoolman]` pliku `extended2.cfg`, domyślnie włączona).
- Śledzi aktywną szpulę w Moonrakerze, dzięki czemu Spoolman aktualizuje
  pozostałą masę filamentu w trakcie drukowania.
- Zapisuje zużycie w milimetrach dla każdego identyfikatora szpuli w historii zadań Moonrakera (`spool_usage` w `auxiliary_data`). Pomija kanały bez przypisanej szpuli. Ten wpis nie powoduje ponownego odliczenia filamentu w Spoolmanie.

## Zrzuty ekranu {#screenshots}

**Menedżer filamentu** (`/filament/`) porównuje dla każdego kanału dane z oficjalnego tagu, ustawienia użytkownika, aktywną szpulę ze Spoolmana i surowe dane tagu RFID:

![Menedżer filamentu](screenshots/filament-manager.png)

## Włączanie {#enabling}

Włącz integrację w [Konfiguracji oprogramowania układowego](firmware_config.md) w sekcji **Ustawienia → Integracje → Integracja ze Spoolmanem**. Wpisz adres URL Spoolmana z protokołem i portem, np. `http://192.168.1.100:7912`. Aby ją wyłączyć, ustaw tę samą opcję na **Wyłączone**.

## Tworzenie szpuli {#creating-a-spool}

Karta **Utwórz** w oknie **Spoolman** tworzy szpulę dla wykrytego tagu i ją przypisuje. Jest dostępna, gdy kanał nie ma przypisanej szpuli, a tag podaje UID. Na kanale, który ma już szpulę, użyj przypisywania. Formularz uzupełnia producenta, materiał, kolor i inne dane dostępne na tagu. Pusty tag lub tag innego producenta korzysta z wartości domyślnych palety. Uzupełnij je ręcznie, a tag zostanie powiązany z nową szpulą według UID. Nazwa i gęstość filamentu odpowiadają wybranemu materiałowi, podtypowi i kolorowi, dopóki ich nie zmienisz. Formularz korzysta z tych samych palet co karta **Użytkownik**. Średnica, gęstość i temperatury są w sekcji **Zaawansowane**.

![Karta Utwórz uzupełniona danymi wykrytego tagu](screenshots/filament-manager-spoolman-create-spool.png)

Przy zapisie przypisanie UID jest ponownie sprawdzane. Jeśli tag należy już do szpuli, zostanie przypisana ta szpula bez tworzenia duplikatu. Przy [natywnych tagach](#card-uid-storage) powiązanie powstaje od razu po utworzeniu szpuli. W przeciwnym razie zapisywane jest w `card_uids`.

## Przypisywanie szpuli {#assigning-a-spool}

Przycisk **Spoolman** na karcie otwiera zakładkę **Przypisz**, która pokazuje zapisane UID tagów każdej szpuli. Najpierw pojawia się szpula przypisana już do ekstrudera, a za nią w sekcji **Sugerowane szpule** te z filamentem o tym samym producencie, materiale, wariancie i kolorze co wykryty tag. Użyj tej zakładki, aby zapisać drugi tag szpuli lub powiązać pusty tag z istniejącą szpulą. Po najechaniu na oznaczenie Spoolmana na karcie zobaczysz zapisane UID szpuli.

![Karta Przypisz z sugerowaną szpulą na początku listy](screenshots/filament-manager-spoolman-suggested-spools.png)

## Przechowywanie UID tagów {#card-uid-storage}

SpoolLink zapisuje powiązania tagów RFID ze szpulami na jeden z dwóch sposobów. Wybierz go w ustawieniu **Magazyn tagów Spoolman** w Konfiguracji oprogramowania układowego. Ustawienie pojawia się po włączeniu integracji ze Spoolmanem. Natywne tagi są eksperymentalne.

- **UID tagów** (domyślnie) – dodatkowe pole szpuli `card_uids`. Działa z każdą
  wersją Spoolmana i wszystkimi aplikacjami wymienionymi [poniżej](#apps).
- **Natywne tagi Spoolmana** – tagi NFC/RFID Spoolmana widoczne
  w sekcji **Tagi** szpuli. Wymaga Spoolmana v0.27.0 lub nowszego i aplikacji obsługującej natywne tagi. [Nieobsługiwane aplikacje](#not-supported-apps) przestaną znajdować szpule.

Zmiana przenosi każde istniejące powiązanie do nowego miejsca i usuwa je z poprzedniego. Na czas przenoszenia Moonraker jest zatrzymany. Jeśli tag występuje na kilku szpulach lub nie można go przenieść, pozostaje w dotychczasowym miejscu i pojawia się w raporcie. Popraw powiązanie w Spoolmanie, a potem wybierz **Ponów przenoszenie tagów Spoolmana** w sekcji Rozwiązywanie problemów panelu konfiguracji. Podczas przejścia na natywne tagi wpis `card_uids` jest usuwany, jeśli tag przypisano już do innej szpuli, ponieważ to przypisanie jest nowsze. Menedżer filamentu używa tego samego miejsca przechowywania.

Ustawienie jest zapisane jako `tag_store` (`card_uids` lub `native`) w sekcji `[spoolman]` pliku `extended2.cfg`. Ręczna edycja zmienia miejsce przechowywania bez przenoszenia powiązań.

## Pamięć podręczna tagów {#card-cache}

SpoolLink zapisuje ostatnią rozpoznaną szpulę każdego odczytanego tagu w `/oem/printer_data/config/extended/spoollink/<UID>.json`. Korzysta z pamięci podręcznej tylko wtedy, gdy podczas odczytu tagu nie można się połączyć ze Spoolmanem.

Wpisy wygasają, aby nieużywane tagi nie pozostawały w pamięci na stałe. Wpis jest usuwany, jeśli nie był zapisywany przez 14 dni.

**Wiek wpisu jest liczony według zegara Spoolmana.** Zegar drukarki może wskazywać błędną godzinę lub nie być zsynchronizowany, np. przy niedostępnym NTP i braku zegara podtrzymywanego baterią. Wpisy mogłyby znikać za wcześnie lub pozostawać bezterminowo. Każda odpowiedź Spoolmana zawiera jego czas w nagłówku `Date` i SpoolLink używa tej wartości:

- każdy udany odczyt nadpisuje wpis tagu i ustawia czas
  modyfikacji pliku (`mtime`) na czas Spoolmana z odpowiedzi. Wpis zostanie zapisany, nawet jeśli ustawienie czasu się nie powiedzie
- pierwsza odpowiedź Spoolmana nowego dnia (według jego kalendarza UTC) uruchamia
  usuwanie wpisów starszych niż 14 dni. Gdy Klippy osiąga gotowość, SpoolLink pyta Spoolmana o czas (`GET /api/v1/info`), by nie czekać na odczyt tagu przed pierwszym czyszczeniem. Później pierwsze udane połączenie ze Spoolmanem podczas odczytu po północy uruchamia kolejne czyszczenie. Dotyczy to również drukarek działających przez wiele dni bez restartu
- czyszczenie nie czeka na odpowiedź Spoolmana ani na odczyt tagu i nie może odbywać się
  równocześnie z zapisem wpisu. Przy niedostępnym Spoolmanie nic nie jest usuwane. Jeśli Spoolman jest niedostępny w chwili osiągnięcia gotowości przez Klippy, czyszczenie uruchomi pierwszy odczyt, który się z nim połączy
- pierwsze czyszczenie po aktualizacji ustawia tylko `mtime` istniejących wpisów według
  zegara Spoolmana, więc ich 14 dni zaczyna się wtedy. Plik znacznika `.spoolman-time` w katalogu pamięci podręcznej odnotowuje tę operację. Jeśli nie da się ustawić `mtime` wpisu, zostanie on pominięty z ostrzeżeniem, a pozostałe będą obsłużone dalej
- jeśli odpowiedzi nie zawierają prawidłowego nagłówka `Date`, np. za serwerem proxy,
  który go usuwa, wpisy nie wygasają, a pamięć pozostaje bez zmian

Gdy opcja **Czyszczenie pamięci podręcznej tagów Spoolmana** jest włączona (domyślnie), SpoolLink porównuje dane pamięci podręcznej ze Spoolmanem za każdym razem, gdy Klipper osiągnie gotowość. Wpisy ze zmienioną szpulą są nadpisywane. Wpisy tagów, których nie ma już na żadnej aktywnej szpuli, są usuwane, np. po archiwizacji szpuli lub przeniesieniu tagu. Zapobiega to przypisaniu starej szpuli przy niedostępnym Spoolmanie. Tag obecny na kilku szpulach pozostaje bez zmian. Dane pozostają bez zmian, gdy nie można odczytać Spoolmana lub gdy zwraca on co najmniej 1000 szpul. Ustawienie to `cache_reconcile` w sekcji `[spoolman]` pliku `extended2.cfg`.

Tag nieodczytywany przez 14 dni wypada z pamięci podręcznej. Jeśli przy następnym odczycie Spoolman będzie nieosiągalny, nie uda się ustalić jego szpuli bez połączenia.

## Dane filamentu {#filament-data}

SpoolLink stosuje do kanału ekstrudera producenta, materiał, wariant i kolory filamentu ze Spoolmana.

### Wariant {#variant}

Dodatkowe pole filamentu `variant` określa podtyp. Gdy jest puste, podtyp ma wartość `Basic` dla filamentów Snapmaker i jest pusty dla innych producentów. Wpisz `-` lub `none`, aby zostawić pusty podtyp także dla filamentu Snapmaker.

Jeśli opcja **Zachowaj podtyp z tagu** jest włączona (domyślnie), pusty wpis `variant` pozwala użyć podtypu zapisanego na tagu, o ile taki istnieje. Wartości `variant`, `-` i `none` nadal mają pierwszeństwo. Ustawienie to `keep_tag_subtype` w sekcji `[spoolman]` pliku `extended2.cfg`.

### Kolory {#colors}

Drukarka zapisuje do 5 kolorów. Dalsze kolory filamentu ze Spoolmana są pomijane.

Po włączeniu opcji **Przezroczystość i gradienty ze Spoolmana** (domyślnie włączonej) stosowane są też dwie inne wartości:

- **Przezroczystość.** Spoolman zapisuje kolor jako `RRGGBB` lub `RRGGBBAA`, przy czym
  dwie ostatnie cyfry oznaczają kanał alfa. Trafia on do `ALPHA`. Kolor sześciocyfrowy jest nieprzezroczysty (`0xFF`). Drukarka ma jedną wartość alfa na filament, więc dla filamentu wielokolorowego używa wartości pierwszego koloru.
- **Układ kolorów.** Pole `multi_color_direction` Spoolmana ustawia
  `MULTI_MODE`: `1` (gradient) dla `coaxial`, a `0` (segment) dla `longitudinal` lub braku wartości.

Gdy opcja jest wyłączona, `ALPHA` ma wartość `0xFF`, a `MULTI_MODE` ma wartość `0`. Ustawienie to `extended_colors` w sekcji `[spoolman]` pliku `extended2.cfg`.

## Ochrona przed podwójnym odczytem tagu {#duplicate-tag-guard}

Czytnik RFID może wykryć tag szpuli w sąsiednim gnieździe. Gdy opcja **Ochrona przed podwójnym odczytem tagu Spoolmana** jest włączona (domyślnie), SpoolLink ignoruje tag przypisany do innej głowicy i zapisuje ostrzeżenie. Zapobiega to podwójnemu przypisaniu pierwszej szpuli. Po przeniesieniu szpuli tag zostanie rozpoznany, gdy poprzednia głowica utraci przypisanie. Ręczne przypisanie szpuli nigdy nie jest blokowane.

Ochrona obejmuje przypisania SpoolLink. Dane filamentu zapisane bezpośrednio na tagu są stosowane przez Klippera bez tego filtrowania.

Wyłącz ochronę, aby przypisać jedną szpulę do kilku głowic za pomocą tego samego tagu. Ustawienie to `duplicate_uid_guard` w sekcji `[spoolman]` pliku `extended2.cfg`.

## Wybieranie szpuli w Fluidd {#selecting-a-spool-in-fluidd}

Wybór szpuli w panelu Spoolmana w Fluidd lub Mainsail ustawia aktywną szpulę Moonrakera. Domyślnie SpoolLink przywraca szpulę aktywnej głowicy.

Gdy opcja **Przypisz szpulę wybraną w Fluidd** jest włączona (domyślnie wyłączona), wybrana szpula zostaje przypisana do aktywnej głowicy, tak jak przez `SET_SPOOL_ID`. Dane filamentu są stosowane, a tag przy tej głowicy jest wiązany ze szpulą.

- Szpula przypisana już do głowicy nie jest przypisywana do innej
- Usunięcie aktywnej szpuli nie usuwa przypisania głowicy. Użyj
  `SET_SPOOL_ID SPOOL_ID=0` lub Menedżera filamentu
- Jeśli nie można przypisać szpuli, przywracana jest aktywna szpula danej
  głowicy, a błąd trafia do `moonraker.log`

Ustawienie to `fluidd_assign` w sekcji `[spoolman]` pliku `extended2.cfg`.

## Synchronizacja lokalizacji {#location-mirroring}

Gdy opcja **Synchronizuj lokalizację w Spoolmanie** jest włączona (w **Ustawienia → Integracje**, domyślnie wyłączona), SpoolLink aktualizuje lokalizację szpuli w Spoolmanie zgodnie z głowicą, do której ją załadowano:

- Załadowanie szpuli do ekstrudera `T<n>` ustawia jej lokalizację w Spoolmanie na
  `<printer> T<n>`, zastępując poprzednią lokalizację, także ustawioną ręcznie. Kolumna lokalizacji w Spoolmanie i jego aplikacjach pokazuje fizyczne położenie szpuli również wtedy, gdy OrcaSlicer jest zamknięty, a tag odczytuje sama drukarka.
- Rozładowanie szpuli czyści jej lokalizację tylko wtedy, gdy nadal wskazuje ona
  tę głowicę (`<printer> T<n>`). Ręcznie ustawiona lokalizacja, np. „Szuflada”, półka lub gniazdo innej drukarki, pozostaje po rozładowaniu.
- `print_task_config.filament_spool_id` pozostaje źródłem danych o tym,
  która szpula jest na której głowicy. Synchronizacja zapisuje tylko kolumnę lokalizacji w Spoolmanie. Błędy zapisu w Spoolmanie trafiają do dziennika i nie przerywają przypisywania.
- Po odzyskaniu połączenia ze Spoolmanem lokalizacje załadowanych szpul
  są zapisywane ponownie. Szpula rozładowana w międzyczasie zachowuje poprzednią lokalizację.

Nazwą drukarki jest domyślnie jej nazwa hosta. Wpisz inną przy włączaniu opcji lub pozostaw pole puste, aby wrócić do nazwy hosta. Ustawienie jest zapisane jako `printer_name` w sekcji `[spoolman]` pliku `extended2.cfg`. Funkcja działa w Moonrakerze drukarki i obejmuje odczyty RFID, `SET_SPOOL_ID` i przypisania z OrcaSlicera. Wtyczka u1control dla OrcaSlicera udostępnia tę samą opcję ([bloodf/u1control#254](https://github.com/bloodf/u1control/pull/254)), ale działa ona tylko przy otwartym OrcaSlicerze.

## Aplikacje {#apps}

Wtyczki OrcaSlicera i urządzenia współpracujące z ForgeU1 oraz Spoolmanem (`u1control`, `spooler`, `orca_print_calculator`, `spoolancer`) znajdziesz w sekcji [Dodatkowe wtyczki i narzędzia](plugins.md).

Aplikacje społeczności obsługujące SpoolLink pozwalają automatycznie ustalić szpulę z odczytanego tagu podczas ładowania filamentu. Aplikacje bez obsługi natywnych tagów Spoolmana zebrano w sekcji [Nieobsługiwane aplikacje](#not-supported-apps).

| Aplikacja | Autor | Platforma | Odczytuje | Obsługa SpoolLink | Starsze szpule | Tagi Spoolmana | Kod źródłowy | Wsparcie autora |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolLink (Android)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | Android ([wydania](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest) lub kompilacja ze źródeł) | OpenSpool oraz dowolny tag według UID (NTAG, Mifare Classic) | Implementacja referencyjna. Wiąże tagi ze szpulami według UID i uzupełnia dane z tagów OpenSpool | ✅ (zobacz uwagi) | ✅ (zobacz uwagi) | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps) (GPL-3.0) | — |
| [SpoolLink (iOS)](https://github.com/paxx12-snapmaker-u1/spool-link-apps) | [paxx12](https://github.com/paxx12) | iOS ([wydania](https://github.com/paxx12-snapmaker-u1/spool-link-apps/releases/latest) IPA instalowane przez AltStore lub podobne narzędzie. Kompilacja ze źródeł wymaga płatnego konta Apple Developer z uprawnieniami NFC) | OpenSpool i dowolny tag według UID (tylko NTAG, brak Mifare Classic na iOS) | Implementacja referencyjna. Wiąże tagi ze szpulami według UID i uzupełnia dane z tagów OpenSpool | ✅ (zobacz uwagi) | ✅ (zobacz uwagi) | [GitHub](https://github.com/paxx12-snapmaker-u1/spool-link-apps) (GPL-3.0) | — |
| [SpoolPainter](https://github.com/ni4223/SpoolPainter) | [ni4223](https://github.com/ni4223) | Android ([Google Play](https://play.google.com/store/apps/details?id=com.spoolpainter.app)) | OpenSpool oraz Bambu Lab, Snapmaker, QIDI, Anycubic, Elegoo i Creality (dekodowanie danych producenta i uzupełnianie pól. Bambu Lab i Creality wymagają klucza osobnego dla każdej marki). Dowolny tag według UID do parowania | Wiąże tagi ze szpulami, tworzy i paruje szpule, obsługuje wiele tagów na szpulę oraz tagi producentów | ✅ (zobacz uwagi) | ✅ (zobacz uwagi) | [GitHub](https://github.com/ni4223/SpoolPainter) (GPL-3.0) | [![Polymaker](https://img.shields.io/badge/Polymaker-108474?logo=shopify&logoColor=white)](https://shop.polymaker.com/NI42)<br>[![USA](https://img.shields.io/badge/Snapmaker%20US-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-us.myshopify.com?ref=ni42) [![UE](https://img.shields.io/badge/Snapmaker%20EU-00B2E3?logo=shopify&logoColor=white)](https://snapmaker-eu.myshopify.com?ref=ni42) [![Cały świat](https://img.shields.io/badge/Snapmaker%20Global-00B2E3?logo=shopify&logoColor=white)](https://test-snapmaker.myshopify.com?ref=ni42)<br>Kod polecenia Snapmaker: `ni42` |
| [SpoolKid](https://github.com/marko-p/SpoolKid) | [Marco](https://github.com/marko-p) | iOS ([beta w TestFlight](https://testflight.apple.com/join/Y4BmejQk) lub kompilacja ze źródeł) | OpenSpool, OpenTag3D, ELEGOO i Anycubic ACE. Inne tagi według UID, w tym Mifare Classic | Wiąże UID tagów ze szpulami, także wyłącznie według UID dla Mifare Classic i innych tagów, których danych nie odczytuje | – | ✅ (zobacz uwagi) | [GitHub](https://github.com/marko-p/SpoolKid) (AGPL-3.0, zobacz uwagi) | [![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?logo=kofi&logoColor=white)](https://ko-fi.com/spoolkid) |
| [Spool Studio](https://github.com/GeorgHo/SpoolStudio) | [GeorgHo](https://github.com/GeorgHo) | Android ([wydania](https://github.com/GeorgHo/SpoolStudio/releases/latest)) | OpenSpool, Bambu Lab (z kluczem użytkownika), starsze tagi Spool Studio (do konwersji) i dowolny tag według UID | Wiąże tagi ze szpulami według UID tagu NFC, zapisuje tagi OpenSpool zgodne z oprogramowaniem paxx12 i pokazuje stan głowicy zgłaszany przez drukarkę | ✅ (zobacz uwagi) | ✅ (zobacz uwagi) | [GitHub](https://github.com/GeorgHo/SpoolStudio) (MIT) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/georgho) |
| [FilaSpool](https://apps.apple.com/us/app/filaspool/id6762657898) | [jacfx7](https://github.com/jacfx7) | iOS ([App Store](https://apps.apple.com/us/app/filaspool/id6762657898)), Android ([Google Play](https://play.google.com/store/apps/details?id=com.jjclar4.filaspool)) | OpenSpool, OpenPrintTag, OpenTag3D | Wiąże tagi ze szpulami według UID przy zapisie i odczycie w `card_uids`, a w Spoolmanie 0.27.0 lub nowszym także jako tagi natywne. Zapisuje tagi OpenSpool zgodne z oprogramowaniem paxx12 i obsługuje wiele tagów na szpulę. Ponowne użycie tagu dla innej szpuli przenosi jego UID | ✅ (zobacz uwagi) | ✅ według autora (zobacz uwagi) | Kod zamknięty | — |

### Nieobsługiwane aplikacje {#not-supported-apps}

Te aplikacje nie obsługują natywnych tagów Spoolmana i zapisują powiązania tylko w `card_uids`. Działają tylko wtedy, gdy [Przechowywanie UID tagów](#card-uid-storage) jest ustawione na **UID tagów** (domyślnie). Po przełączeniu na **Natywne tagi Spoolmana** przestają znajdować szpule.

| Aplikacja | Autor | Platforma | Odczytuje | Obsługa SpoolLink | Starsze szpule | Tagi Spoolmana | Kod źródłowy | Wsparcie autora |
|-----|--------|----------|-------|--------------------|----------------|---------------|--------|---------------------|
| [SpoolTagger](https://codeberg.org/NiftyBits/SpoolTagger) | [NiftyBits](https://codeberg.org/NiftyBits) | Windows, Linux (komputer, czytnik NFC USB ACR122U, [wydania](https://codeberg.org/NiftyBits/SpoolTagger/releases/latest)) | OpenSpool (NTAG), Mifare Classic tylko według UID | Wiąże tagi ze szpulami (do 2 tagów na szpulę) | ✅ (zobacz uwagi) | **Brak obsługi** — tylko `card_uids` | [Codeberg](https://codeberg.org/NiftyBits/SpoolTagger) (MIT) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/NiftyBits) |
| [3DMRP](https://github.com/MKloberg/3dmrp) | [MKloberg](https://github.com/MKloberg) | Na własnym serwerze (Windows, [wydania](https://github.com/MKloberg/3dmrp/releases/latest)), na telefonie przez Chrome na Androidzie | Dowolny tag według UID (wybór przez skanowanie przez Web NFC, bez odczytu zawartości) | Menedżer farmy druku. Wiąże tagi ze szpulami, umożliwia wybór przez skanowanie NFC, sterowanie torami AFC i wyświetlanie kopii ekranu dotykowego U1 | – (zobacz uwagi) | **Brak obsługi** — tylko `card_uids` | [GitHub](https://github.com/MKloberg/3dmrp) (kod źródłowy, brak licencji) | [![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/mkloberg) |

### Uwagi do aplikacji {#app-notes}

- **Starsze szpule** oznaczają, że aplikacja zamienia starszy tag na powiązanie
  SpoolLink, dzięki czemu szpule oznaczone przed wprowadzeniem SpoolLink nadal są rozpoznawane:
  - **Aplikacje SpoolLink** (Android i iOS) automatycznie przypisują zeskanowany
    tag OpenSpool zawierający `spool_id` do odpowiedniej szpuli.
  - **SpoolPainter** odczytuje tag OpenSpool zawierający `spool_id`,
    znajduje jego szpulę i proponuje ponowne sparowanie.
  - **SpoolTagger** przenosi całą bibliotekę Spoolmana w jednym przebiegu przy
    uruchomieniu.
  - **FilaSpool** odczytuje tagi OpenSpool, OpenPrintTag i OpenTag3D. Jeśli
    zeskanowany tag zawiera `spool_id` należące do szpuli
    powiązanej ze Spoolmanem, rejestruje UID tagu dla tej szpuli. Starszych
    tagów nie trzeba zapisywać ponownie. Tagi bez `spool_id`
    (w tym OpenTag3D) są odczytywane w celu pobrania danych filamentu, ale nie są przypisywane.
  - **3DMRP** stosuje aktualny sposób zapisu od v0.8.1. Starsze powiązania
    są aktualizowane przy następnym odczycie.
  - **Spool Studio** v3 po potwierdzeniu konwertuje tagi zapisane we własnym starszym
    formacie identyfikatora szpuli sprzed wprowadzenia SpoolLink. Stabilna wersja v2 pozostaje
    dostępna dla starszego oprogramowania układowego bez SpoolLink.
- **Tagi Spoolmana** oznaczają, że aplikacja odczytuje i zapisuje natywne tagi NFC/RFID
  Spoolmana (v0.27.0 lub nowszy). Działa więc, gdy [Przechowywanie UID tagów](#card-uid-storage) jest ustawione na **Natywne tagi Spoolmana**. O ile nie wskazano inaczej, ustaw w aplikacji ten sam sposób przechowywania co na drukarce. Drukarka odczytuje tylko jedno miejsce.
  - **Aplikacje SpoolLink** (Android i iOS) od v0.2.0 pozwalają w **Settings → Tag
    Storage** wybrać **Card UIDs** (domyślnie) lub **Spoolman native tags**.
    Aplikacja odczytuje i zapisuje tylko wybrane miejsce.
  - **SpoolPainter** od v2.5.0 pozwala w **Settings → Spoolman tag storage** wybrać
    **Card UIDs** (domyślnie) lub **Spoolman native tags**. Odczytuje i zapisuje
    tylko wybrane miejsce. Zmiana kopiuje powiązania do nowego miejsca i
    zachowuje poprzednie.
  - **SpoolKid** obsługuje oba miejsca od v0.24, każde z osobnym przełącznikiem.
    Przy odczycie pierwszeństwo ma natywny tag, a ustawienia pozwalają kopiować powiązania między miejscami. Od
    v0.37 aplikacja włącza miejsce odczytywane przez drukarkę i kopiuje do niego powiązania.
  - **Spool Studio** obsługuje oba miejsca od v3.1.0. Od v3.1.3 ustawienie dla każdego serwera pozwala wybrać
    oba miejsca (domyślnie, z pierwszeństwem natywnego tagu przy odczycie), tylko
    `card_uids` lub tylko natywne tagi. W ustawieniach można też skopiować powiązania `card_uids`
    do natywnych tagów.
  - **FilaSpool** w Spoolmanie v0.27.0 lub nowszym zapisuje w obu miejscach, więc
    działa z każdym ustawieniem drukarki. Taką informację podał autor.
    Nie można było jej sprawdzić, ponieważ aplikacja ma zamknięty kod źródłowy.
- **Kod źródłowy** najnowszego wydania każdej aplikacji poza FilaSpool jest
  publiczny.
  - **SpoolKid** udostępniał kod na licencji MIT do v0.9, po czym rozwój prowadzono prywatnie.
    Kod jest ponownie publiczny od v0.34 (listopad 2026), tym razem na licencji AGPL-3.0.
  - **3DMRP** ma publiczne repozytorium bez pliku licencji.
- Obsługa Androida w 3DMRP dotyczy mobilnego klienta NFC w Chrome (API
  Web NFC). Serwer farmy druku działa tylko w systemie Windows.
- Aplikacje zapisujące na tagach dane filamentu (materiał, kolor, temperatury)
  wymieniono w sekcji [Format RFID i budowa czytnika](design/rfid.md#apps).

## Czytniki zewnętrzne {#external-readers}

Czytniki społeczności zgłaszają wykryte tagi do tego samego webhooka `filament_detect/set` co wbudowane czytniki drukarki. Aby znaleźć w Spoolmanie szpulę według UID, czytnik musi zgłosić UID każdego wykrytego tagu, także takiego, którego danych nie umie odczytać. Tak działa [OpenRFID](design/rfid.md#enabling-openrfid), gdy analiza tagu się nie powiedzie. Wywołanie bez `info` zachowuje tag przypisany do gniazda. Aby wyczyścić gniazdo, wyślij puste `info` i `"clear": 1`. Zobacz [Zasady ustawiania danych](design/filament_detect.md#set-semantics).

| Projekt | Autor | Obsługa SpoolLink | Kod źródłowy | Wsparcie autora |
|---------|--------|--------------------|--------|---------------------|
| Zewnętrzny, wasikuss: [snapmaker-u1-remote-rfid-reader](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) | [wasikuss](https://github.com/wasikuss) | Częściowa. Zgłasza tag tylko wtedy, gdy jego treść jest poprawnym JSON w formacie OpenSpool. Nie zgłasza pustych ani nieczytelnych tagów ani tagów producentów, więc nie można ustalić odpowiadających im szpul według UID | [GitHub](https://github.com/wasikuss/snapmaker-u1-remote-rfid-reader) (MIT) | — |
| Zewnętrzny, baze: [snapmaker-u1-drybox-nfc-reader](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) | [baze](https://gitlab.com/baze) | Pełna. Domyślnie zgłasza UID każdego wykrytego tagu (tryb „UID-only”). Opcjonalny tryb pełnego odczytu przesyła również dane OpenSpool, ale pomija tagi niezgodne z OpenSpool | [GitLab](https://gitlab.com/baze/snapmaker-u1-drybox-nfc-reader) (CC BY-NC 4.0) | — |

Szczegóły sprzętu i konfiguracji obu czytników znajdziesz w sekcji [Format RFID i budowa czytnika](design/rfid.md#readers).

## Polecenia G-code {#gcode-commands}

### `SET_SPOOL_ID` {#set_spool_id}

Przypisz szpulę ze Spoolmana do kanału ekstrudera. Polecenie odczytuje UID tagu RFID na kanale, wiąże go ze szpulą, aby późniejszy odczyt znalazł ją automatycznie, i stosuje dane filamentu do kanału:

```
SET_SPOOL_ID LANE=E0 SPOOL_ID=5
```

| Parametr | Domyślnie | Opis |
|-----------|---------|-------------|
| `LANE` | — | Nazwa toru (np. `E0`) rozpoznawana przez [AFC-Lite](afc-lite.md), gdy jest włączone, lub bezpośrednio według nazwy |
| `CHANNEL` | — | Indeks kanału ekstrudera (`0`–`3`), używany zamiast `LANE` |
| `SPOOL_ID` | `0` | ID szpuli w Spoolmanie. `0` usuwa przypisanie oraz powiązanie tagu kanału ze Spoolmanem, więc kolejny odczyt nie przypisze go ponownie |

Makro dostarcza sama integracja ze Spoolmanem. Jest dostępne zawsze, gdy jest włączona, niezależnie od AFC-Lite. Jest pomijane, gdy zainstalowano AFC-Klipper-Add-On (`AFC_utils.py` w `extras` Klippera), który ma własne `SET_SPOOL_ID`.

Jako G-code czeka na zakończenie bieżących poleceń, np. ładowania filamentu. [Punkt końcowy przypisywania](#assign-endpoint) nie czeka.

## Punkt końcowy przypisywania {#assign-endpoint}

`POST /server/spoollink/assign` (JSON-RPC `server.spoollink.assign`) działa jak `SET_SPOOL_ID` bez G-code, więc można go użyć w trakcie ładowania filamentu do ekstrudera. Korzysta z niego Menedżer filamentu.

```bash
curl -s http://<host>/server/spoollink/assign \
  -H 'Content-Type: application/json' \
  -d '{"channel": 0, "spool_id": 5}'
```

| Parametr | Domyślnie | Opis |
|-----------|---------|-------------|
| `channel` | — | Indeks kanału ekstrudera (`0`–`3`) |
| `spool_id` | — | ID szpuli w Spoolmanie. `0` usuwa przypisanie i powiązanie tagu |
| `card_uid` | `""` | UID tagu RFID w zapisie szesnastkowym. Jeśli puste, używany jest tag kanału |

Po przypisaniu szpuli zwraca `channel`, `spool_id` oraz użyte `card_uid` albo błąd. W odróżnieniu od `SET_SPOOL_ID SPOOL_ID=0` usunięcie przypisania zachowuje kalibrację przepływu ekstrudera.

Szpula musi istnieć. Jeśli Spoolman nie zwróci żądanej szpuli, żadne dane nie zostaną zastosowane, nawet jeśli tag jest powiązany z inną szpulą.

## Dziennik usuwania przypisań szpul {#spool-drop-log}

Aby ustalić, dlaczego głowica traci przypisanie szpuli, włącz **Zapisuj usunięcia przypisań szpul Spoolmana** (`log_spool_drops` w sekcji `[spoolman]` pliku `extended2.cfg`, domyślnie wyłączone). Przy każdej zmianie ID szpuli głowicy na `0`, także po ponownym uruchomieniu Klippera, do `moonraker.log` trafia jeden wiersz:

```
[spoollink] spool drop: {"ch": 0, "spool_id": 5, "CARD_UID": "04A1B2C3", "SKU": 0, "CARD_EVENT_TIME": 812.4, "klippy_ready": true, "spoolman_connected": true}
```

`ch` to kanał (`0`–`3`), a `spool_id` to poprzednia szpula. Pozostałe wartości pochodzą z chwili usunięcia przypisania.

## Diagnostyka {#troubleshooting}

### Aktualizacje na żywo ze Spoolmana nie działają w Fluidd {#live-updates-from-spoolman-do-not-work-in-fluidd}

Fluidd zgłasza „Live updates from Spoolman aren't working”, a Spoolman zapisuje `Refused a websocket handshake from an untrusted origin`. Przeglądarka łączy się ze Spoolmanem bezpośrednio po te aktualizacje, a Spoolman odrzuca połączenia ze stron udostępnianych pod innym adresem.

Ustaw `SPOOLMAN_CORS_ORIGIN` w środowisku Spoolmana na adres, pod którym otwierasz Fluidd lub Mainsail, wraz z `http://`, i uruchom ponownie Spoolmana. Oddziel adresy przecinkami:

```yaml
environment:
  - SPOOLMAN_CORS_ORIGIN=http://u1.local,http://192.168.1.50
```

`SPOOLMAN_CORS_ORIGIN=*` dopuszcza każdy adres, więc dowolna odwiedzana strona może odczytać i zmienić dane Spoolmana. Używaj tej wartości tylko w zaufanej sieci. Zobacz [#703](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/issues/703).

## Znane konflikty {#known-conflicts}

- **Pozostałe makra Spoolmana sprzed SpoolLink.** Jeśli wcześniej skonfigurowano Spoolmana
  ręcznie, np. przez społecznościowy plik Klippera w stylu `spoolman_multi_tool` z `CHANGE_SPOOL` i powiązanymi makrami, plik może kolidować z integracją SpoolLink. Klipper może się wtedy nie uruchomić i zgłosić błąd taki jak:

  ```
  [Errno 2] No such file or directory: '/printer_data/config/variables.cfg'
  ```

  Zmień nazwę starego pliku lub go usuń przed włączeniem Spoolmana, np. dodając rozszerzenie `.bak`. Przykład zgłoszenia i obejście znajdziesz w [#567](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/567#issuecomment-5118303479).

## Ograniczenia {#limitations}

- Spoolman musi być osiągalny z drukarki przez HTTP.
- Tworzenie szpul i przypisywanie RFID wymagają aktualnego API v1 Spoolmana.
- Sprawdzanie powiązań UID używa tego samego limitu 1000 szpul co SpoolLink.
- Odczyt tagu niepowiązanego ze szpulą jest odnotowywany wyłącznie w
  `moonraker.log`. Konsola Klippera nie wyświetla tego zdarzenia.

Format danych, dodatkowe pola i sposób współpracy komponentów opisano w [uwagach projektowych](design/spoolman.md). Stan toru AFC, w którym widnieje `spool_id`, opisano w sekcji [AFC-Lite](afc-lite.md).
