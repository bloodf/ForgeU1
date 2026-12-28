---
title: "Projekt integracji ze Spoolman"
---

# Projekt integracji ze Spoolman {#spoolman-integration-design}

# Pola niestandardowe Spoolman {#spoolman-custom-fields}

| Obiekt | Klucz | Przeznaczenie |
|--------|-----|---------|
| `spool` | `card_uids` | Identyfikatory UID NFC przypisane do szpuli, zapisane wielkimi cyframi szesnastkowymi i oddzielone przecinkami |
| `filament` | `variant` | Podtyp lub wariant filamentu (np. „Silk”, „Matte”) |

Oba pola stosują używaną w Spoolman konwencję podwójnej serializacji ciągów. Wartość wewnętrzna jest kodowana w JSON przed zapisem. Na przykład pojedynczy UID `"AABBCCDD"` jest zapisywany jako `"\"AABBCCDD\""`. `spoollink` dekoduje wartości przy odczycie i ponownie je koduje przy zapisie.

## Pole niestandardowe `card_uids` {#card_uids-custom-field}

Identyfikatory UID tagów NFC są przechowywane w polu niestandardowym `card_uids` obiektu szpuli w Spoolman.

### Definicja pola (tworzona przy pierwszym teście połączenia) {#field-definition-created-on-first-connection-test}

```json
{
  "key": "card_uids",
  "name": "Card UIDs",
  "entity_type": "spool",
  "field_type": "text",
  "order": 1,
  "default_value": "\"\""
}
```

### Format przesyłanych danych {#wire-format}

Wartość `extra.card_uids` to **ciąg znaków zakodowany w JSON**. Przed wysłaniem klient otacza samą wartość cudzysłowami zgodnie z JSON. Odbiorca otrzymuje ciąg JSON zawierający drugi ciąg JSON:

```
extra.card_uids = "\"AABBCCDD,11223344\""
```

Po zdekodowaniu wewnętrzny ciąg zawiera UID zapisane wielkimi cyframi szesnastkowymi, rozdzielone przecinkami:

```
AABBCCDD,11223344
```

### Reguła kodowania {#encoding-rule}

Przed zapisem zakoduj w JSON ciąg UID oddzielonych przecinkami:

```
jsonEncode("AABBCCDD,11223344") → "\"AABBCCDD,11223344\""
```

### Reguła dekodowania {#decoding-rule}

Podczas odczytu usuń zewnętrzne cudzysłowy JSON, jeśli występują. Obsłuż postać zakodowaną i surową:

```
raw = "\"AABBCCDD,11223344\""
decoded = AABBCCDD,11223344
uids = ["AABBCCDD", "11223344"]
```

### Treść żądania PATCH dla `card_uids` {#patch-body-for-card_uids}

```json
{
  "extra": {
    "card_uids": "\"AABBCCDD,11223344\""
  }
}
```

---

## Format UID {#uid-format}

UID tagów NFC są zapisywane **szesnastkowo, wielkimi literami i bez separatorów**:

```
AABBCCDD        (4-byte UID)
04A1B2C3D4E5F6  (7-byte UID)
```

---

## Reguła synchronizacji („Dodaj do bieżącej szpuli, usuń z pozostałych”) {#sync-logic-add-to-current-remove-from-others}

Gdy tag NFC zostanie odczytany lub przypisany do szpuli:

1. **Pobierz** docelową szpulę przez `GET api/v1/spool/{id}`.
2. **Dopisz** UID tagu do `extra.card_uids`, jeśli go tam nie ma.
3. **Zapisz** zmienioną listę UID przez `PATCH api/v1/spool/{id}`.
4. **Wyszukaj** inne aktywne szpule zawierające ten sam UID. Pobieraj szpule
   po 1000 na stronę za pomocą `limit` i `offset`, a następnie filtruj według `card_uids`. Strona z mniej niż 1000 rekordów kończy wyszukiwanie. Powtórzony identyfikator szpuli unieważnia wynik.
5. **Usuń** UID z `card_uids` każdej pozostałej szpuli i zapisz zmiany przez `PATCH`.

Uzgadnianie pamięci podręcznej używa tego samego zestawu danych pobieranego stronami. Gdy nie uda się pobrać strony, zachowuje dotychczasową pamięć podręczną. Menedżer filamentu również pobiera aktywne szpule stronami i wyświetla każdy identyfikator szpuli raz. Narzędzie migracji uwzględnia szpule zarchiwizowane.

---

## Pole niestandardowe `variant` (filament) {#variant-custom-field-filament}

Wariant filamentu (np. „Silk”, „Matte”) jest przechowywany w polu niestandardowym `variant` obiektu filamentu w Spoolman.

### Definicja pola (tworzona przy pierwszym teście połączenia) {#field-definition-created-on-first-connection-test-1}

```json
{
  "key": "variant",
  "name": "Variant",
  "entity_type": "filament",
  "field_type": "text",
  "order": 1,
  "default_value": "\"\""
}
```

