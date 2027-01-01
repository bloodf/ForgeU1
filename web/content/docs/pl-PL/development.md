---
title: "Kompilacja ze źródeł"
---

# Kompilacja ze źródeł {#building-from-source}

## Działanie nakładek {#understanding-overlays}

ForgeU1 modyfikuje fabryczne oprogramowanie układowe Snapmaker za pomocą nakładek. Każda nakładka może wykonywać co najmniej jedno z poniższych zadań.

- Dodawać poprawki do istniejących plików oprogramowania układowego
- Kopiować dodatkowe pliki do głównego systemu plików oprogramowania układowego
- Uruchamiać skrypty instalujące składniki podczas kompilacji
- Włączać funkcje bez modyfikowania kodu źródłowego bazowego oprogramowania układowego

Każda nakładka jest samodzielna i ma numer określający kolejność stosowania. Taki podział ułatwia:
- Włączanie i wyłączanie funkcji przez dodawanie i pomijanie nakładek
- Dodawanie własnych modyfikacji bez konfliktów

Informacje o składnikach zewnętrznych znajdziesz w przewodniku [Integracje zewnętrzne](design/third_party.md).

Szczegóły zewnętrznego API RFID i mapowania znajdziesz w przewodniku [Obsługa zewnętrznych tagów RFID](design/filament_detect.md).

Funkcje zależne od płyty głównej opisano w przewodniku [Wersje drukarki](design/printer_versions.md).

## Wymagania {#prerequisites}

- Git z obsługą podmodułów
- Docker z uruchomionym demonem

Skrypt `./dev.sh` buduje i uruchamia kontener Debian Trixie z natywnymi narzędziami i kompilatorami skrośnymi ARM64 potrzebnymi do kompilacji oprogramowania układowego. Kontener nie uruchamia Debiana w wersji ARM64.

W systemie Windows użyj WSL2 z integracją Docker Desktop i trzymaj kopię repozytorium w linuksowym systemie plików WSL, np. w `~/src`. Program uruchamiający `./dev.sh` sprawdza typ systemu plików repozytorium. W WSL zatrzymuje się przed uruchomieniem Dockera, jeśli repozytorium znajduje się w systemie plików zamontowanym z Windows (`drvfs` lub `9p`). Przenieś repozytorium do linuksowego systemu plików WSL i ponów polecenie. Git zapisuje pliki tekstowe z zakończeniami wierszy LF, w tym skrypty bez rozszerzenia. Przed utworzeniem obrazu SquashFS kompilacja przerywa się, jeśli któryś przygotowany skrypt ma wiersz shebang z zakończeniem CRLF lub gdy skanowanie systemu plików nie może się zakończyć.

## Repozytorium źródłowe {#source-repository}

