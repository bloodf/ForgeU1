---
title: "Obsługa zewnętrznych tagów RFID"
---

# Obsługa zewnętrznych tagów RFID {#external-rfid-support}

Ten dokument określa kontrakt integracji zewnętrznego RFID z ForgeU1. Proces kompilacji i pracy z nakładkami opisano w przewodniku [Kompilacja ze źródeł](../development.md).

## Pola `filament_detect` {#filament_detect-fields}

Obiekt `filament_detect` przechowuje stan filamentu dla poszczególnych kanałów w `FILAMENT_INFO_STRUCT`. Te same nazwy pól są:

- zwracane przez `GET /printer/objects/query?filament_detect` w `result.status.filament_detect.info[channel]`
- przyjmowane przez `POST /printer/filament_detect/set` w obiekcie `info` (tylko pola zapisywalne, nieznane klucze są odrzucane)

Pola zapisywalne:

| Pole | Typ | Akceptowane wartości i format | Uwagi |
|---|---|---|---|
| `VENDOR` | `string` | Dowolny ciąg znaków | |
| `MAIN_TYPE` | `string` | `PLA`, `PETG`, `ABS`, `TPU`, `PVA`, `ASA`, `PA`, `PA-CF`, `PA-GF`, `PC`, `PETG-CF`, `PLA-CF`, `PEBA`, `TPE`, `PAHT-CF`, `PA6-CF`, `PA6-GF`, `ASA-CF` | Inne wartości są akceptowane, ale nie są mapowane na protokół RFID |
| `SUB_TYPE` | `string` | `Basic`, `Matte`, `SnapSpeed`, `Silk`, `Support`, `HF`, `95A`, `95A HF` | Inne wartości są akceptowane, ale nie są mapowane na protokół RFID |
| `RGB_1` | `int` | Całkowita wartość RGB | |
| `RGB_2` | `int` | Całkowita wartość RGB | Przy odczycie wymaga `COLOR_NUMS` >= 2 |
| `RGB_3` | `int` | Całkowita wartość RGB | Przy odczycie wymaga `COLOR_NUMS` >= 3 |
| `RGB_4` | `int` | Całkowita wartość RGB | Przy odczycie wymaga `COLOR_NUMS` >= 4 |
| `RGB_5` | `int` | Całkowita wartość RGB | Przy odczycie wymaga `COLOR_NUMS` >= 5 |
| `MULTI_MODE` | `int` | `0` = segment, `1` = gradient | Tryb wyświetlania wielu kolorów (wartości Snapmaker), zgłaszany jako `filament_color_multi[channel].mode` |
| `ALPHA` | `int` | Liczba całkowita 0..255 | |
| `HOTEND_MIN_TEMP` | `int` | Liczba całkowita | |
| `HOTEND_MAX_TEMP` | `int` | Liczba całkowita | |
| `BED_TEMP` | `int` | Liczba całkowita | |
| `CARD_UID` | `list[int]` | Tablica liczb reprezentujących bajty | Określa fizyczną obecność tagu niezależnie od danych filamentu |
| `CARD_TYPE` | `string` | `NTAG`, `M1` | Typ sprzętowy tagu, niezależny od danych filamentu |
| `SKU` | `int` | Liczba całkowita | |

Pola tylko do odczytu (zwracane przez zapytanie, odrzucane przez `set`):

| Pole | Uwagi |
|---|---|
| `ARGB_COLOR` | Wyliczane: `(ALPHA << 24) \| RGB_1` |
| `OFFICIAL` | `true`, jeśli `info` zawiera co najmniej jedno pole filamentu inne niż `CARD_UID` |
| `CARD_EVENT_TIME` | `float`, `self.reactor.monotonic()` z chwili ostatniego zapisu rekordu tego kanału przez `filament_detect/set` lub natywny sprzętowy odczyt M1/NTAG |
| `MANUFACTURER` | |
| `VERSION` | |
| `TRAY` | |
| `COLOR_NUMS` | Wyliczane: liczba przekazanych pól `RGB_x` (co najmniej 1) |
| `DIAMETER` | |
| `WEIGHT` | |
| `LENGTH` | |
| `DRYING_TEMP` | |
| `DRYING_TIME` | |
| `BED_TYPE` | |
| `FIRST_LAYER_TEMP` | |
| `OTHER_LAYER_TEMP` | |
| `MF_DATE` | |
| `RSA_KEY_VERSION` | |

