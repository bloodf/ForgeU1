---
title: "Supporto RFID esterno"
---

# Supporto RFID esterno {#external-rfid-support}

Questo documento definisce il contratto di integrazione RFID esterna per ForgeU1. Per il contesto sul flusso di compilazione e overlay, vedi [Compilazione dai sorgenti](../development.md).

## Campi `filament_detect` {#filament_detect-fields}

L'oggetto `filament_detect` contiene lo stato del filamento per canale in `FILAMENT_INFO_STRUCT`. Gli stessi nomi dei campi sono:

- restituiti da `GET /printer/objects/query?filament_detect` su `result.status.filament_detect.info[channel]`
- accettati da `POST /printer/filament_detect/set` nell'oggetto `info` (sottoinsieme scrivibile; chiavi sconosciute rifiutate)

Campi scrivibili:

| Campo | Tipo | Valori / formato accettati | Note |
|---|---|---|---|
| `VENDOR` | `string` | Qualsiasi stringa | |
| `MAIN_TYPE` | `string` | `PLA`, `PETG`, `ABS`, `TPU`, `PVA`, `ASA`, `PA`, `PA-CF`, `PA-GF`, `PC`, `PETG-CF`, `PLA-CF`, `PEBA`, `TPE`, `PAHT-CF`, `PA6-CF`, `PA6-GF`, `ASA-CF` | Altri valori accettati ma non associati al protocollo RFID |
| `SUB_TYPE` | `string` | `Basic`, `Matte`, `SnapSpeed`, `Silk`, `Support`, `HF`, `95A`, `95A HF` | Altri valori accettati ma non associati al protocollo RFID |
| `RGB_1` | `int` | Valore RGB intero | |
| `RGB_2` | `int` | Valore RGB intero | Richiede `COLOR_NUMS` >= 2 in lettura |
| `RGB_3` | `int` | Valore RGB intero | Richiede `COLOR_NUMS` >= 3 in lettura |
| `RGB_4` | `int` | Valore RGB intero | Richiede `COLOR_NUMS` >= 4 in lettura |
| `RGB_5` | `int` | Valore RGB intero | Richiede `COLOR_NUMS` >= 5 in lettura |
| `MULTI_MODE` | `int` | `0` = segmento, `1` = gradiente | Modalità di visualizzazione multicolore (valori Snapmaker); riportata come `filament_color_multi[channel].mode` |
| `ALPHA` | `int` | Intero 0..255 | |
| `HOTEND_MIN_TEMP` | `int` | Intero | |
| `HOTEND_MAX_TEMP` | `int` | Intero | |
| `BED_TEMP` | `int` | Intero | |
| `CARD_UID` | `list[int]` | Array di interi byte | Indica che un tag è fisicamente presente; indipendente dai dati del filamento |
| `CARD_TYPE` | `string` | `NTAG`, `M1` | Tipo hardware del tag; indipendente dai dati del filamento |
| `SKU` | `int` | Intero | |

Campi di sola lettura (restituiti dalla query, non accettati da `set`):

| Campo | Note |
|---|---|
| `ARGB_COLOR` | Derivato: `(ALPHA << 24) \| RGB_1` |
| `OFFICIAL` | `true` quando `info` contiene almeno un campo filamento diverso da `CARD_UID` |
| `CARD_EVENT_TIME` | `float`, `self.reactor.monotonic()` al momento dell'ultima scrittura del record di questo canale, tramite `filament_detect/set` o una lettura hardware M1/NTAG nativa |
| `MANUFACTURER` | |
| `VERSION` | |
| `TRAY` | |
| `COLOR_NUMS` | Derivato: numero di campi `RGB_x` forniti (minimo 1) |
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

## Contratto API: `filament_detect/set` {#api-contract-filament_detectset}

Endpoint:

- `POST /printer/filament_detect/set`

Struttura della richiesta:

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

| Campo | Obbligatorio | Tipo | Valori accettati |
|---|---|---|---|
| `channel` | Sì | `int` | `0..3` |
| `info` | No | `object` | Vedi la semantica di impostazione sotto |
| `clear` | No | `int` o `bool` | `0` (predefinito) o `1`. Con `1` e senza campi filamento, svuota anche lo slot in `print_task_config` |

Risposta:

- Successo: `{"state": "success"}`
- Errore: `{"state": "error", "message": "..."}`

### Semantica di impostazione {#set-semantics}

L'endpoint ha quattro modalità determinate dai campi filamento presenti in `info`. `CARD_UID` è indipendente: può apparire in qualsiasi modalità per registrare la presenza fisica di un tag, anche quando il tag non contiene dati sul filamento:

