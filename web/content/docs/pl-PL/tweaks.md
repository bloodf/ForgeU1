---
title: "Dostosowania Klippera"
---

# Dostosowania Klippera {#klipper-tweaks}

Zaawansowane eksperymentalne zmiany konfiguracji Klippera i funkcji drukarki. Zmienisz je w interfejsie WWW [konfiguracji oprogramowania układowego](firmware_config.md). **Typ stołu grzewczego** jest w **Ustawienia → Komponenty Snapmaker**, **Bezpieczne wstrzymanie druku obiekt po obiekcie** i **Przetwarzanie obiektów do siatki adaptacyjnej** znajdują się w **Ustawienia → Preferencje druku**, a pozostałe ustawienia z tej strony są w **Ustawienia → Dostosowania**. Ustawienia powodujące ponowne uruchomienie Klippera są blokowane w trakcie aktywnego druku.

> **Ostrzeżenie**: Te funkcje eksperymentalne mogą zmieniać niskopoziomowe ustawienia drukarki. Używaj ich ostrożnie i dokładnie obserwuj drukarkę po włączeniu.

## Płyty główne z układem `gd32h757` {#mainboards-with-the-gd32h757-chip}

Niektóre drukarki mają płytę główną z układem `gd32h757`. Wczytują `printer_v2.cfg` zamiast `printer.cfg` i sterują silnikami X, Y i Z bez sterowników TMC. Aby to sprawdzić, poszukaj `Main MCU model:` w dzienniku systemowym.

Na tych płytach głównych ustawienia **Automatyczne strojenie TMC**, **Zmniejszony prąd TMC**, **Mocniejsze chłodzenie sterowników silników** i **Maksymalna prędkość** są ukryte, ponieważ są przeznaczone dla płyty ze sterownikami TMC. Pełne rozszerzenie AFC-Klipper-Add-On też jest ukryte. Pozostałe ustawienia i własne pliki w `extended/klipper/` działają normalnie.

Pliki w `extended/klipper/` nie mogą używać `[tmc2240 stepper_x]`, `[tmc2240 stepper_y]` ani `[tmc2209 stepper_z]`, bo Klipper się nie uruchomi. Jeśli pozostał tam `tmc_autotune.cfg`, `tmc_current.cfg` lub `10_max_speed.cfg`, usuń go.

Szczegóły znajdziesz w sekcji [Wersje drukarki](design/printer_versions.md).

## Automatyczne strojenie TMC {#tmc-autotune}

Dostosowuje rejestry przerywacza prądu i opóźnienia w trybie SpreadCycle w sterownikach silników krokowych TMC2240 osi X i Y.

Fabryczne oprogramowanie `2.2.0` uruchamia sterowniki TMC2240 osi X i Y w trybie SpreadCycle (progi StealthChop i CoolStep są wyłączone) i stosuje `TOFF=5`, `TBL=1`, `HSTRT=7`, `HEND=8`, `TPFD=2` oraz `SLOPE_CONTROL=2` przez `SET_TMC_FIELDS` po bazowaniu. Ponieważ rejestry StealthChop (`driver_PWM_*`) i CoolStep (`driver_SE*`) nie mają wpływu w fabrycznym trybie SpreadCycle, `tmc_autotune.cfg` pomija je i zachowuje tylko aktywne parametry SpreadCycle (`driver_TOFF`, `driver_HSTRT`, `driver_HEND: 9`, `driver_TBL`, `driver_TPFD`, `driver_MULTISTEP_FILT`, `driver_IHOLDDELAY` i `driver_IRUNDELAY`).

**Działanie:**
- Zwiększa `driver_HEND` z fabrycznego `8` do `9` na `stepper_x` i `stepper_y` (zmianę uwzględnia również makro `SET_TMC_FIELDS` po bazowaniu)
- Ustawia `driver_MULTISTEP_FILT: True`, `driver_IHOLDDELAY: 12` i `driver_IRUNDELAY: 0`
- Zachowuje fabryczne `driver_TOFF: 5`, `driver_HSTRT: 7`, `driver_TBL: 1` i `driver_TPFD: 2`

**Ryzyko:**
- Może zmienić rezonans silników lub spowodować ich silniejsze nagrzewanie
- Może zmniejszyć moment obrotowy lub powodować gubienie kroków przy dużym obciążeniu
- Zmienia niskopoziomowe parametry sterowników, zastępując ustawienia fabryczne