## Kontrakt API `filament_detect/set` {#api-contract-filament_detectset}

Punkt końcowy:

- `POST /printer/filament_detect/set`

Struktura żądania:

```json
{
  "channel": 0,
  "info": {
    "VENDOR": "Generic",
    "MAIN_TYPE": "PLA",
    "SUB_TYPE": "Basic",
    "RGB_1": 16737792,
    "ALPHA": 255,
    "HOTEND_MIN_TEMP": 200,
    "HOTEND_MAX_TEMP": 220,
    "BED_TEMP": 55,
    "CARD_UID": [161, 178, 195, 212],
    "SKU": 12345
  }
}
```

| Pole | Wymagane | Typ | Akceptowane wartości |
|---|---|---|---|
| `channel` | Tak | `int` | `0..3` |
| `info` | Nie | `object` | Zobacz zasady zapisu poniżej |
| `clear` | Nie | `int` lub `bool` | `0` (domyślnie) lub `1`. Przy `1` i braku pól filamentu opróżnia także gniazdo w `print_task_config` |

Odpowiedź:

- Powodzenie: `{"state": "success"}`
- Błąd: `{"state": "error", "message": "..."}`

### Zasady zapisu {#set-semantics}

Tryb działania punktu końcowego zależy od pól filamentu obecnych w `info`. Pole `CARD_UID` działa niezależnie: może wystąpić w każdym trybie i odnotować fizyczną obecność tagu, nawet jeśli nie ma na nim danych filamentu:

| Tryb | Zawartość `info` | `OFFICIAL` | Sposób aktualizacji |
|---|---|---|---|
| Pełna aktualizacja | Co najmniej jedno pole filamentu (± `CARD_UID`) | `true` | Wywołuje `_filament_info_update` i synchronizuje `print_task_config` |
| Tag obecny, brak danych | Tylko `CARD_UID` | `false` | Przypisanie bezpośrednie, `print_task_config` bez zmian |
| Brak danych filamentu | Puste (`{}`) | `false` | Przypisanie bezpośrednie, przywrócenie domyślnych wartości `FILAMENT_INFO_STRUCT` w polach filamentu, `print_task_config` bez zmian |
| Nie odczytano tagu | Brak | bez zmian lub `false` | Gdy gniazdo zawiera niezerowe `CARD_UID`, tylko `state` przechodzi w stan bezczynny, a rekord pozostaje. W pozostałych przypadkach działa jak puste `info` |

`clear: 1` zmienia trzy ostatnie tryby. Jeśli gniazdo jest oznaczone jako oficjalne w `print_task_config`, następuje wywołanie `_filament_info_update`, aby opróżnić je również tam. Filament ustawiony przez użytkownika nie ma statusu oficjalnego i nigdy nie jest usuwany. Przy `clear: 1` bez `info` rekord jest czyszczony także wtedy, gdy zawiera `CARD_UID`.

Czytnik, który chce opróżnić gniazdo, musi wysłać `clear: 1`:

```json
{"channel": 0, "info": {}, "clear": 1}
```

Jeśli czytnik nie wykryje tagu, pomija `info`. Jeden nieudany odczyt nie usuwa odczytanej wcześniej karty. Rekord jest czyszczony przy wyjęciu filamentu, przez `FILAMENT_DT_CLEAR` albo przez wywołanie z pustym `info` lub `clear: 1`.