| Modalità | Contenuto `info` | `OFFICIAL` | Percorso di aggiornamento |
|---|---|---|---|
| Aggiornamento completo | Uno o più campi filamento (± `CARD_UID`) | `true` | Viene chiamato `_filament_info_update`; `print_task_config` viene replicato |
| Tag presente, senza dati | Solo `CARD_UID` | `false` | Assegnazione diretta; `print_task_config` invariato |
| Nessun dato filamento | Vuoto (`{}`) | `false` | Assegnazione diretta; campi filamento ripristinati ai valori predefiniti `FILAMENT_INFO_STRUCT`; `print_task_config` invariato |
| Nessun tag letto | Assente | invariato, o `false` | Se lo slot contiene un `CARD_UID` diverso da zero, solo `state` viene impostato su inattivo e il record viene mantenuto. Altrimenti come un `info` vuoto |

`clear: 1` modifica le ultime tre modalità: se lo slot è ufficiale in `print_task_config`, viene chiamato `_filament_info_update` per svuotarlo anche lì. Il filamento impostato dall'utente non è ufficiale e non viene mai rimosso. Con `clear: 1` e senza `info`, il record viene cancellato anche se contiene un `CARD_UID`.

Un lettore che vuole svuotare uno slot deve inviare `clear: 1`:

```json
{"channel": 0, "info": {}, "clear": 1}
```

Un lettore che non trova un tag omette `info`: una lettura fallita non rimuove una scheda letta in precedenza. Il record viene cancellato quando il filamento viene rimosso, con `FILAMENT_DT_CLEAR` oppure tramite una chiamata con `info` vuoto o `clear: 1`.

`CARD_UID` e `CARD_TYPE` vengono entrambi rimossi prima del calcolo di `has_params`, quindi non contribuiscono mai a `OFFICIAL`. `CARD_TYPE` viene compilato automaticamente nelle letture hardware (`NTAG` tramite `filament_protocol_ndef`, `M1` tramite `filament_protocol`).

`channel` identifica normalmente la testa di destinazione. Quando l'associazione facoltativa dei supporti RFID è abilitata per un lettore esterno, identifica invece il supporto fisico e viene tradotto nella testa configurata prima di aggiornare lo stato del filamento. La modalità esterna predefinita lascia invariati i client API esistenti.

## Integrazione openrfid {#openrfid-integration}

OpenRFID chiama `filament_detect/set` tramite Moonraker. `[components] openrfid_transport` in `extended2.cfg`, oppure **OpenRFID Moonraker Transport** in [firmware-config](../firmware_config.md), seleziona il metodo:

| Valore | Esportatore | File di configurazione | Con `force_logins` di Moonraker |
|---|---|---|---|
| `socket` (predefinito) | `moonraker_socket_exporter`, JSON-RPC `printer.filament_detect.set` su `/oem/printer_data/comms/moonraker.sock` | `openrfid_u1_socket.cfg`, `openrfid_u1_{vendor,generic}_socket.cfg` | Funziona, il socket non richiede accesso |
| `http` (precedente) | `webhook_exporter`, `POST http://localhost/printer/filament_detect/set` | `openrfid_u1_http.cfg`, `openrfid_u1_{vendor,generic}_http.cfg` | Rifiutato con 401 |

Entrambi inviano gli stessi dati. Una sezione esportatore in `openrfid_user.cfg` che modifica solo alcune chiavi di una sezione precedente richiede il nome della sezione del trasporto selezionato, per esempio `[moonraker_socket_exporter success_exporter]`.

Esportatori:

| Esportatore | Evento | Dati | Effetto |
|---|---|---|---|
| `parse_error_exporter` | `tag_parse_error` | `{"channel": N, "info": {"CARD_UID": [...]}}` | Impostazione del solo UID; acquisisce l'UID hardware anche quando i dati del tag non possono essere decodificati |
| `not_present_exporter` | `tag_not_present` | `{"channel": N}` | Nessun tag letto; termina il rilevamento e mantiene la scheda già presente nello slot |
| `success_exporter` | `tag_read` | `{"channel": N, "info": {...}}` | Aggiornamento completo con i dati del filamento del tag |

In modalità di lettura su richiesta, un UID vuoto conta come un tentativo senza rilevare il tag. Quando i tentativi si esauriscono, OpenRFID emette `TAG_NOT_PRESENT`.

`success_exporter` invia `MULTI_MODE` `1` quando il processore riporta `color_mode` `gradient`, e `0` altrimenti. La patch `05-openspool-gradient-color-mode.patch` aggiunge `color_mode` e la lettura di `color_type` e `additional_color_hexes` al processore OpenSpool di OpenRFID. La patch `19-snapmaker-color-mode.patch` aggiunge `color_mode` al processore Snapmaker: nei tag Snapmaker M1, un `MULTI_MODE` pari a `0` dà `segment` e qualsiasi altro valore dà `gradient`. Gli altri processori riportano `0`.

## Input del formato OpenSpool U1 Extended {#openspool-u1-extended-format-input}

Questo firmware usa una variante OpenSpool chiamata **OpenSpool U1 Extended Format**.

Dati minimi:

```json
{
  "protocol": "openspool",
  "type": "PLA",
  "color_hex": "#FF6600"
}
```

Dati estesi:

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

Profilo di associazione OpenSpool U1 Extended:

| Campo OpenSpool | `filament_detect/set.info` | Destinazione `print_task_config` | Regola |
|---|---|---|---|
| `brand` | `VENDOR` | `filament_vendor[channel]` | stringa passata invariata |
| `type` | `MAIN_TYPE` | `filament_type[channel]` | maiuscolo consigliato |
| `subtype` | `SUB_TYPE` | `filament_sub_type[channel]` | stringa passata invariata |
| `color_hex` | `RGB_1` | `filament_color_rgba[channel]` | normalizza a `RRGGBB`, converte in intero; alfa aggiunto dopo |
| `alpha` | `ALPHA` | `filament_color_rgba[channel]` | intero passato invariato; combinato con `RGB_1` come `RRGGBBAA` |
| `min_temp` | `HOTEND_MIN_TEMP` | `N/A` | salvato solo in `filament_detect` |
| `max_temp` | `HOTEND_MAX_TEMP` | `N/A` | salvato solo in `filament_detect` |
| `bed_min_temp`/`bed_max_temp` | `BED_TEMP` | `N/A` | ridotto a una sola temperatura del piano |
| `protocol` | `N/A` | `N/A` | solo convalida del parser |
| `version` | `N/A` | `N/A` | nessun campo endpoint |
| `additional_color_hexes` | `RGB_2`..`RGB_N` | `N/A` | associato a `RGB_2`..`RGB_5`; `COLOR_NUMS` derivato dal numero totale di colori |
| `color_type` | `MULTI_MODE` | `filament_color_multi[channel].mode` | valori OrcaSlicer in valori Snapmaker: `0` (gradiente) diventa `1`; `1` o assente (predefinito) diventa `0` |
| `diameter` | `N/A` | `N/A` | nessun campo endpoint |
| `weight` | `N/A` | `N/A` | nessun campo endpoint |

### Esempio {#example}

Dati sorgente OpenSpool U1 Extended:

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

Chiamata 1 (trasformazione e scrittura del bridge/client esterno):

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

Risposta alla chiamata 1:

```json
{
  "state": "success"
}
```

Chiamata 2 (lettura `filament_detect`):

```bash
curl -s 'http://<host>/printer/objects/query?filament_detect'
```

Risposta alla chiamata 2 (sottoinsieme pertinente):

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

Chiamata 3 (lettura `print_task_config`):

```bash
curl -s 'http://<host>/printer/objects/query?print_task_config'
```

Risposta alla chiamata 3 (sottoinsieme pertinente):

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

Traccia della trasformazione per questo esempio:

| Sorgente | Valore trasformato | Campo destinazione |
|---|---|---|
| `brand = "Generic"` | `VENDOR = "Generic"` | `filament_detect.info[0].VENDOR` |
| `type = "PLA"` | `MAIN_TYPE = "PLA"` | `filament_detect.info[0].MAIN_TYPE` |
| `subtype = "Basic"` | `SUB_TYPE = "Basic"` | `filament_detect.info[0].SUB_TYPE` |
| `color_hex = "#3366CC"` | `RGB_1 = 3368652` | `filament_detect.info[0].RGB_1 = 3368652` |
| `alpha = 128` | `ALPHA = 128` | `filament_detect.info[0].ALPHA = 128` |
| derivato | `ARGB_COLOR = (0x80 << 24) \| 0x3366CC` | `filament_detect.info[0].ARGB_COLOR = 2150852300` |
| `min_temp = 205` | `HOTEND_MIN_TEMP = 205` | `filament_detect.info[0].HOTEND_MIN_TEMP` |
| `max_temp = 225` | `HOTEND_MAX_TEMP = 225` | `filament_detect.info[0].HOTEND_MAX_TEMP` |
| `bed_min_temp = 55`, `bed_max_temp = 60` | `BED_TEMP = 55` | `filament_detect.info[0].BED_TEMP` |
| regola `OFFICIAL` | `info` non vuoto | `filament_detect.info[0].OFFICIAL = true` |
| `RGB_1 + ALPHA` | `3366CC80` | `print_task_config.filament_color_rgba[0]` |
| identità replicata | `Generic PLA Basic` | `print_task_config.filament_vendor/type/sub_type[0]` |

## Riferimenti {#references}

Overlay del repository:

- `overlays/firmware-extended/13-patch-rfid/root/home/lava/klipper/klippy/extras/filament_protocol_ndef.py`
- `overlays/firmware-extended/13-patch-rfid/patches/02-add-ndef-protocol.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/05-add-filament-detect-set-endpoint.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/09-add-card-event-time.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/11-clear-stale-spool-on-load.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/12-add-ntag-raw-tag-access.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/04-moonraker-socket-exporter.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/05-openspool-gradient-color-mode.patch`
- `overlays/firmware-extended/64-app-openrfid/root/usr/local/share/openrfid/extended/`

Codice sorgente Klipper:

- `/home/lava/lava/klipper/klippy/extras/filament_detect.py`
- `/home/lava/lava/klipper/klippy/extras/filament_protocol.py`
- `/home/lava/lava/klipper/klippy/extras/print_task_config.py`