**Zalecenia:**
- Po włączeniu lub wyłączeniu tego dostosowania ponownie skalibruj kompensację drgań silników (Input Shaper / `SHAPER_CALIBRATE`)
- Podczas pierwszego użycia obserwuj temperaturę silników
- Przed drukiem produkcyjnym sprawdź działanie na prostych wydrukach
- Wyłącz opcję, jeśli pojawią się problemy

**Konfiguracja:** Ustaw w sekcji **Ustawienia → Dostosowania → Automatyczne strojenie TMC** w interfejsie WWW konfiguracji oprogramowania układowego. Ustawienie zablokowane podczas aktywnego druku.

## Mocniejsze chłodzenie sterowników silników {#driver-fan-boost}

**Ustawienia → Dostosowania → Mocniejsze chłodzenie sterowników silników** jest domyślnie wyłączone. Na płytach głównych z TMC2240 pozwala zwiększyć prędkość wentylatora zasilacza zależnie od temperatury sterowników X i Y. Cieplejszy sterownik ustala minimum 40% przy 55 °C, które rośnie do 100% przy 75 °C. Ograniczenie przestaje obowiązywać poniżej 52 °C lub gdy brakuje odczytów temperatury obu sterowników. Fabryczne reguły dyszy nadal mogą zażądać wyższej prędkości.

Uruchom `DRIVER_FAN_STATUS` w konsoli Klippera, aby zobaczyć obie temperatury, wartość podbicia i prędkość wentylatora zasilacza. Wentylator może pracować głośniej, gdy sterowniki są rozgrzane.

## Zmniejszony prąd TMC {#tmc-reduced-current}

Zmniejsza prąd roboczy silników krokowych osi X i Y z 1,2 A do 1,0 A.

**Działanie:**
- Zmniejsza prąd silników osi X i Y do 1,0 A
- Zmniejsza ilość ciepła wydzielanego przez silniki
- Wycisza pracę silników

**Ryzyko:**
- Może powodować gubienie kroków przy dużym obciążeniu lub szybkich ruchach
- Może powodować przesunięcia warstw przy wymagających wydrukach
- Może obniżać dokładność pozycjonowania przy dużym przyspieszeniu

**Zalecenia:**
- Po włączeniu lub wyłączeniu tego dostosowania ponownie skalibruj kompensację drgań silników (Input Shaper / `SHAPER_CALIBRATE`)
- Po włączeniu obserwuj jakość wydruków
- Zwracaj uwagę na przesunięcia warstw i problemy z pozycjonowaniem
- Wyłącz opcję, jeśli pojawią się problemy z ruchem

**Konfiguracja:** Ustaw w sekcji **Ustawienia → Dostosowania → Zmniejszony prąd TMC** w interfejsie WWW konfiguracji oprogramowania układowego. Ustawienie zablokowane podczas aktywnego druku.

## Maksymalna prędkość {#max-speed}

Zwiększa limity ruchu XY i przyspiesza zmianę narzędzi. Zmienia wyłącznie ustawienia ruchu. Rejestry sterowników silników krokowych i bazowanie bez czujników pozostają bez zmian.

Oba poziomy przekraczają limity ruchu, z którymi Snapmaker dostarcza drukarkę. Poniższa kolumna `Stock` podaje konfigurację znamionową, a każda wartość po jej prawej stronie wykracza poza specyfikację urządzenia. Wartości sprawdziła społeczność. Producent ich nie zatwierdził, a wyższa prędkość przyspiesza zużycie drukarki.