Wartość używa tej samej konwencji kodowania ciągu JSON co `card_uids`:

```
extra.variant = "\"Silk\""
```

### Treść żądania utworzenia filamentu z wariantem {#create-filament-body-with-variant}

```json
{
  "name": "Galaxy Black Silk",
  "material": "PLA",
  "extra": {
    "variant": "\"Silk\""
  }
}
```

# Natywne tagi Spoolman {#spoolman-native-tags}

Spoolman v0.27.0 dodał obsługę tagów NFC/RFID identyfikowanych przez sprzętowy UID ([Donkie/Spoolman#1096](https://github.com/Donkie/Spoolman/pull/1096)). Tag należy do dokładnie jednej szpuli lub jednego filamentu. Jego UID jest normalizowany do zapisu szesnastkowego wielkimi literami bez separatorów, tak samo jak w `card_uids`.

| Operacja | Żądanie |
|-----------|---------|
| Wyszukaj | `GET api/v1/spool?tag={uid}` |
| Powiąż | `POST api/v1/spool/{id}/tag` z `{"uid": "{uid}"}` lub `409` z `spool_id`, jeśli tag jest przypisany do innej szpuli |
| Usuń powiązanie | `DELETE api/v1/spool/{id}/tag/{uid}` |

Odpowiedzi dotyczące szpul zawierają powiązane tagi jako `tags: [{"uid": ...}]`.

## Wybór sposobu zapisu {#choosing-the-store}

SpoolLink i Menedżer filamentu korzystają z jednego sposobu zapisu. Określa go `tag_store` w sekcji `[spoolman]` pliku `extended2.cfg`, na podstawie której generowana jest sekcja `[spoollink]` Moonrakera:

- `card_uids` (domyślnie) – pole niestandardowe `card_uids`, dostępne w każdej wersji Spoolman.
- `native` (eksperymentalne) – natywne tagi. SpoolLink sprawdza `GET api/v1/info` podczas uruchamiania i przed każdym
  wyszukaniem karty, dopóki serwer nie zgłosi wersji `0.27.0` lub nowszej. Starszy serwer zwraca błąd wyszukiwania, a SpoolLink nie przełącza się na inny sposób zapisu.

## Przełączanie i migracja {#switching-and-migration}

Ustawienie **Magazyn tagów Spoolman** w Konfiguracji oprogramowania układowego zmienia sposób zapisu. Zatrzymuje Moonrakera, uruchamia `spoollink_migrate.py --host {url} {store}`, ustawia `tag_store` tylko po udanej migracji i ponownie uruchamia Moonrakera. Skrypt pobiera listę wszystkich szpul (`limit=1000&offset=...&allow_archived=true`, ze wszystkich stron wyników) i przenosi każde powiązanie do wybranego miejsca zapisu.

Przy migracji do `native` dla każdego wpisu `card_uids`:

- tworzy powiązanie z natywnym tagiem, a następnie usuwa wpis z `card_uids`.
- usuwa wpis z `card_uids` bez tworzenia powiązania, jeśli tag jest już przypisany do innej szpuli
  (`409`), ponieważ powiązanie przez tag jest nowsze.
- pozostawia wpis w `card_uids` i zgłasza go, gdy ten sam UID występuje na kilku szpulach lub
  gdy utworzenie powiązania nie powiedzie się.

Przy migracji do `card_uids` skrypt dopisuje każdy tag szpuli do `card_uids` (tworzy pole, jeśli go brakuje), usuwa UID z `card_uids` pozostałych szpul, a następnie usuwa powiązanie z tagiem. W wersjach Spoolman starszych niż `0.27.0` nie ma tagów, więc nic nie jest przenoszone.

Operacja **Ponów migrację tagów Spoolman** w sekcji rozwiązywania problemów Konfiguracji oprogramowania układowego ponownie uruchamia skrypt dla bieżącego sposobu zapisu i próbuje przenieść pozostałe powiązania.

# Przepływ danych składnika `spoollink` {#spoollink-component-flow}

`spoollink` jest składnikiem Moonrakera (`moonraker/components/spoollink.py`) ładowanym, gdy konfiguracja Moonrakera zawiera sekcję `[spoollink]`. Działa w pętli zdarzeń Moonrakera i korzysta bezpośrednio z wbudowanych składników `http_client`, `klippy_apis` oraz `spoolman`. Nie utrzymuje własnego połączenia WebSocket.

1. Podczas tworzenia `spoollink` wywołuje `server.register_remote_method("spoollink_resolve_spool", ...)`.
   Moonraker ponownie rejestruje składnik w Klipperze przy każdym zdarzeniu `ready` w Klippy, dzięki czemu powiązanie działa po restartach Klippera.
2. Podczas uruchamiania (`component_init`) `spoollink` wywołuje `GET api/v1/field/spool` oraz
   `GET api/v1/field/filament`, aby sprawdzić, czy istnieją pola niestandardowe `card_uids` i `variant`. Tworzy brakujące pola przez `POST api/v1/field/{entity}/{key}` (`card_uids` tylko wtedy, gdy służy do [przechowywania UID kart](#choosing-the-store)). Przy `tag_store: native` najpierw sprawdza `GET api/v1/info` pod kątem obsługi natywnych tagów.
3. Klipper (lub AFC) wywołuje `spoollink_resolve_spool` z `channel`, `spool_id` lub `card_uid`. Może przekazać kilka z nich.
   `POST /server/spoollink/assign` wykonuje ten sam krok bezpośrednio, bez G-code. Z `spool_id: 0` wywołuje `spoollink/set` z `status: "clear"` i usuwa powiązanie z kartą.
4. `spoollink` wyszukuje szpulę w Spoolman:
   - Według identyfikatora: `GET api/v1/spool/{id}`
   - Według UID karty: `GET api/v1/spool?tag={uid}` przy natywnych tagach, w pozostałych przypadkach
     `GET api/v1/spool?limit=1000` z filtrowaniem po stronie klienta według `extra.card_uids`
     (UID w zapisie szesnastkowym wielkimi literami, oddzielone przecinkami i zakodowane w JSON).
5. Jeśli podano zarówno `spool_id`, jak i `card_uid`, ten sam UID jest najpierw usuwany ze wszystkich pozostałych szpul.
   UID może należeć tylko do jednej szpuli naraz. Jeśli karta nie jest jeszcze przypisana do szpuli, `spoollink` tworzy powiązanie przez `POST api/v1/spool/{id}/tag` przy natywnych tagach albo `PATCH api/v1/spool/{id}` z `{"extra": {"card_uids": "\"UID1,UID2\""}}` (ciąg JSON wymagany przez API pól niestandardowych Spoolman).
6. Po powodzeniu `spoollink` przekazuje znalezione dane filamentu do Klippera przez
   punkt końcowy `spoollink/set` (rejestrowany przez router Klippera `[spoollink]`), który scala je z `filament_protocol.FILAMENT_INFO_STRUCT` i stosuje w `print_task_config`.
7. Po włączeniu `force_generic_vendor` w SpoolLink metadane filamentów innych producentów niż Snapmaker
   wysyłane do Klippera używają `Generic` jako producenta i mają pusty wariant. Znaleziony obiekt Spoolman, identyfikator szpuli, UID karty, dane pamięci podręcznej, śledzenie aktywnej szpuli i raportowanie zużycia pozostają bez zmian.
8. Klipper zapisuje metadane w `print_task_config` i powiadamia subskrybentów.
   `AFC_lane.get_status()` udostępnia `spool_id` we Fluidd i Mainsail.
9. Gdy `clear_missing_card` jest włączone (domyślnie), aktualizacja `filament_detect`
   z nowszym `CARD_EVENT_TIME`, bez `CARD_UID` i `CARD_TYPE` oraz z `OFFICIAL` równym false oznacza odczyt, który nie wykrył karty. Jeśli `spoollink` przypisał szpulę do kanału na podstawie odczytu karty i `print_task_config` nadal zawiera identyfikator tej szpuli, `spoollink` czyści kanał przez `spoollink/set` z pustymi danymi. Wykonuje to pod blokadą kanału, tak jak fabryczny Klipper przy wyjmowaniu filamentu. Szpula w Spoolman pozostaje bez zmian, a karta nadal jest przypisana, więc ponowny odczyt karty ładuje ją z powrotem. Czyszczenie nie następuje dla szpuli przypisanej bez karty (`SET_SPOOL_ID` na pustym kanale), tagu, który odpowiedział, ale nie dał się odczytać (ustawione `CARD_TYPE`), po zmianie szpuli kanału w innym miejscu, po bezpośrednim czyszczeniu przez `/server/spoollink/assign` ani przy pierwszym odczycie po ponownym uruchomieniu Klippera. Informacja o karcie, która przypisała szpulę, istnieje tylko w pamięci Moonrakera.


# Testowanie {#testing}

`overlays/firmware-extended/38-feature-spoollink/test/run-spoolman.sh` uruchamia `spoolman_test.py` na świeżym kontenerze `ghcr.io/donkie/spoolman` dla każdej wersji (domyślnie `0.27.0` i `0.26.1` lub podane wersje). Test ładuje rzeczywisty składnik `spoollink` z atrapami części Moonrakera i uruchamia `spoollink_migrate.py` oraz polecenia Konfiguracji oprogramowania układowego z tymczasowym `extended2.cfg`. Obejmuje oba sposoby zapisu UID kart, migrację w obu kierunkach i odrzucanie natywnych tagów w starszym Spoolman. Wymaga Dockera i Pythona 3 oraz PyYAML do kontroli Konfiguracji oprogramowania układowego.

`spoollink_assign_test.py` w tym samym katalogu testuje `/server/spoollink/assign` i czyszczenie `spoollink/set` bez Dockera, z atrapą Spoolman działającą w pamięci.
