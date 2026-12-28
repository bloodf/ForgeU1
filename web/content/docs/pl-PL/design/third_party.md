---
title: "Integracje zewnętrzne"
---

# Integracje zewnętrzne {#third-party-integrations}

Oprogramowanie układowe pobiera składniki integracji zewnętrznych na żądanie i weryfikuje je kryptograficznie.

## Założenia projektu {#design-principles}

Obraz oprogramowania układowego nie zawiera dużych składników zewnętrznych zbędnych do podstawowej pracy drukarki. Te składniki są:

1. Pobierane na żądanie po włączeniu przez użytkownika
2. Przypięte do konkretnych wersji
3. Weryfikowane za pomocą sum kontrolnych SHA256

Zmniejsza to rozmiar obrazu oprogramowania układowego, pozwala niezależnie aktualizować składniki i oddziela funkcje podstawowe od opcjonalnych.

## Wzorzec implementacji {#implementation-pattern}

Składniki zewnętrzne instaluje `extended-pkg`, wspólny menedżer pakietów dla wszystkich integracji. Pobiera archiwum, weryfikuje jego sumę kontrolną, rozpakowuje je i zmienia cel `latest`. Integracja określa tylko *co* pobrać w pliku definicji wczytywanym przez `extended-pkg` z `/usr/local/share/extended-pkg/<name>`.

`extended-pkg` znajduje się w nakładce `01-system-utils`. Każda definicja jest dostarczana z nakładką odpowiedzialną za daną aplikację.

### Przykład {#example}

Integracja VPN (`extended-pkg tailscale`) pokazuje zastosowanie tego wzorca:

```bash
PKG_LABEL="Tailscale"
PKG_VERSION=1.92.5
PKG_URL="https://pkgs.tailscale.com/stable/tailscale_${PKG_VERSION}_arm64.tgz"
PKG_SHA256=13a59c3181337dfc9fdf9dea433b04c1fbf73f72ec059f64d87466b79a3a313c
PKG_BINARIES="tailscale tailscaled"
```

Właściwości:
- Wersja przypięta do `1.92.5`
- Pliki pobierane z repozytorium pakietów projektu źródłowego
- Suma SHA256 zapisana na stałe do weryfikacji
- Brak składnika w obrazie oprogramowania układowego
- Instalacja w `/oem/apps/tailscale/tailscale-${PKG_VERSION}`, na które wskazuje `/oem/apps/tailscale/latest`

### Pola definicji {#definition-reference}

Trzy zmienne są wymagane:

| Zmienna | Znaczenie |
| --- | --- |
| `PKG_VERSION` | Przypięta wersja. |
| `PKG_URL` | Adres URL archiwum (`.zip` lub tar skompresowane gzip). |
| `PKG_SHA256` | Oczekiwana suma kontrolna tego archiwum. |

Pozostałe zmienne są opcjonalne. Ich wartości domyślne wynikają z `<name>`:

| Zmienna | Wartość domyślna | Znaczenie |
| --- | --- | --- |
| `PKG_LABEL` | `<name>` | Czytelna nazwa używana w komunikatach. |
| `PKG_APP_DIR` | `/oem/apps/<name>` | Katalog główny instalacji. |
| `PKG_PREFIX` | `<name>` | Nazwa katalogu uwzględniająca wersję, bez `-$PKG_VERSION`. Ustaw ją, gdy archiwum nie rozpakowuje się do `<name>-<version>`. |
| `PKG_STRIP_COMPONENTS` | `1` | Początkowe katalogi pomijane przy rozpakowywaniu, `1` lub `0`. Ustaw `0`, jeśli pliki znajdują się bezpośrednio w archiwum, bez wspólnego katalogu nadrzędnego. |
| `PKG_BINARIES` | *(brak)* | Ścieżki względem katalogu instalacji, które muszą istnieć i być wykonywalne, aby uznać pakiet za zainstalowany. Po pozostawieniu pustej wartości wystarczy, że istnieje katalog. |
| `PKG_CLEAN_PATHS` | *(brak)* | Dodatkowe ścieżki usuwane przez `clean`, np. katalogi danych stanu poza katalogiem głównym instalacji. |
| `PKG_LEGACY_DIR` | *(brak)* | Katalog instalacji sprzed `latest`. Pozostaje używany do czasu zastąpienia go przez aktualizację, po czym jest usuwany. |