Kompiluj z [repozytorium ForgeU1](https://github.com/bloodf/ForgeU1). Witryna Next.js dla Vercel używa `web/` i jest wdrażana pod adresem [forgeu1.vercel.app](https://forgeu1.vercel.app). Pakiety pomocy i dokumentacji dostępne offline na drukarce pochodzą z `docs/` za pośrednictwem `scripts/build_docs_bundle.py`.

### Korzystanie z serwera lustrzanego Codeberg {#using-codeberg-mirror}

Aby pobrać zewnętrzne zależności `paxx12` dla kamery i ekranu z [Codeberg](https://codeberg.org/paxx12-snapmaker-u1), skonfiguruj Git tak, aby zamieniał prefiks adresu URL `paxx12`.

```bash
git config --global url."https://codeberg.org/paxx12-snapmaker-u1/".insteadOf "https://github.com/paxx12/"
```

To ustawienie globalne dotyczy wszystkich repozytoriów używających wskazanego prefiksu.

## Szybki start {#quick-start}

Skompiluj narzędzia i pobierz oprogramowanie układowe:

```bash
./dev.sh make tools
./dev.sh make firmware
```

Kompilacja sprawdza pobrane pliki względem ustalonych wartości SHA256. Plik w pamięci podręcznej zastępuje dopiero po pomyślnej weryfikacji nowego pliku.

Skompiluj oprogramowanie ForgeU1 dla profilu `extended`.

```bash
./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin
```

Procesy wydawania ustawiają `FIRMWARE_SOURCE_URL` na adres URL repozytorium, w którym działają. Obraz zapisuje go w `/etc/FIRMWARE_SOURCE_URL`. Pozostałe kompilacje nie zawierają tego pliku.

Otwórz powłokę w środowisku programistycznym:

```bash
./dev.sh bash
```

## Testy {#tests}

Uruchom testy pobierania i pamięci podręcznej bez pobierania fabrycznego oprogramowania układowego:

```bash
./dev.sh make test-downloads
```

Uruchom pełny zestaw testów:

```bash
./dev.sh make test
```

Pełny cel uruchamia testy pobierania i pamięci podręcznej oraz testy regresji zabezpieczeń kompilacji. Kompiluje narzędzia i sprawdza, czy wskazany obraz fabryczny po rozpakowaniu i ponownym spakowaniu jest identyczny bajt w bajt. Pobiera obraz fabryczny, jeśli brakuje go w pamięci podręcznej. Testy zabezpieczeń sprawdzają odrzucanie systemu plików WSL zamontowanego z Windows oraz wykrywanie wierszy shebang z zakończeniem CRLF w przygotowanych plikach.

CI uruchamia ten zestaw dla pull requestów przed kompilacją bieżących profili rolling. Nowsze uruchomienie dla tego samego pull requesta anuluje wcześniejsze. Osobne pull requesty są sprawdzane niezależnie.

## Mody {#mods}

Argument `PROFILE` ma format `<firmware>[-<mod>]*`: jedna wymagana nazwa oprogramowania układowego i zero lub więcej opcjonalnych nazw modów, oddzielonych znakiem `-`. Nazwa oprogramowania wybiera nakładki z `overlays/firmware-<firmware>/`, a każda nazwa moda dodaje nakładki z `overlays/mods/<mod>/`. Mody można dowolnie łączyć, np. `extended-devel`, `extended-qemu` lub `extended-devel-qemu`.

Uruchom `make mods`, aby wyświetlić dostępne warianty oprogramowania układowego i mody.

Konwencje nazewnictwa i zasady dodawania własnych modów znajdziesz w przewodniku [Mody](mods.md).

## Nakładki {#overlays}

Nakładki są podzielone na kategorie według zakresu i modów używanych w kompilacji. Numer nakładki określa kolejność jej stosowania w danej kategorii.

### Kategorie nakładek {#overlay-categories}

- **common/** – podstawowe modyfikacje stosowane we wszystkich kompilacjach oprogramowania układowego
- **firmware-\<name\>/** – modyfikacje właściwe dla danego wariantu oprogramowania układowego, np. `firmware-extended/`
- **mods/\<name\>/** – opcjonalne nakładki, które można łączyć, dodając `-<name>` do `PROFILE`, np. `mods/devel/`

## Opcje kompilacji {#build-options}

- `extended-devel` – dodaje nakładki moda `devel` z `overlays/mods/devel/`
  - np. `./dev.sh make build PROFILE=extended-devel`
- `extended-qemu` – dodaje nakładki moda `qemu` z `overlays/mods/qemu/` (obsługa podłączania eth0 w trakcie pracy oraz mapowanie hwdb dla virtio-touch w środowisku programistycznym QEMU)
  - np. `./dev.sh make build PROFILE=extended-qemu`
  - Profile QEMU używają gzip dla SquashFS, ponieważ przypięta wersja jądra emulatora nie obsługuje montowania obrazów Zstandard. Profile drukarki nadal używają Zstandard.
  - QEMU zachowuje czas komputera hosta dzięki wirtualnemu zegarowi, aby przeglądarka akceptowała nowe sesje logowania.
- `extended-afc` – **Eksperymentalny, dostępny w wydaniach ForgeU1.** Dodaje nakładki moda `afc` z `overlays/mods/afc/` i integruje pełny [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On) do obsługi sprzętu AFC (koncentratorów, buforów i sterowania torami) przez magistralę CAN. Zobacz [Eksperymentalny mod AFC](#experimental-afc-mod) poniżej.
  - np. `./dev.sh make build PROFILE=extended-afc`
- `extended-multiace` – **Eksperymentalny, dostępny w wydaniach ForgeU1.** Dodaje utrzymywany mod `multiace` z `overlays/mods/multiace/`, który obsługuje Anycubic ACE. To profil odrębny od `extended-afc`.
  - np. `./dev.sh make build PROFILE=extended-multiace`

### Funkcje moda devel {#devel-mod-features}

Oprogramowanie układowe skompilowane z modem `devel` udostępnia dodatkowe narzędzia programistyczne:

**Menedżer pakietów Entware**

> Entware uznaje się za składnik o bardzo niskim poziomie zaufania.
> Może zostać usunięty w każdej chwili bez wcześniejszego powiadomienia.

Mod devel pozwala instalować dodatkowe pakiety przez Entware. Po uruchomieniu oprogramowania układowego devel zainicjuj Entware:

```bash
entware-ctrl init
```

Polecenie przygotowuje środowisko Entware w `/userdata/extended/entware` i instaluje pakiety startowe.

Pozostałe polecenia entware-ctrl:

- `entware-ctrl start` – aktywuje Entware (montuje /opt)
- `entware-ctrl stop` – dezaktywuje Entware (odmontowuje /opt)
- `entware-ctrl nuke` – całkowicie usuwa instalację Entware

Po inicjalizacji użyj `opkg`, aby instalować pakiety z repozytorium Entware.

### Eksperymentalny mod AFC {#experimental-afc-mod}

> **Eksperymentalny**: ForgeU1 nie utrzymuje moda `afc` (zobacz
> [Mody](mods.md#rules)). Mod może przestać działać lub zostać usunięty w każdej chwili bez
> wcześniejszego powiadomienia. W wydaniach ForgeU1 jest dostępny jako opcjonalny profil i pozostaje
> wyłączony w Konfiguracji oprogramowania układowego do czasu ręcznego włączenia.

[Atrapa AFC Lite](afc-lite.md) w standardowej kompilacji `extended` zapewnia zgodność wyłącznie przez raportowanie stanu. Mod `afc` dodaje **pełny** [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On) do obsługi sprzętu AFC (koncentratorów, buforów i sterowania torami) podłączonego przez magistralę CAN. Mod:

- Podczas kompilacji klonuje `AFC-Klipper-Add-On` z repozytorium źródłowego do
  `/home/lava/AFC-Klipper-Add-On`.
- Dodaje reguły udev uruchamiające wbudowany kontroler CAN z prędkością 1 Mb/s, aby umożliwić komunikację z zewnętrznymi
  mikrokontrolerami AFC. Instrukcje okablowania i wgrywania oprogramowania na mikrokontroler znajdziesz w [`overlays/mods/afc/docs/canbus.md`](https://github.com/bloodf/ForgeU1/blob/develop/overlays/mods/afc/docs/canbus.md).
- Modyfikuje parser metadanych G-code w Moonrakerze i obsługę ekstruderów w Klipperze,
  aby zapewnić zgodność z wirtualnymi ekstruderami torów AFC.
- Dodaje przełącznik **Włącz wtyczkę AFC-Klipper-Add-On** w sekcji
  **Integracje** w Konfiguracji oprogramowania układowego we Fluidd lub Mainsail. Przełącznik uruchamia instalator AFC-Klipper-Add-On, który integruje dodatek z Klipperem. Domyślnie jest wyłączony również w kompilacjach `extended-afc`. AFC Lite i pełny dodatek wzajemnie się wykluczają. Włączenie pełnego dodatku usuwa konfigurację AFC Lite. Aby włączyć AFC Lite, najpierw wyłącz pełny dodatek.

### Struktura katalogów {#directory-structure}

```text
├── common/                          Core overlays applied to all builds
├── firmware-${firmware}/            Firmware-specific overlays
└── mods/${mod}/                     Optional overlays enabled by `-${mod}` in PROFILE
```

### Struktura nakładki {#overlay-structure}

Każdy katalog nakładki może zawierać:

- `patches/` – pliki poprawek stosowanych do rozpakowanego oprogramowania układowego
- `root/` – pliki kopiowane do głównego systemu plików oprogramowania układowego
- `scripts/` – skrypty uruchamiane podczas kompilacji oprogramowania układowego
- `pre-scripts/` – skrypty uruchamiane przed głównym procesem kompilacji

### Kolejność stosowania {#application-order}

Nakładki są stosowane w następującej kolejności:

1. Wszystkie nakładki z `common/` (w kolejności numerycznej)
1. Nakładki właściwe dla oprogramowania układowego z `firmware-${firmware}/` (w kolejności numerycznej)
1. Nakładki właściwe dla modów z `mods/${mod}/` (w kolejności numerycznej), dla każdego `-${mod}` z `PROFILE` w podanej kolejności

### Funkcje Firmware Config {#firmware-config-functions}

Nakładki dodają pozycje do strony Firmware Config za pomocą plików YAML w `/usr/local/share/firmware-config/functions/`. Każde wczytanie strony sprawdza `get_cmd` i `if` każdej pozycji, a Firmware Config działa z limitem pamięci 96 MB, dlatego wybieraj formy, które nie uruchamiają procesu:

- `get_cmd` o dokładnej postaci `[/usr/local/bin/extended-config.py, get, <file>, <section>, <key>, <default>]` jest odczytywany wewnątrz procesu (ten sam parser i te same wartości domyślne co w skrypcie).
- `if` z `config` porównuje wartość z `extended2.cfg` bez uruchamiania polecenia.

Sekcje stanu, ustawienia, akcje, szybkie akcje i odnośniki są wyświetlane tylko wtedy, gdy ich opcjonalny `if` jest spełniony. Warunek ma jedną z poniższych postaci:

```yaml
# Polecenie powłoki, prawdziwe, gdy kończy się kodem 0
if: test -e /var/run/printer-v1

# Wartość z konfiguracji. `default` obowiązuje, gdy klucz nie jest ustawiony (pusta, jeśli pominięta),
# `file` odczytuje inny plik konfiguracji niż extended2.cfg i musi być ścieżką bezwzględną
if: {config: [components, upgrade], default: none, is: stable}

# `is` pasuje do dowolnej wartości z listy, `not` do żadnej z nich
if: {config: [components, upgrade], default: none, not: [none, beta]}

# AND: spełniony jest każdy warunek z listy. `all:` działa tak samo jak zwykła lista
if:
  - test -e /etc/FIRMWARE_UPGRADE_URL
  - {config: [components, upgrade], default: none, is: [stable, beta]}

# OR: spełniony jest co najmniej jeden. `any` i `all` można zagnieżdżać
if:
  any:
    - all:
        - test -e /var/run/printer-v1
        - {config: [camera, usb], default: none, is: paxx12}
    - {config: [camera, internal], default: paxx12, is: paxx12}
```

`any` i `all` zatrzymują się na pierwszym warunku, który rozstrzyga wynik, dlatego umieszczaj sprawdzenia konfiguracji przed poleceniami. Zwykła lista jest dozwolona tylko na najwyższym poziomie; wewnątrz `any` lub `all` użyj `all:`.

Wartości są porównywane jako tekst. Wartości logiczne YAML stają się `true` i `false`, dlatego ujmuj `yes`, `no`, `on` i `off` w cudzysłowy, gdy plik konfiguracji zawiera te słowa.

Pozycja jest ukrywana, a powód zapisywany w logu, gdy jej warunek jest nieprawidłowy lub nie można go sprawdzić, na przykład przy nieznanym kluczu, pustej liście, poleceniu trwającym ponad 5 sekund albo pliku konfiguracji, którego nie da się sparsować. Sekcja stanu z `if` jest ukryta również wtedy, gdy żaden z jej elementów nie ma wartości.

Warunek jest sprawdzany ponownie przed wykonaniem ustawienia lub akcji, więc otwarta strona nie może uruchomić pozycji, która nie jest już dostępna. `if` zastępuje `if_cmd`, `if_config` oraz `condition` odnośników. Pozycja, która nadal ma któryś z tych kluczy, jest ukrywana i zapisywana w logu.

### Dodawanie poprawek z głównego repozytorium Klippera {#integrating-upstream-klipper-patches}

Nakładka `11-patch-klipper` w `firmware-extended/` przenosi commity z głównego repozytorium Klippera do starszej wersji. Aby dodać nowe poprawki:

1. **Pobierz commit z GitHuba jako plik poprawki:**
   ```bash
   wget https://github.com/Klipper3d/klipper/commit/16fc46fe5.patch -O 01_16fc46fe5.patch
   ```
   GitHub udostępnia każdy commit jako plik poprawki po dopisaniu `.patch` do adresu URL commita.

2. **Nadaj nazwę z prefiksem kolejności i hashem commita:**
   ```text
   01_16fc46fe5.patch
   02_6d1256ddc.patch
   03_16b4b6b30.patch
   ```

3. **Umieść plik pod ścieżką docelową w nakładce:**
   ```text
   overlays/firmware-extended/11-patch-klipper/patches/home/lava/klipper/
   ```
   Katalog `patches/` odpowiada katalogowi głównemu oprogramowania układowego. Dlatego `patches/home/lava/klipper/` stosuje poprawki w `/home/lava/klipper/`, gdzie zainstalowano Klippera.

4. **Usuń z poprawki zbędne fragmenty:**
   Commity z głównego repozytorium często zawierają `docs/` oraz zmiany konfiguracji, które tu nie mają zastosowania. Usuń te fragmenty i zachowaj tylko zmiany kodu Pythona w `klippy/`.

5. **Opisz zmiany w pliku README nakładki:**
   Dodaj do `11-patch-klipper/README.md` odnośniki do commitów z głównego repozytorium.

## Struktura projektu {#project-structure}

```text
.
├── .github/                     Automated release builds
├── overlays/                    Overlay directories
│   ├── common/                  Core overlays for all builds
│   ├── firmware-${firmware}/    Firmware-specific overlays
│   └── mods/${mod}/             Optional overlays enabled by `-${mod}` in PROFILE
├── firmware/                    Downloaded and generated firmware files
├── scripts/                     Build and modification scripts
├── tmp/                         Temporary build artifacts
├── tools/                       Firmware manipulation tools
│   ├── rk2918_tools/            Rockchip image tools
│   └── upfile/                  Firmware unpacking tool
├── Makefile                     Build configuration
└── vars.mk                      Firmware version and kernel configuration
```

## Konfiguracja {#configuration}

Edytuj `vars.mk`, aby skonfigurować bazowe oprogramowanie układowe i jądro.

## Rozpakowywanie oprogramowania układowego {#extract-firmware}

Aby rozpakować i przejrzeć bazowe oprogramowanie układowe:

```bash
./dev.sh make extract
```

Wynik: `tmp/extracted-<version>/` (`FIRMWARE_VERSION` z `vars.mk`)

## Aktualizacja oprogramowania układowego {#upgrade-firmware}

Aby skompilować oprogramowanie układowe i wgrać je bezpośrednio na podłączoną drukarkę:

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@<printer-ip> <profile>
```

Przykład:

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

Skrypt domyślnie używa `snapmaker` jako hasła SSH. Aby użyć innego hasła:

```bash
PASSWORD=mypassword ./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

## Proces wydawania {#release-process}

Projekt wydaje wersje za pomocą GitHub Actions i wersjonowania semantycznego (`vMAJOR.MINOR.PATCH`):

1. Dodaj sekcję wydania do [CHANGELOG.md](../CHANGELOG.md) lub użyj `scripts/generate_changelog.py` do sklasyfikowania commitów od poprzedniego tagu SemVer.
2. Wypchnij tag wersji, np. `v1.0.0`, na `main` lub uruchom `.github/workflows/release.yaml` ręcznie.
3. Proces buduje profile ForgeU1 (`extended`, `extended-afc`, `extended-multiace`), warstwy modułowe i manifest aplikacji.
4. Proces tworzy informacje o wydaniu podzielone na kategorie oraz sumy kontrolne i publikuje je w GitHub Releases.

## Narzędzia {#tools}

### rk2918_tools {#rk2918_tools}

- `afptool` – obsługuje pakiety oprogramowania układowego Androida
- `img_maker` – tworzy obrazy Rockchip
- `img_unpack` – rozpakowuje obrazy Rockchip
- `mkkrnlimg` – tworzy obrazy jądra

### upfile {#upfile}

Narzędzie do rozpakowywania oprogramowania układowego z plików aktualizacji Snapmaker.