Wartości pochodzą od [@JNP-1](https://github.com/JNP-1/Snapmaker-U1-Config).

**Dwa poziomy:**

| | Fabryczna | Zrównoważona | Agresywna |
|---|---|---|---|
| Maksymalna prędkość XY | 500 mm/s | 600 mm/s | 750 mm/s |
| Maksymalne przyspieszenie | 20000 mm/s² | 22000 mm/s² | 25000 mm/s² |
| Prędkość zmiany narzędzia | 400 mm/s | 550 mm/s | 700 mm/s |
| Prędkość wolnego wjazdu do stacji dokującej | 60 mm/s | 40 mm/s | 60 mm/s |
| Prędkość pobierania ze stacji dokującej | 10 mm/s | 30 mm/s | 50 mm/s |
| Przyspieszenie zmiany narzędzia | 5000 mm/s² | 12000 mm/s² | 25000 mm/s² |

**Wybór poziomu:** Zacznij od `Balanced` i przejdź na `Aggressive` dopiero wtedy, gdy zmiany narzędzi są niezawodne. W `Balanced` celowo ustawiono prędkość wjazdu do stacji dokującej poniżej fabrycznej. Ten ruch jest krótki, a nieco wolniejszy dojazd jest zamierzony.

**Wymagania:**
- Prawidłowo skalibrowane pozycje stacji dokujących
- Prawidłowe napięcie pasków
- Kompensacja drgań skalibrowana dla drukarki (uruchom `SHAPER_CALIBRATE`)
- Niezawodne zmiany narzędzi w konfiguracji fabrycznej

**Ryzyko:**
- Szybsze zużycie z powodu pracy drukarki powyżej limitów znamionowych
- Zderzenia ze stacjami dokującymi przy nieprawidłowych pozycjach stacji
- Przesunięcia warstw i gubienie kroków pod dużym obciążeniem
- Wyższe temperatury sterowników i silników
- Ślady drgań i inne wady wydruku, jeśli kompensacja drgań nie jest skalibrowana

**Zalecenia:**
- Przed włączeniem wykonaj pełną kalibrację drukarki
- Zacznij od `Balanced` i małego wydruku próbnego. Obserwuj pierwsze zmiany narzędzi
- Wyłącz, jeśli pojawią się problemy z ustawieniem stacji dokujących lub przesunięcia warstw

**Uwaga:** Tego dostosowania nie można łączyć z opcją [Zmniejszony prąd TMC](#tmc-reduced-current). Praca silników X i Y przy 1,0 A z podwyższonymi limitami prędkości nie została sprawdzona. Konfiguracja oprogramowania układowego odrzuca to połączenie i wskazuje, które dostosowanie najpierw wyłączyć. Z maksymalną prędkością można używać opcji [Automatyczne strojenie TMC](#tmc-autotune), ponieważ obie opcje nie zmieniają już żadnego wspólnego ustawienia.

**Konfiguracja:** Tę funkcję można skonfigurować **tylko** w interfejsie WWW konfiguracji oprogramowania układowego. Konfiguracja ręczna nie jest obsługiwana.

## Typ stołu grzewczego {#heated-bed-type}

Wybiera konfigurację zainstalowanego stołu grzewczego. Domyślnie używa `Stock`. Wybierz `R3men Graphite Bed` tylko wtedy, gdy zamontowano ten stół.

**Działanie:**
- Stosuje definicję termistora R3men i ustawienia grzałki stołu, w tym temperaturę maksymalną 120°C
- Ustawia pozycję krańcową i maksymalną osi Z na 265 mm, a ruchy parkowania ogranicza do 260,5 mm
- Uruchamia Klippera ponownie po zmianie wyboru

**Uwaga dotycząca termistora:** Zarówno stół fabryczny, jak i stół R3men używają standardowego termistora NTC 100K. Konfiguracja R3men stosuje inną wartość beta (`4157.62`), aby celowo przesunąć odczyt temperatury. Stół jest więc gorętszy, niż pokazuje odczyt. R3men dodał to przesunięcie, aby narożniki stołu zbliżyły się do temperatury zadanej, i podaje wartość w swojej [instrukcji montażu](https://www.r3men.com/products/graphite-heated-bed-for-snapmaker-u1). Obliczenia względem tabeli fabrycznego czujnika:

| Wskazywana | Rzeczywista |
|-------|--------|
| 50°C | 51,5°C |
| 60°C | 62,2°C |
| 80°C | 82,9°C |
| 100°C | 103,7°C |
| 120°C (limit) | 123,9°C |

R3men określa temperaturę znamionową stołu na maksymalnie 130°C. Wybór konfiguracji R3men jest opcjonalny, ale powoduje wybranie `sensor_type: R3men_bed`, co wymaga definicji termistora R3men. Opcja R3men zmienia również opisane wyżej ustawienia grzałki i osi Z.

Aby wyłączyć przesunięcie wynikające z wartości beta i zachować pozostałe ustawienia R3men:
1. Wybierz `R3men Graphite Bed` w konfiguracji oprogramowania układowego
2. Otwórz `extended/klipper/r3men_bed.cfg` we Fluidd lub Mainsail
3. Zastąp `sensor_type: R3men_bed` wartością `sensor_type: Generic 3950`
4. Zapisz plik i uruchom Klippera ponownie

`Generic 3950` to wbudowany typ termistora w Klipperze i nie wymaga własnej definicji. Konfiguracja oprogramowania układowego nie umożliwia osobnego wyboru termistora. Ponowne wybranie `R3men Graphite Bed` nadpisze plik i przywróci `sensor_type: R3men_bed`, więc w razie potrzeby powtórz edycję.

**Ryzyko:**
- Wybranie konfiguracji R3men dla innego stołu ustawia parametry grzałki i osi Z przeznaczone dla innego sprzętu
- Niewłaściwe ustawienia grzałki lub osi Z mogą spowodować niebezpieczne nagrzewanie lub ruch

**Zalecenia:**
- Ustaw **Wysokość druku** na 260,5 mm w ustawieniach drukarki w slicerze. Stół R3men jest grubszy i ogranicza zakres ruchu osi Z
- Przed wybraniem tej opcji upewnij się, że zamontowano grafitowy stół grzewczy R3men
- Uważnie obserwuj drukarkę podczas pierwszego nagrzewania stołu i pierwszego ruchu osi Z
- Po ponownym zamontowaniu fabrycznego stołu wybierz `Stock` przed nagrzewaniem lub bazowaniem. Do tego czasu obowiązują limit 120°C, przesunięcie temperatury i wysokość Z 265 mm

**Konfiguracja:** Wybierz zamontowany stół w sekcji **Ustawienia → Komponenty Snapmaker → Typ stołu grzewczego** w interfejsie WWW konfiguracji oprogramowania układowego. Potwierdź ostrzeżenie. Klipper uruchomi się ponownie, aby zastosować wybór.

## Bezpieczne wstrzymanie druku obiekt po obiekcie {#print-by-object-safe-pause}

Zapobiega zderzeniom głowicy z wyższymi ukończonymi obiektami przy wstrzymywaniu i wznawianiu druku obiekt po obiekcie.

**Działanie:**
- Resetuje `INNER_PAUSE.max_printed_z` do `0.0` w `PRINT_START`
- Zwiększa `max_printed_z` w `SET_PRINT_STATS_INFO` za każdym razem, gdy bieżące Z przekracza zapisaną wartość, dzięki czemu slicery resetujące `CURRENT_LAYER` dla każdego obiektu nie usuwają zapamiętanej wysokości
- Przy wstrzymaniu opuszcza stół o większą z dwóch wartości: fabryczne 5 mm albo odległość potrzebną do ominięcia `max_printed_z` z ustawionym odstępem (domyślnie `2.0` mm lub `5.0` mm), z ograniczeniem do `move_z_max_heigh`
- Przy wznowieniu przekazuje `XY_FIRST=1` do `RESUME_BASE`, aby głowica przesunęła się poziomo nad aktywnym obiektem, zanim stół się podniesie
- Przy ustawieniu `Disabled` pomija zarówno dodatkowy odstęp w osi Z w `INNER_PAUSE`, jak i `XY_FIRST=1` w `INNER_RESUME`, aby przywrócić fabryczne wstrzymywanie i wznawianie

**Opcje:**
- `Enabled — 2 mm clearance` (domyślnie): omija najwyższy wydrukowany obiekt z odstępem 2 mm
- `Enabled — 5 mm clearance`: omija najwyższy wydrukowany obiekt z odstępem 5 mm
- `Disabled`: używa fabrycznego opuszczenia stołu podczas wstrzymania i ruchu po skosie podczas wznowienia

**Konfiguracja:** Ustaw w sekcji **Ustawienia → Preferencje druku → Bezpieczne wstrzymanie druku obiekt po obiekcie** w interfejsie WWW konfiguracji oprogramowania układowego. Ustawienie zablokowane podczas aktywnego druku.

## Makra cyklu druku Klippera {#klipper-lifecycle-hooks}

Uruchamia własne makra `gcode_macro` zarejestrowane z prefiksami `_PRINT_START_`, `_PRINT_END_` i `_CANCEL_PRINT_` przez rozszerzenie Klippera `print_hooks` (`RUN_PRINT_HOOKS`). Przykłady znajdziesz w sekcji [Makra cyklu druku Klippera](klipper_hooks.md).

**Działanie:**
- Uruchamia pasujące makra w kolejności alfabetycznej według nazwy
- Każde makro ma własną obsługę błędów. Gdy jedno zawiedzie, błąd zostaje odnotowany w dzienniku i wyświetlony w konsoli, a pozostałe makra i makro wywołujące kontynuują działanie
- Uruchamia makra `_CANCEL_PRINT_` po `TURN_OFF_HEATERS` w `CANCEL_PRINT`, aby grzałki były wyłączone przed wykonaniem któregokolwiek makra anulowania
- Zabezpiecza wywołania makr w `fluidd.cfg` za pomocą `{% if 'print_hooks' in printer %}`, aby brak konfiguracji nie powodował błędu nieznanego polecenia

**Opcje:**
- `Enabled (Error-Isolated)` (domyślnie): ustawia `enabled: True` w `extended/klipper/01_print_hooks.cfg`
- `Disabled`: ustawia `enabled: False` w `extended/klipper/01_print_hooks.cfg`, aby pominąć wszystkie makra cyklu druku

**Konfiguracja:** Ustaw w sekcji **Ustawienia → Dostosowania → Makra cyklu druku Klippera** w interfejsie WWW konfiguracji oprogramowania układowego. Ustawienie zablokowane podczas aktywnego druku.

## Przetwarzanie obiektów do siatki adaptacyjnej {#object-processing-for-adaptive-mesh}

Włącza przetwarzanie obiektów w menedżerze plików Moonrakera na potrzeby siatki adaptacyjnej.

**Działanie:**
- Przetwarza pliki G-code, aby wydobyć informacje o obiektach
- Wyznacza granice na potrzeby poziomowania z siatką adaptacyjną
- Umożliwia ustawienia i sterowanie drukiem osobno dla każdego obiektu

**Ryzyko:**
- Może powodować bardzo długie przetwarzanie dużych plików G-code (> 100 MB)
- Może znacznie opóźnić przesyłanie plików
- Wysyłanie zadań z Snapmaker Orca może długo pozostawać na 100%
- Powoduje duże zużycie pamięci podczas przetwarzania plików
- Może opóźnić rozpoczęcie druku

**Ważne:**
- Samo włączenie tego ustawienia nie wystarcza do korzystania z siatki adaptacyjnej
- Zmień też początkowy G-code slicera, aby używał `BED_MESH_CALIBRATE ADAPTIVE=1`
- To polecenie mówi Klipperowi, aby utworzył siatkę tylko na obszarze, na którym będą drukowane obiekty

**Zalecenia:**
- **Zalecane ustawienie:** Zamiast tej opcji włącz `Exclude Object` w ustawieniach slicera
- Etykiety obiektów generowane przez slicer są bardziej niezawodne i nie wymagają przetwarzania na serwerze
- Włącz przetwarzanie obiektów przez Moonrakera tylko wtedy, gdy slicer nie obsługuje wykluczania obiektów
- Wyłącz tę opcję, jeśli często drukujesz z dużych plików G-code
- Po włączeniu obserwuj czas przesyłania plików
- Jeśli przetwarzanie trwa za długo, rozważ podzielenie dużych modeli na mniejsze wydruki

**Konfiguracja:** Tę funkcję można skonfigurować **tylko** w interfejsie WWW konfiguracji oprogramowania układowego. Konfiguracja ręczna nie jest obsługiwana.

## Wymuś automatyczne poziomowanie stołu {#force-auto-bed-leveling}

Zastępuje preferencję kalibracji siatki stołu drukarki, aby siatka była mierzona przed każdym wydrukiem.

- **Wymuś pełną siatkę**: wykonuje pełny pomiar siatki przed każdym wydrukiem (`extended/klipper/bed_leveling_force.cfg`).
- **Wymuś siatkę adaptacyjną**: mierzy tylko obszar zajmowany przez drukowane obiekty (`extended/klipper/bed_leveling_adaptive_force.cfg`). Siatka adaptacyjna wymaga włączenia **Exclude Object** w slicerze, aby Klipper otrzymał granice obiektów. Bez nich wykonywany jest pełny pomiar.
- **Wyłączone** (domyślnie): stosuje zwykłe preferencje druku Snapmaker.

Ustaw w sekcji **Ustawienia → Preferencje druku → Wymuś kalibrację siatki stołu**. Ustawienie zablokowane podczas aktywnego druku.

## Wymuś film poklatkowy {#force-timelapse}

Pozwala `TIMELAPSE_START` pominąć ustawienie filmu poklatkowego Snapmaker i nagrywać film poklatkowy zawsze, gdy slicer wywoła odpowiednie makra (`extended/klipper/timelapse_force.cfg`).

Jeśli slicer oferuje obie metody, tryb tradycyjny robi zdjęcie przy każdej zmianie warstwy. Tryb płynny najpierw parkuje głowicę. Wymuszenie nagrywania nie wybiera metody ani nie dodaje brakujących makr.

G-code slicera musi wywoływać `TIMELAPSE_START`, `TIMELAPSE_TAKE_FRAME` i `TIMELAPSE_STOP`.

Ustaw w sekcji **Ustawienia → Preferencje druku → Wymuś film poklatkowy** (domyślnie `disabled`). Ustawienie zablokowane podczas aktywnego druku.

## Inteligentna kalibracja przepływu {#smart-flow-calibration}

Pomija kalibrację przepływu przed drukiem dla głowic, w których od ostatniej udanej kalibracji przepływu nie rozładowano, nie usunięto, nie zmieniono ani nie przypisano ponownie załadowanego filamentu.

**Działanie:**
- Śledzi stan toru i sygnaturę filamentu (w tym `filament_spool_id`, jeśli zdefiniowano je w `print_task_config`, więc bezpośrednie przypisania SpoolLink unieważniają stan toru)
- Sprawdza tory zarówno z `_PRINT_START_SMART_FLOW`, jak i wewnątrz makr opakowujących kalibrację i wstępne nagrzewanie, dzięki czemu działa również przy wyłączonych makrach cyklu druku Klippera
- Oznacza tor jako prawidłowo skalibrowany tylko wtedy, gdy kalibracja przepływu się powiedzie (`SUCCESS=1` z `flow_calibrator.py`), dzięki czemu wartości awaryjne nie trafiają do pamięci podręcznej
- Używa osobnego dowiązania symbolicznego `smart_flow_save_variables.cfg` zarządzanego przez `klipper.d/20-smart-flow-vars.sh`, które nie dodaje `[save_variables]`, gdy inna aktywna konfiguracja, np. `multiACE`, już go definiuje
- Udostępnia makra `SMART_FLOW_RESET` i `SMART_FLOW_MARK_VALID`, które przyjmują opcjonalny parametr `EXTRUDER=0..3`

**Konfiguracja:** Wybierz **Ustawienia → Preferencje druku → Inteligentna kalibracja przepływu** (domyślnie `disabled`). Ustawienie jest zablokowane podczas druku.

## Szybkie chłodzenie dyszy {#fast-nozzle-cooldown}

Eksperymentalne wspomaganie wentylatorem chłodzenia wydruku podczas końcowego chłodzenia dyszy przed precyzyjnym bazowaniem osi Z. Włącz je w **Ustawienia → Preferencje druku → Szybkie chłodzenie dyszy**. Domyślnie jest wyłączone, a ustawienie jest zablokowane podczas druku.

W początkowym G-code slicera znajdź ostatnie polecenie `M109` dla aktywnej dyszy po `FINELY_CLEAN_NOZZLE_STAGE_2` i przed precyzyjnym `G28 Z`. Zastąp tylko to polecenie oczekiwania przez `FAST_NOZZLE_COOLDOWN S=<temperature>`, zachowując temperaturę zadaną przez slicer. Na przykład zamień `M109 S130` na `FAST_NOZZLE_COOLDOWN S=130`. Zachowaj oba etapy czyszczenia dyszy, polecenia wentylatora dodatkowego oraz wszystkie etapy bazowania i sondowania.

Polecenie wykonuje fabryczne `M109` z tą samą temperaturą zadaną. Gdy opcja jest włączona, podczas chłodzenia uruchamia również wentylator chłodzenia wydruku i przywraca jego wcześniejszą prędkość około 5 °C powyżej temperatury zadanej. Opcja `settle_margin` w konfiguracji `[fast_nozzle_cooldown]` określa ten margines w °C. Pozostaw pozostałe polecenia `M109`, w tym oczekiwanie przy zmianie głowicy i kalibracji przepływu.

## Sterowanie wentylatorem wyciągowym {#exhaust-fan-controls}

Dodaje opcjonalną blokadę ręcznie ustawionej prędkości oraz minimalny przepływ powietrza dla wentylatora wyciągowego oczyszczacza w trybach zatrzymywania ciepła w komorze.

**Działanie:**
- **Blokada ręcznej prędkości wentylatora wyciągowego**: gdy aktywny jest tryb komory, ręcznie ustawiona prędkość przez `exhaust_fan` (w tym `0%`) lub `control/purifier` obowiązuje do przejścia trybu w stan bezczynności, zatrzymania druku lub wywołania `SET_PURIFIER EXHAUST_LOCK=0`. Jeżeli komora osiągnie temperaturę krytyczną, wentylator rozpędzi się do pełnej prędkości, a alarm temperatury krytycznej wstrzyma druk
- **Minimalna prędkość wentylatora wyciągowego**: utrzymuje wentylator wyciągowy na poziomie `10%`, `20%` lub `30%` zamiast `0%` w trybie nagrzewania i gorącej komory, gdy blokada ręczna jest nieaktywna

**Konfiguracja:** Wybierz **Ustawienia → Preferencje druku → Blokada ręcznej prędkości wentylatora wyciągowego** oraz **Minimalna prędkość wentylatora wyciągowego** (domyślnie `disabled` i `0%`). Ustawienia są zablokowane podczas druku.

## Kroki na starcie wydruku {#print-start-steps}

Profile U1 w OrcaSlicer wywołują na początku wydruku trzy polecenia fabrycznego firmware. Działają one na głowice używane w wydruku. Drukarka odczytuje je z pliku, więc polecenia działają tak samo niezależnie od tego, czy wydruk uruchomisz z OrcaSlicer, Fluidd, Mainsail, Snapmaker Orca czy z ekranu dotykowego.

| Polecenie | Działanie |
|---|---|
| `SM_PRINT_CHECK_SWITCH_EXTRUDER` | Pobiera każdą głowicę raz, około 5 sekund na każdą |
| `SM_PRINT_AUTO_FEED` | Ładuje filament, który jest w podajniku, ale nie w głowicy |
| `SM_PRINT_PREEXTRUDE_FILAMENT` | Przepłukuje 20 mm filamentu przy pierwszym użyciu głowicy, około 15 sekund na każdą |

Mieszany profil `0.4+0.6 nozzle` w OrcaSlicer nie zawiera tych poleceń. Aby z nich korzystać, skopiuj G-code startowy i zmiany filamentu z profilu 0,4 mm.

Każde polecenie ma ustawienie w **Ustawienia → Preferencje druku**, domyślnie włączone. Ustawienia są zablokowane podczas druku.

| Ustawienie | Po wyłączeniu |
|---|---|
| Sprawdzenie głowic na starcie wydruku | Głowica, której nie da się pobrać, ujawni się przy pierwszym użyciu w wydruku |
| Ładowanie filamentu na starcie wydruku | Wydruk wstrzyma się przy pierwszym użyciu niezaładowanej głowicy. Wznowienie po skończeniu filamentu nadal ładuje nową szpulę |
| Przepłukanie przy pierwszym użyciu | Pierwsze linie każdej głowicy mogą wyjść cienkie |

Przy wyłączonym przepłukiwaniu dysza nie nagrzewa się też przed wydrukiem do temperatury druku i nie stygnie ponownie, co trwa około minuty. G-code startowy, który ekstruduje przed pierwszym `G28 Z`, nie jest zmieniany.

## Czujnik temperatury płyty głównej {#mainboard-temperature-sensor}

Dodaje wpis `[temperature_sensor Mainboard]` korzystający z czujnika Klippera `temperature_host`, aby wyświetlać temperaturę głównego procesora na pulpicie.

- Limity: od `0` do `100` °C (Klipper wyłącza się powyżej `100` °C)
- Wybierz **Ustawienia → Modyfikacje → Czujnik temperatury płyty głównej** (domyślnie `disabled`). Ustawienie jest zablokowane podczas druku.

## Przyspieszenie osi Z {#z-acceleration}

Zmienia `[printer] max_z_accel` z fabrycznych `500` mm/s² na `300`, `200` lub `100` mm/s², aby wyciszyć unoszenie w osi Z.

- Wybierz **Ustawienia → Modyfikacje → Przyspieszenie osi Z** (domyślnie `stock`). Ustawienie jest zablokowane podczas druku.

## Limit czasu bezczynności {#idle-timeout}

Zmienia `[idle_timeout] timeout` z fabrycznych `5` minut (`300` s) na `10`, `20`, `30` lub `60` minut (`600`, `1200`, `1800` lub `3600` s).

- Wybierz **Ustawienia → Modyfikacje → Limit czasu bezczynności** (domyślnie `stock`). Ustawienie jest zablokowane podczas druku.

## Rozdzielczość łuków {#arc-resolution}

Zmienia `[gcode_arcs] resolution` z fabrycznych `0.5` mm na `0.1` mm, aby dzielić łuki na krótsze odcinki. Przy gęstych ruchach po łuku nieznacznie obciąża to procesor hosta.

- Wybierz **Ustawienia → Modyfikacje → Rozdzielczość łuków** (domyślnie `stock`). Ustawienie jest zablokowane podczas druku.

## Wykresy Input Shaper {#input-shaper-graphs}

Włącza `[resonance_tester] debug: 1`, aby `SHAPER_CALIBRATE` i `TEST_RESONANCES` zapisywały podsumowania kompensacji drgań w formacie CSV oraz wykresy PNG, jeśli w Pythonie zainstalowano `matplotlib`.

- Włączenie opcji sprawdza w `python3` dostępność `matplotlib` i informuje, czy można generować wykresy PNG
- Zawiera poprawkę Klippera `14_resonance_tester_debug_shapers.patch`, dzięki której `debug: 1` nie powoduje już wyłączenia z błędem `TypeError` podczas `TEST_RESONANCES`
- Wybierz **Ustawienia → Modyfikacje → Wykresy kompensacji drgań** (domyślnie `disabled`). Ustawienie jest zablokowane podczas druku.

## Konfiguracja {#how-to-configure}

1. Otwórz interfejs WWW drukarki (Fluidd lub Mainsail)
2. W menu wybierz **Konfiguracja oprogramowania układowego**
3. Przejdź do **Ustawienia → Modyfikacje**
4. Wybierz żądaną opcję każdej modyfikacji
5. Potwierdź ostrzeżenie, jeśli się pojawi
6. Klipper uruchomi się ponownie automatycznie, aby zastosować zmiany

Zmiany obowiązują od razu po ponownym uruchomieniu Klippera. Ponowne uruchomienie drukarki nie jest wymagane.

## Szczegóły techniczne {#technical-details}

Modyfikacje działają przez dodawanie, aktualizowanie lub usuwanie plików konfiguracyjnych w `/oem/printer_data/config/extended/`:
- `klipper/01_print_hooks.cfg` – ustawienie włączające lub wyłączające reakcje na zdarzenia druku Klippera (`[print_hooks]`)
- `klipper/pbo_safe_pause.cfg` – dowiązanie symboliczne ustawienia Bezpieczne wstrzymanie druku obiekt po obiekcie (`[gcode_macro _PBO_SAFE_PAUSE_CONFIG]`, brak dla domyślnych 2 mm)
- `klipper/smart_flow_calibration.cfg` i `klipper/smart_flow_save_variables.cfg` – makra inteligentnej kalibracji przepływu i warunkowo tworzone dowiązanie symboliczne `[save_variables]`
- `klipper/fast_nozzle_cooldown.cfg` – włącza wspomaganie wentylatorem dla `FAST_NOZZLE_COOLDOWN`
- `klipper/purifier_exhaust_manual_lock.cfg` i `klipper/purifier_exhaust_min_*.cfg` – ustawienia blokady i minimalnej prędkości wentylatora wyciągowego
- `klipper/host_temperature_sensor.cfg`, `klipper/z_accel_*.cfg`, `klipper/idle_timeout_*.cfg`, `klipper/gcode_arcs_fine.cfg`, `klipper/shaper_graphs.cfg` – opcjonalne modyfikacje Klippera
- `klipper/tmc_autotune.cfg` – parametry SpreadCycle dla TMC AutoTune
- `klipper/tmc_current.cfg` – ustawienia obniżonego prądu
- `klipper/10_max_speed.cfg` – limity ruchu i prędkości zmiany głowicy dla opcji Prędkość maksymalna (oba poziomy korzystają z tego samego pliku)
- `klipper/r3men_bed.cfg` – ustawienia grzałki stołu grafitowego R3men i osi Z
- `moonraker/object_processing.cfg` – ustawienia przetwarzania obiektów w Moonrakerze
- `klipper/print_start_no_toolhead_check.cfg`, `print_start_no_load.cfg`, `print_start_no_purge.cfg` – wyłączone kroki startu wydruku

Główna konfiguracja drukarki automatycznie wczytuje te pliki, jeśli istnieją. Interfejs Konfiguracja oprogramowania układowego może nadpisać ręczne zmiany.

Definicję termistora R3men dostarcza osobno oprogramowanie układowe, a konfiguracja Klippera ją wczytuje.