`CARD_UID` i `CARD_TYPE` są usuwane przed obliczeniem `has_params`, więc nigdy nie wpływają na `OFFICIAL`. `CARD_TYPE` jest uzupełniane automatycznie przy odczytach sprzętowych (`NTAG` przez `filament_protocol_ndef`, `M1` przez `filament_protocol`).

`channel` zwykle identyfikuje głowicę docelową. Po włączeniu opcjonalnego mapowania uchwytów RFID dla czytnika zewnętrznego identyfikuje fizyczny uchwyt, który jest zamieniany na skonfigurowaną głowicę przed aktualizacją stanu filamentu. Domyślny tryb zewnętrzny zachowuje zgodność z istniejącymi klientami API.

## Integracja OpenRFID {#openrfid-integration}

OpenRFID wywołuje `filament_detect/set` przez Moonrakera. Sposób połączenia wybiera `[components] openrfid_transport` w `extended2.cfg` lub opcja **Transport między OpenRFID a Moonrakerem** w [Konfiguracji oprogramowania układowego](../firmware_config.md):

| Wartość | Eksporter | Pliki konfiguracyjne | Z `force_logins` Moonrakera |
|---|---|---|---|
| `socket` (domyślna) | `moonraker_socket_exporter`, JSON-RPC `printer.filament_detect.set` na `/oem/printer_data/comms/moonraker.sock` | `openrfid_u1_socket.cfg`, `openrfid_u1_{vendor,generic}_socket.cfg` | Działa, gniazdo nie wymaga logowania |
| `http` (starsza) | `webhook_exporter`, `POST http://localhost/printer/filament_detect/set` | `openrfid_u1_http.cfg`, `openrfid_u1_{vendor,generic}_http.cfg` | Odrzucane z kodem 401 |

Oba eksportery wysyłają te same dane. Sekcja eksportera w `openrfid_user.cfg` zmieniająca tylko część kluczy w jednej z powyższych sekcji musi mieć nazwę sekcji wybranego transportu, np. `[moonraker_socket_exporter success_exporter]`.

Eksportery:

| Eksporter | Zdarzenie | Dane | Efekt |
|---|---|---|---|
| `parse_error_exporter` | `tag_parse_error` | `{"channel": N, "info": {"CARD_UID": [...]}}` | Zapisuje wyłącznie sprzętowy UID, nawet jeśli nie da się zdekodować danych tagu |
| `not_present_exporter` | `tag_not_present` | `{"channel": N}` | Brak odczytu tagu kończy wykrywanie i zachowuje kartę znajdującą się już w gnieździe |
| `success_exporter` | `tag_read` | `{"channel": N, "info": {...}}` | Pełna aktualizacja danymi filamentu z tagu |

W trybie odczytu na żądanie pusty UID liczy się jako próba bez wykrycia znacznika. Po wyczerpaniu prób OpenRFID wysyła zdarzenie `TAG_NOT_PRESENT`.

`success_exporter` wysyła `MULTI_MODE` `1`, gdy procesor zgłasza `color_mode` `gradient`, a w pozostałych przypadkach wysyła `0`. Poprawka `05-openspool-gradient-color-mode.patch` dodaje `color_mode` oraz odczyt `color_type` i `additional_color_hexes` do procesora OpenSpool w OpenRFID. Poprawka `19-snapmaker-color-mode.patch` dodaje `color_mode` do procesora Snapmaker: w tagach Snapmaker M1 `MULTI_MODE` równe `0` daje `segment`, a każda inna wartość daje `gradient`. Pozostałe procesory zgłaszają `0`.

## Dane wejściowe w rozszerzonym formacie OpenSpool U1 {#openspool-u1-extended-format-input}

Oprogramowanie układowe używa wariantu OpenSpool o nazwie **OpenSpool U1 Extended Format**.

Minimalny zestaw danych:

```json
{
  "protocol": "openspool",
  "type": "PLA",
  "color_hex": "#FF6600"
}
```

Rozszerzony zestaw danych:

```json
{
  "protocol": "openspool",
  "version": "1.0",
  "brand": "Generic",
  "type": "PLA",
  "subtype": "Basic",
  "color_hex": "#FF6600",
  "additional_color_hexes": ["00FF00"],
  "alpha": 255,
  "min_temp": 200,
  "max_temp": 220,
  "bed_min_temp": 55,
  "bed_max_temp": 60,
  "diameter": 1.75,
  "weight": 1000
}
```

Mapowanie rozszerzonego formatu OpenSpool U1:

| Pole OpenSpool | `filament_detect/set.info` | Pole docelowe `print_task_config` | Reguła |
|---|---|---|---|
| `brand` | `VENDOR` | `filament_vendor[channel]` | Przekazuje ciąg znaków bez zmian |
| `type` | `MAIN_TYPE` | `filament_type[channel]` | Zalecane wielkie litery |
| `subtype` | `SUB_TYPE` | `filament_sub_type[channel]` | Przekazuje ciąg znaków bez zmian |
| `color_hex` | `RGB_1` | `filament_color_rgba[channel]` | Normalizuje do `RRGGBB`, konwertuje na liczbę całkowitą, a później dopisuje kanał alfa |
| `alpha` | `ALPHA` | `filament_color_rgba[channel]` | Przekazuje liczbę bez zmian i łączy z `RGB_1` jako `RRGGBBAA` |
| `min_temp` | `HOTEND_MIN_TEMP` | `N/A` | Zapisuje tylko w `filament_detect` |
| `max_temp` | `HOTEND_MAX_TEMP` | `N/A` | Zapisuje tylko w `filament_detect` |
| `bed_min_temp`/`bed_max_temp` | `BED_TEMP` | `N/A` | Sprowadza do jednej temperatury stołu |
| `protocol` | `N/A` | `N/A` | Tylko weryfikacja przez parser |
| `version` | `N/A` | `N/A` | Brak pola w punkcie końcowym |
| `additional_color_hexes` | `RGB_2`..`RGB_N` | `N/A` | Mapuje na `RGB_2`..`RGB_5`, wylicza `COLOR_NUMS` z łącznej liczby kolorów |
| `color_type` | `MULTI_MODE` | `filament_color_multi[channel].mode` | Zamienia wartości OrcaSlicer na wartości Snapmaker: `0` (gradient) na `1`, a `1` lub brak wartości (domyślnie) na `0` |
| `diameter` | `N/A` | `N/A` | Brak pola w punkcie końcowym |
| `weight` | `N/A` | `N/A` | Brak pola w punkcie końcowym |

### Przykład {#example}

Dane źródłowe w rozszerzonym formacie OpenSpool U1:

```json
{
  "protocol": "openspool",
  "version": "1.0",
  "brand": "Generic",
  "type": "PLA",
  "subtype": "Basic",
  "color_hex": "#3366CC",
  "alpha": 128,
  "min_temp": 205,
  "max_temp": 225,
  "bed_min_temp": 55,
  "bed_max_temp": 60
}
```

Wywołanie 1 (przekształcenie i zapis przez zewnętrzny mostek lub klienta):

```bash
curl -s http://<host>/printer/filament_detect/set \
  -H 'Content-Type: application/json' \
  -d '{
    "channel": 0,
    "info": {
      "VENDOR": "Generic",
      "MAIN_TYPE": "PLA",
      "SUB_TYPE": "Basic",
      "RGB_1": 3368652,
      "ALPHA": 128,
      "HOTEND_MIN_TEMP": 205,
      "HOTEND_MAX_TEMP": 225,
      "BED_TEMP": 55
    }
  }'
```

Odpowiedź na wywołanie 1:

```json
{
  "state": "success"
}
```

Wywołanie 2 (odczyt `filament_detect`):