Jeśli definicja wymaga czegoś więcej niż pobranie, może określić:

```bash
pkg_post_install() {
    local staging=$1
    ...
}
```

Procedura działa w katalogu tymczasowym po rozpakowaniu, zanim instalacja trafi na miejsce. Kod wyjścia różny od zera przerywa instalację. OctoEverywhere używa jej do utworzenia swojego środowiska virtualenv.

### Dodawanie integracji {#adding-an-integration}

1. Umieść definicję w
   `overlays/firmware-extended/<overlay>/root/usr/local/share/extended-pkg/<name>` i ustaw co najmniej `PKG_VERSION`, `PKG_URL` oraz `PKG_SHA256`.
2. Ustaw `PKG_BINARIES`, aby `check` mógł odróżnić pełną instalację od częściowej.
3. Wywołuj `extended-pkg <name> download` z operacji Konfiguracji oprogramowania układowego w nakładce,
   a `extended-pkg <name> exec <binary>` wszędzie tam, gdzie uruchamiana jest aplikacja.
4. Opisz składnik zgodnie z poniższymi wymaganiami.

Zmiana samego `extended-pkg` zwykle nie jest potrzebna. Jeśli okaże się konieczna, dodaj nową opcję `PKG_*` zamiast wyjątku rozpoznającego nazwę aplikacji.

## Ścisłe wersjonowanie {#strict-versioning}

Każdy składnik zewnętrzny jest przypięty do konkretnej wersji:
- Numery wersji są zapisane na stałe w definicji pakietu
- Brak automatycznych aktualizacji
- Aktualizacja składnika wymaga wydania oprogramowania układowego z nową wersją składnika i sumą kontrolną
- Ta sama wersja oprogramowania układowego pobiera tę samą wersję składnika zewnętrznego

Pliki są weryfikowane za pomocą sum kontrolnych SHA256. Nieudana weryfikacja przerywa instalację.

## Interfejs menedżera pakietów {#package-manager-interface}

`extended-pkg <name> <command>` udostępnia:

- `check` – sprawdza, czy składnik jest zainstalowany
- `needs_upgrade` – zgłasza, czy zainstalowana wersja różni się od przypiętej
- `download` – pobiera, weryfikuje i instaluje składnik
- `upgrade` – ponownie pobiera i instaluje składnik w miejscu dotychczasowej instalacji
- `clean` – usuwa zainstalowany składnik
- `exec <binary> [args...]` – uruchamia plik binarny z zainstalowanego składnika

## Wymagania dotyczące dokumentacji {#documentation-requirements}

Składniki zewnętrzne należy opisać w pliku właściwej kategorii (np. `docs/vpn.md` lub `docs/cloud.md`). Opis powinien zawierać:

1. **Neutralny opis techniczny** – wyjaśnij, co robi składnik, bez języka reklamowego
2. **Instrukcję instalacji** – wyjaśnij, jak włączyć i pobrać składnik
3. **Konfigurację** – podaj wszystkie wymagane czynności konfiguracyjne
4. **Użycie** – wyjaśnij, jak korzystać ze składnika po instalacji
5. **Ograniczenia** – podaj znane ograniczenia lub problemy
6. **Odnośnik do tego dokumentu** – skieruj czytelnika tutaj po szczegóły techniczne

Dokumentacja musi być rzeczowa i neutralna. Unikaj materiałów marketingowych i subiektywnych ocen.
