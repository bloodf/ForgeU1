---
title: "Ogrzewanie komory DragonBreath i Panda Breath"
---

# Grzałka komory {#chamber-heater}

Snapmaker U1 może sterować zewnętrzną grzałką komory przez Klippera. Płytka [BIQU Panda Breath](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation) obsługuje dwa rodzaje oprogramowania układowego:

- **[DragonBreath](#dragonbreath) — zalecane.** Otwarte oprogramowanie społecznościowe instalowane
  na płytce Panda Breath. Jest aktywnie rozwijane, ma zabezpieczenia działające na urządzeniu i stanowi zalecaną opcję w ForgeU1.
- **[Panda Breath](#panda-breath).** Fabryczne oprogramowanie BIQU, sterowane przez
  API WebSocket.

Oba rozwiązania obsługują grzałkę PTC komory o mocy 300 W z filtracją HEPA i węglową. Klipper widzi je jako standardowe `heater_generic`, więc polecenia temperatury komory ze slicera (`M141`/`M191`) działają bez dodatkowej konfiguracji. **Jednocześnie można włączyć tylko jedno rozwiązanie.**

Jeśli masz już Panda Breath, możesz [przejść na DragonBreath](#migrating-from-panda-breath-no-usb) przez Wi-Fi, bez kabla USB.

## Zagrożenia i gwarancja {#risks-and-warranty}

> Poniższe uwagi dotyczą **obu** grzałek komory. Wynikają z pracy
> U1 w rozgrzanej komorze i dotyczą każdego z tych urządzeń.

### Gwarancja {#warranty}

Montaż i używanie grzałki komory znacząco podnosi temperaturę utrzymującą się wewnątrz obudowy. Elektronika, silniki i inne elementy zużywają się szybciej przy pracy poza ich nominalnymi warunkami. Uszkodzenia spowodowane przegrzewaniem prawdopodobnie nie będą objęte gwarancją. **Używasz na własne ryzyko.**

### Przegrzewanie płyty głównej {#motherboard-overheating}

Płyta główna U1 ma zbyt mały zapas chłodzenia, aby stale pracować przy podwyższonej temperaturze komory. Odnotowano przypadki przerwania wydruku wskutek przegrzania płyty głównej. Główny procesor RK3562 zaczyna obniżać taktowanie po osiągnięciu 85 °C, co ogranicza wydajność Klippera w czasie rzeczywistym i powoduje błędy ruchu lub komunikacji.

**Przed użyciem grzałki komory zamontuj dodatkowe aktywne chłodzenie płyty głównej.**

Rozwiązania do samodzielnego wydrukowania dostępne na MakerWorld:

- [Snapmaker U1 MCU Mainboard Cooler Fan Holder](https://makerworld.com/pl/models/2396929-snapmaker-u1-mcu-mainboard-cooler-fanholder) — chłodzi całą płytę główną wraz z procesorem RK3562 (**zalecane**).
- [Cooling of drivers on Snapmaker U1 (6015)](https://makerworld.com/pl/models/2464667-cooling-of-drivers-on-snapmaker-u1-6015) — chłodzi tylko sterowniki silników krokowych. **Nie** chłodzi głównego procesora RK3562 i samo nie wystarcza.

Zobacz także [Quick overview on fan mods applied for Snapmaker U1](https://www.reddit.com/r/SnapmakerU1/comments/1tlk27r/quick_overview_on_fan_mods_applied_for_snapmaker/) — wątek społecznościowy o innych modyfikacjach wentylatorów (do oceny).

---

# DragonBreath {#dragonbreath}

[DragonBreath](https://github.com/plastikman/DragonBreath) to otwarte oprogramowanie społecznościowe na płytkę Panda Breath. Steruje tą samą grzałką PTC i dmuchawą filtra, dodaje zabezpieczenia na urządzeniu (kontrolę czujników, ograniczenie temperatury zadanej, redukcję mocy grzałki, wyłączenie przy przegrzaniu, nadmuch podczas stygnięcia i nadzór komunikacji) oraz integruje się z Klipperem jako `heater_generic`.

> ⚠️ **Bezpieczeństwo.** DragonBreath steruje grzałką **zasilaną z sieci** i jest dostarczany **bez
> gwarancji**. Usterka może spowodować przegrzanie, pożar lub uszkodzenia. Używasz na własne ryzyko
> i **nie wolno pozostawiać go bez nadzoru.** Wymagane jest dodatkowe chłodzenie płyty głównej. Zobacz
> [Zagrożenia i gwarancja](#risks-and-warranty).

## Wymagania {#prerequisites}

1. **Zamontuj chłodzenie płyty głównej** zgodnie z sekcją [Zagrożenia i gwarancja](#risks-and-warranty).
2. Płytka Panda Breath **z zainstalowanym oprogramowaniem DragonBreath i skonfigurowana**
   w Twojej sieci. Zobacz [Konfiguracja urządzenia](#device-setup) lub [przejdź z Panda Breath na DragonBreath](#migrating-from-panda-breath-no-usb).
3. **Stała rezerwacja DHCP** dla urządzenia DragonBreath. Klipper łączy się z nim po adresie IP
   przy każdym wydruku, więc adres IP nie może się zmieniać.

## Włączanie {#enabling}

W panelu Konfiguracja oprogramowania układowego pod adresem `http://<printer-ip>/firmware-config/` otwórz **Integracje → Grzałka komory Panda Breath / DragonBreath** i wybierz **DragonBreath (zalecane)**.

Interfejs poprosi Cię o:

- przeczytanie i zaakceptowanie ostrzeżenia przez wpisanie **`I UNDERSTAND`** oraz
- wpisanie **adresu IP** urządzenia DragonBreath.

Włączenie integracji zapisuje konfigurację Klippera i uruchamia go ponownie. **Nie** zmienia urządzenia. DragonBreath sam utrzymuje połączenie z drukarką (zobacz [Użycie](#usage)), więc musi już mieć zainstalowane oprogramowanie i być skonfigurowany.

> Jeśli Panda Breath jest już włączony, wybierz najpierw opcję
> **Wyłączone** lub skorzystaj z opcji
> [Przejdź na DragonBreath](#migrating-from-panda-breath-no-usb). Obie integracje się wykluczają.

![Ustawienie grzałki komory DragonBreath](screenshots/dragonbreath-setting.png)

## Przejście z Panda Breath bez USB {#migrating-from-panda-breath-no-usb}

Jeśli Panda Breath jest już skonfigurowany, panel Konfiguracja oprogramowania układowego udostępnia opcję **Przejdź na DragonBreath**. Zmiana odbywa się przez Wi-Fi, bez kabla USB i ręcznego wgrywania:

1. Wgrywa dołączone oprogramowanie DragonBreath do **nieaktywnej** partycji OTA płytki
   i uruchamia je ponownie z tej partycji. Fabryczne oprogramowanie pozostaje na drugiej partycji, więc zmianę **można cofnąć**.
2. Ustawienia Wi-Fi i Moonrakera są **przenoszone** z konfiguracji fabrycznej przy
   pierwszym uruchomieniu, więc urządzenie ponownie dołącza do sieci bez dodatkowej konfiguracji.
3. Powiązanie Panda Breath jest usuwane, a w jego miejsce trafia
   konfiguracja Klippera dla DragonBreath.

![Przejście na DragonBreath](screenshots/dragonbreath-migrate.png)

Aby cofnąć zmianę, uruchom urządzenie z partycji fabrycznej. Na urządzeniu wybierz **Settings → Maintenance → Boot inactive slot**. Opcja działa, dopóki kolejna aktualizacja DragonBreath nie nadpisze tej partycji.

## Konfiguracja urządzenia {#device-setup}

Jeśli nie przechodzisz z istniejącej integracji, skonfiguruj urządzenie bezpośrednio:

1. **Wgraj DragonBreath.** W **fabrycznym** interfejsie WWW Panda Breath otwórz **Firmware
   Update** i prześlij plik `dragonbreath-<version>.bin` z [wydań DragonBreath](https://github.com/plastikman/DragonBreath/releases). Fabryczne oprogramowanie zapisze plik na nieaktywnej partycji i uruchomi urządzenie z tej partycji.
2. **Wi-Fi.** Przy pierwszym uruchomieniu DragonBreath przenosi dane dostępowe Wi-Fi z konfiguracji
   fabrycznej. Jeśli połączenie nie jest możliwe, np. po zmianie sieci, uruchamia punkt dostępowy **`DragonBreath_XXXX`** z hasłem **`987654321`**. Połącz się z nim, aby automatycznie otworzyć stronę konfiguracji, lub przejdź do `http://192.168.4.1`.
3. **Źródło sterowania.** Na stronie **`/setup`** urządzenia, dostępnej również w portalu punktu dostępowego, ustaw
   **Control source** na **Klipper / Moonraker** (domyślnie) i wpisz adres hosta Moonrakera drukarki. Można wybrać tylko jedno źródło: pozostałe opcje to Bambu, Home Assistant i Klipper-MQTT.
4. **Stała rezerwacja DHCP.** Zarezerwuj adres IP urządzenia. Klipper łączy się z nim po IP przy każdym
   wydruku.

Pełna dokumentacja urządzenia znajduje się w [repozytorium DragonBreath](https://github.com/plastikman/DragonBreath).

## Plik konfiguracyjny {#configuration-file}

Po włączeniu zostanie zapisany plik z ustawieniami połączenia, który możesz edytować:

```
/home/lava/printer_data/config/extended/klipper/dragonbreath.cfg
```

Aby zmienić adres IP lub port, edytuj go w Fluidd, Mainsail lub przez SSH, a następnie uruchom ponownie Klippera:

```ini
[dragonbreath]
host: 192.168.1.100
#port: 80
#token: web
```

- `token` jest wymagany tylko wtedy, gdy ustawisz na urządzeniu **token sterowania** (przechowywany w
  pamięci NVS urządzenia). Klipper przesyła go w nagłówku `X-DragonBreath-Auth`. Pozostaw ten wpis jako komentarz, jeśli nie ustawiono tokenu.
- Grzałkę definiuje plik **zarządzany przez oprogramowanie układowe**
  (`dragonbreath_heater.cfg`), który jest wczytywany automatycznie. **Nie edytuj go**, ponieważ aktualizacje oprogramowania układowego go nadpisują. Plik ogranicza temperaturę zadaną komory do **70 °C**, co jest twardym limitem egzekwowanym przez oprogramowanie DragonBreath.

## Użycie {#usage}

DragonBreath jest widoczny w Fluidd i Mainsail jako grzałka komory (`heater_generic dragonbreath`) oraz przełącznik filtracji. Używaj standardowych poleceń G-code:

| Polecenie | Działanie |
|---------|--------|
| `M141 S45` | Ustawia temperaturę zadaną komory na 45 °C |
| `M191 S45` | Ustawia temperaturę zadaną komory na 45 °C i czeka na jej osiągnięcie |
| `M141 S0` | Wyłącza ogrzewanie komory |

Ustaw temperaturę komory w profilu filamentu w slicerze jak zwykle. Polecenia `M141`/`M191` w początkowym G-code są obsługiwane automatycznie. Przykłady makr startowych, kolejność nagrzewania stołu i komory oraz opis pułapki z kolejnością poleceń w OrcaSlicerze znajdziesz w sekcji [Używanie grzałki komory](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md).

**Dmuchawa filtracji.** Dmuchawa ma tylko dwa stany (`output_pin dragonbreath_filter`). Steruj nią za pomocą `SET_PIN PIN=dragonbreath_filter VALUE=1` (włącz) i `VALUE=0` (wyłącz). Ze względów bezpieczeństwa urządzenie odmawia jej **włączenia** podczas nagrzewania lub stygnięcia. Można ją **wyłączyć** w dowolnej chwili.

**Zasada sterowania.** Nie ma oddzielnych trybów automatycznego i ręcznego. Klipper przesyła temperaturę zadaną i regularnie potwierdza połączenie z urządzeniem. DragonBreath sam utrzymuje zadaną temperaturę i **wyłącza grzałkę z blokadą ponownego włączenia, gdy Klipper przestanie działać**. Za to odpowiada nadzór komunikacji. Komora wykonuje polecenia slicera i makr, a urządzenie zapewnia zabezpieczenie awaryjne.

### Polecenie urządzenia {#native-command}

| Polecenie | Opis |
|---------|-------------|
| `DRAGONBREATH_RESET` | Kasuje zablokowany stan błędu urządzenia DragonBreath |

## Wyłączanie {#disabling}

Ustaw **Integracje → Grzałka komory Panda Breath / DragonBreath → Wyłączone**. Konfiguracja Klippera zostanie usunięta, a Klipper uruchomi się ponownie. Oprogramowanie urządzenia nie zostanie przywrócone. Instrukcję uruchomienia z fabrycznej partycji znajdziesz w sekcji [Przejście z Panda Breath](#migrating-from-panda-breath-no-usb).

## Diagnostyka {#troubleshooting}

**Klipper zgłasza błąd grzałki lub `verify_heater`.** DragonBreath nagrzewa się powoli i podaje temperaturę z rozdzielczością 1 °C. Zarządzana konfiguracja już stosuje łagodniejsze przedziały czasowe `verify_heater`. Jeśli błąd nadal występuje, sprawdź połączenie Wi-Fi między drukarką a urządzeniem.

**Urządzenie nieosiągalne.** Zarezerwuj stały adres DHCP i użyj adresu IP w `dragonbreath.cfg`. Rozpoznawanie nazw przez mDNS może być zawodne.

**Grzałka została zablokowana w trakcie druku.** Układ nadzoru komunikacji wyłącza grzałkę, jeśli połączenie z Klipperem zamilknie. Sprawdź stabilność Wi-Fi, a następnie skasuj blokadę poleceniem `DRAGONBREATH_RESET`.

**Brak dostępu lub utracone połączenie z siecią.** Przytrzymaj na urządzeniu **Power + Auto przez 5 s**, aby usunąć ustawienia sieci i konfigurację oraz wrócić do punktu dostępowego konfiguracji. Oprogramowanie układowe pozostaje na urządzeniu, a grzałka zostaje odłączona.

**Druk nie udaje się lub drukarka uruchamia się ponownie podczas długich wydruków w wysokiej temperaturze.** To objaw przegrzewania płyty głównej. Zobacz [Przegrzewanie płyty głównej](#motherboard-overheating).

---

# Panda Breath {#panda-breath}

Integruje [BIQU Panda Breath](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation) z **fabrycznym** oprogramowaniem układowym. ForgeU1 odtwarza działanie API WebSocket Panda Breath i udostępnia urządzenie jako standardowe `heater_generic` Klippera. Polecenia temperatury komory ze slicera (`M141`/`M191`) działają bez dodatkowej konfiguracji.

> Jeśli konfigurujesz nowe urządzenie lub zależy Ci na rozwijanej integracji, wybierz
> [DragonBreath](#dragonbreath).

## Wymagania {#prerequisites-1}

1. **Zamontuj chłodzenie płyty głównej** zgodnie z sekcją [Zagrożenia i gwarancja](#risks-and-warranty).
2. Urządzenie Panda Breath z oprogramowaniem **v1.0.3 lub v1.0.4**. Wersja v1.0.4 dodaje tylko
   opcjonalny interfejs MQTT dla Home Assistant. Sterowanie przez WebSocket używane przez tę integrację działa tak samo w obu wersjach.
3. **Stałe rezerwacje DHCP** dla drukarki i urządzenia Panda Breath na
   routerze. Adres IP drukarki jest zapisywany w Panda Breath podczas konfiguracji i nie może się zmieniać po ponownym uruchomieniu. Klipper łączy się z Panda Breath po adresie IP przy każdym wydruku.
4. Odłącz i ponownie podłącz zasilanie Panda Breath, a przed włączeniem integracji odczekaj co najmniej 5 sekund.

## Włączanie {#enabling-1}

Włącz integrację w panelu Konfiguracja oprogramowania układowego w sekcji **Integracje → Grzałka komory Panda Breath / DragonBreath → Panda Breath**.

Podczas konfiguracji interfejs WWW poprosi o adres IP Panda Breath i automatycznie powiąże urządzenie z drukarką.

W trybie Panda Auto Klipper nagrzewa komorę do temperatury zadanej, a następnie przekazuje utrzymywanie temperatury i chłodzenie do trybu automatycznego Panda Breath. Wymaga to oprogramowania urządzenia v1.0.3 lub v1.0.4. Starszy **tryb ręczny** oparty wyłącznie na `heater_generic` też istnieje, ale jest ukryty. Jest mniej bezpieczny w przypadku utraty urządzenia lub połączenia sieciowego w trakcie druku i nie jest zalecany.

## Plik konfiguracyjny {#configuration-file-1}

Po włączeniu plik konfiguracyjny pojawi się w:

```
/home/lava/printer_data/config/extended/klipper/panda_breath.cfg
```

Aby zmienić adres IP lub port, edytuj ten plik bezpośrednio w Fluidd, Mainsail lub przez SSH:

```ini
[panda_breath]
host: 192.168.1.100
port: 80
```

Po zapisaniu uruchom ponownie Klippera.

## Użycie {#usage-1}

Po włączeniu Panda Breath jest widoczny w Fluidd i Mainsail jako grzałka komory. Steruj nim standardowymi poleceniami G-code:

| Polecenie | Działanie |
|---------|--------|
| `M141 S45` | Ustawia temperaturę zadaną komory na 45 °C |
| `M191 S45` | Ustawia temperaturę zadaną komory na 45 °C i czeka na jej osiągnięcie |
| `M141 S0` | Wyłącza ogrzewanie komory |

Ustaw temperaturę komory w profilu filamentu w slicerze jak zwykle. Polecenia `M141`/`M191` w początkowym G-code są obsługiwane automatycznie.

### Jednoczesne nagrzewanie stołu i komory {#heating-the-bed-and-chamber-together}

Aby nagrzewać stół równocześnie z komorą, najpierw włącz grzanie stołu w początkowym G-code drukarki. Następnie ustaw temperaturę zadaną komory poleceniem `M141`, które nie czeka na jej osiągnięcie:

```gcode
M140 S{bed_temperature_initial_layer_single}
M141 S{overall_chamber_temperature}
```

`overall_chamber_temperature` to zmienna zastępcza OrcaSlicera dla temperatury komory. `M191` czeka, więc żadne następne polecenie nie wykona się przed nagrzaniem komory. Jeśli G-code zawiera `M191` przed tymi wierszami, dodał je slicer. Wyłącz sterowanie temperaturą komory w profilu filamentu, inaczej stół nie zacznie grzać przed nagrzaniem komory.

### Oczekiwanie na schłodzenie {#waiting-for-cool-down}

Jeśli na początku druku komora jest cieplejsza niż temperatura zadana, `M191` czeka na jej ostygnięcie. Aby zacząć od razu, w panelu Konfiguracja oprogramowania układowego ustaw **Integracje → Oczekiwanie na ostygnięcie komory z Panda Breath** na **Wyłączone**. Opcja jest widoczna po włączeniu Panda Breath. Oczekiwanie na nagrzanie komory działa nadal tak samo.

Materiały takie jak PLA mogą mięknąć w gorącej komorze i powodować zatory. Pozostaw oczekiwanie włączone, jeśli używasz ich po wydruku z podgrzewaniem komory.

### Polecenia urządzenia {#native-commands}

Dodatkowe polecenia umożliwiają bezpośrednie sterowanie urządzeniem:

| Polecenie | Parametry | Opis |
|---------|-----------|-------------|
| `PANDA_BREATH_AUTO` | `ENABLE=1/0 TARGET=<°C>` | Włącza lub wyłącza tryb automatyczny Panda Breath |
| `PANDA_BREATH_DRY_RUN` | `TARGET=<°C> DURATION=<min>` | Rozpoczyna cykl suszenia filamentu w urządzeniu |
| `PANDA_BREATH_DRY_STOP` | — | Zatrzymuje aktywny cykl suszenia |

## Wyłączanie {#disabling-1}

Wyłącz integrację w **Integracje → Grzałka komory Panda Breath / DragonBreath → Wyłączone**. Powiązanie urządzenia z drukarką zostanie automatycznie usunięte wraz z plikiem konfiguracyjnym.

## Diagnostyka {#troubleshooting-1}

**Klipper zgłasza błąd grzałki lub verify_heater**

Panda Breath to wolno nagrzewająca się zewnętrzna grzałka, która podaje temperaturę z rozdzielczością 1 °C. Domyślna konfiguracja `verify_heater` używa dłuższych przedziałów sprawdzania przyrostu temperatury i wykrywania błędów, aby uniknąć fałszywych alarmów. Jeśli błędy nadal występują, sprawdź połączenie Wi-Fi między drukarką a Panda Breath.

**Urządzenie jest nieosiągalne pod `PandaBreath.local`**

Rozpoznawanie nazw przez mDNS może być zawodne. Zarezerwuj stały adres DHCP i użyj adresu IP bezpośrednio w `panda_breath.cfg`.

**Druk nie udaje się lub drukarka uruchamia się ponownie podczas długich wydruków w wysokiej temperaturze**

To objaw przegrzewania płyty głównej. Rozwiązania chłodzenia znajdziesz w sekcji [Przegrzewanie płyty głównej](#motherboard-overheating).

---

## Powiązana dokumentacja {#related-documentation}

- [Konfiguracja oprogramowania układowego](firmware_config.md) — włącz grzałkę komory w sekcji Integracje w interfejsie WWW
- [Własne pliki konfiguracyjne Klippera i Moonrakera](klipper_includes.md) — dostosuj wygenerowane `dragonbreath.cfg` / `panda_breath.cfg`
- [DragonBreath](https://github.com/plastikman/DragonBreath) — oprogramowanie urządzenia, zabezpieczenia i konfiguracja
- [Używanie grzałki komory](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md) — sterowanie i wskazówki dotyczące początkowego G-code slicera