```bash
curl -s 'http://<host>/printer/objects/query?filament_detect'
```

Odpowiedź na wywołanie 2 (istotne pola):

```json
{
  "result": {
    "status": {
      "filament_detect": {
        "info": [
          {
            "VENDOR": "Generic",
            "MAIN_TYPE": "PLA",
            "SUB_TYPE": "Basic",
            "RGB_1": 3368652,
            "ALPHA": 128,
            "ARGB_COLOR": 2150852300,
            "HOTEND_MIN_TEMP": 205,
            "HOTEND_MAX_TEMP": 225,
            "BED_TEMP": 55,
            "OFFICIAL": true
          }
        ]
      }
    }
  }
}
```

Wywołanie 3 (odczyt `print_task_config`):

```bash
curl -s 'http://<host>/printer/objects/query?print_task_config'
```

Odpowiedź na wywołanie 3 (istotne pola):

```json
{
  "result": {
    "status": {
      "print_task_config": {
        "filament_vendor": ["Generic"],
        "filament_type": ["PLA"],
        "filament_sub_type": ["Basic"],
        "filament_color_rgba": ["3366CC80"],
        "filament_official": [true]
      }
    }
  }
}
```

Przebieg przekształcenia w tym przykładzie:

| Źródło | Wartość po przekształceniu | Pole docelowe |
|---|---|---|
| `brand = "Generic"` | `VENDOR = "Generic"` | `filament_detect.info[0].VENDOR` |
| `type = "PLA"` | `MAIN_TYPE = "PLA"` | `filament_detect.info[0].MAIN_TYPE` |
| `subtype = "Basic"` | `SUB_TYPE = "Basic"` | `filament_detect.info[0].SUB_TYPE` |
| `color_hex = "#3366CC"` | `RGB_1 = 3368652` | `filament_detect.info[0].RGB_1 = 3368652` |
| `alpha = 128` | `ALPHA = 128` | `filament_detect.info[0].ALPHA = 128` |
| wyliczona | `ARGB_COLOR = (0x80 << 24) \| 0x3366CC` | `filament_detect.info[0].ARGB_COLOR = 2150852300` |
| `min_temp = 205` | `HOTEND_MIN_TEMP = 205` | `filament_detect.info[0].HOTEND_MIN_TEMP` |
| `max_temp = 225` | `HOTEND_MAX_TEMP = 225` | `filament_detect.info[0].HOTEND_MAX_TEMP` |
| `bed_min_temp = 55`, `bed_max_temp = 60` | `BED_TEMP = 55` | `filament_detect.info[0].BED_TEMP` |
| reguła `OFFICIAL` | niepuste `info` | `filament_detect.info[0].OFFICIAL = true` |
| `RGB_1 + ALPHA` | `3366CC80` | `print_task_config.filament_color_rgba[0]` |
| skopiowana tożsamość | `Generic PLA Basic` | `print_task_config.filament_vendor/type/sub_type[0]` |

## Odnośniki {#references}

Nakładki repozytorium:

- `overlays/firmware-extended/13-patch-rfid/root/home/lava/klipper/klippy/extras/filament_protocol_ndef.py`
- `overlays/firmware-extended/13-patch-rfid/patches/02-add-ndef-protocol.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/05-add-filament-detect-set-endpoint.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/09-add-card-event-time.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/11-clear-stale-spool-on-load.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/12-add-ntag-raw-tag-access.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/04-moonraker-socket-exporter.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/05-openspool-gradient-color-mode.patch`
- `overlays/firmware-extended/64-app-openrfid/root/usr/local/share/openrfid/extended/`

Kod źródłowy Klippera:

- `/home/lava/lava/klipper/klippy/extras/filament_detect.py`
- `/home/lava/lava/klipper/klippy/extras/filament_protocol.py`
- `/home/lava/lava/klipper/klippy/extras/print_task_config.py`
