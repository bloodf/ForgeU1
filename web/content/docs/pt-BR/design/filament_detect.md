---
title: "Suporte a RFID externo"
---

# Suporte a RFID externo {#external-rfid-support}

Este documento define o contrato de integração de RFID externo para o ForgeU1. Para contexto sobre compilação e fluxo de overlays, consulte [Compilação a partir do código-fonte](../development.md).

## Campos de `filament_detect` {#filament_detect-fields}

O objeto `filament_detect` mantém o estado de filamento por canal em `FILAMENT_INFO_STRUCT`. Os mesmos nomes de campos são:

- retornados por `GET /printer/objects/query?filament_detect` em `result.status.filament_detect.info[channel]`
- aceitos por `POST /printer/filament_detect/set` no objeto `info` (subconjunto gravável; chaves desconhecidas são rejeitadas)

Campos graváveis:

| Campo | Tipo | Valores aceitos / formato | Notas |
|---|---|---|---|
| `VENDOR` | `string` | Qualquer string | |
| `MAIN_TYPE` | `string` | `PLA`, `PETG`, `ABS`, `TPU`, `PVA`, `ASA`, `PA`, `PA-CF`, `PA-GF`, `PC`, `PETG-CF`, `PLA-CF`, `PEBA`, `TPE`, `PAHT-CF`, `PA6-CF`, `PA6-GF`, `ASA-CF` | Outros valores são aceitos, mas não mapeados para o protocolo RFID |
| `SUB_TYPE` | `string` | `Basic`, `Matte`, `SnapSpeed`, `Silk`, `Support`, `HF`, `95A`, `95A HF` | Outros valores são aceitos, mas não mapeados para o protocolo RFID |
| `RGB_1` | `int` | Valor RGB inteiro | |
| `RGB_2` | `int` | Valor RGB inteiro | Exige `COLOR_NUMS` >= 2 na leitura |
| `RGB_3` | `int` | Valor RGB inteiro | Exige `COLOR_NUMS` >= 3 na leitura |
| `RGB_4` | `int` | Valor RGB inteiro | Exige `COLOR_NUMS` >= 4 na leitura |
| `RGB_5` | `int` | Valor RGB inteiro | Exige `COLOR_NUMS` >= 5 na leitura |
| `MULTI_MODE` | `int` | `0` = segmento, `1` = gradiente | Modo de exibição multicolorido (valores Snapmaker); informado como `filament_color_multi[channel].mode` |
| `ALPHA` | `int` | Inteiro 0..255 | |
| `HOTEND_MIN_TEMP` | `int` | Inteiro | |
| `HOTEND_MAX_TEMP` | `int` | Inteiro | |
| `BED_TEMP` | `int` | Inteiro | |
| `CARD_UID` | `list[int]` | Array de bytes inteiros | Indica a presença física de uma etiqueta; independente dos dados do filamento |
| `CARD_TYPE` | `string` | `NTAG`, `M1` | Tipo de hardware da etiqueta; independente dos dados do filamento |
| `SKU` | `int` | Inteiro | |

Campos somente de leitura (retornados pela consulta, não aceitos por `set`):

| Campo | Notas |
|---|---|
| `ARGB_COLOR` | Derivado: `(ALPHA << 24) \| RGB_1` |
| `OFFICIAL` | `true` quando `info` contém pelo menos um campo de filamento diferente de `CARD_UID` |
| `CARD_EVENT_TIME` | `float`, `self.reactor.monotonic()` no momento em que o registro deste canal foi gravado pela última vez, por `filament_detect/set` ou por uma leitura nativa do hardware M1/NTAG |
| `MANUFACTURER` | |
| `VERSION` | |
| `TRAY` | |
| `COLOR_NUMS` | Derivado: quantidade de campos `RGB_x` fornecidos (mínimo 1) |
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

## Contrato da API: `filament_detect/set` {#api-contract-filament_detectset}

Endpoint:

- `POST /printer/filament_detect/set`

Estrutura da solicitação:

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

| Campo | Obrigatório | Tipo | Valores aceitos |
|---|---|---|---|
| `channel` | Sim | `int` | `0..3` |
| `info` | Não | `object` | Consulte a semântica de definição abaixo |
| `clear` | Não | `int` ou `bool` | `0` (padrão) ou `1`. Com `1` e sem campos de filamento, também esvazia o slot em `print_task_config` |

Resposta:

- Sucesso: `{"state": "success"}`
- Erro: `{"state": "error", "message": "..."}`

### Semântica de definição {#set-semantics}

O endpoint tem quatro modos determinados pelos campos de filamento presentes em `info`. `CARD_UID` é independente — pode aparecer em qualquer modo para registrar a presença física de uma etiqueta, mesmo quando ela não contém dados de filamento:

| Modo | Conteúdo de `info` | `OFFICIAL` | Caminho de atualização |
|---|---|---|---|
| Atualização completa | Um ou mais campos de filamento (± `CARD_UID`) | `true` | `_filament_info_update` chamado; `print_task_config` espelhado |
| Etiqueta presente, sem dados | Apenas `CARD_UID` | `false` | Atribuição direta; `print_task_config` inalterado |
| Sem dados de filamento | Vazio (`{}`) | `false` | Atribuição direta; campos de filamento redefinidos aos padrões `FILAMENT_INFO_STRUCT`; `print_task_config` inalterado |
| Nenhuma etiqueta lida | Ausente | inalterado ou `false` | Enquanto o slot contiver `CARD_UID` diferente de zero, apenas `state` é definido como ocioso e o registro é mantido. Caso contrário, é igual a um `info` vazio |

`clear: 1` altera os três últimos modos: se o slot for oficial em `print_task_config`, `_filament_info_update` é chamado para esvaziá-lo lá também. Filamento definido pelo usuário não é oficial e nunca é removido. Com `clear: 1` e sem `info`, o registro é limpo mesmo quando contém um `CARD_UID`.

Um leitor que queira esvaziar um slot deve enviar `clear: 1`:

```json
{"channel": 0, "info": {}, "clear": 1}
```

Um leitor que não encontra etiqueta omite `info`: uma leitura malsucedida não remove um cartão lido anteriormente. O registro é limpo quando o filamento é removido, com `FILAMENT_DT_CLEAR` ou por uma chamada com `info` vazio ou `clear: 1`.

`CARD_UID` e `CARD_TYPE` são removidos antes do cálculo de `has_params`, portanto nunca contribuem para `OFFICIAL`. `CARD_TYPE` é preenchido automaticamente em leituras de hardware (`NTAG` por `filament_protocol_ndef`, `M1` por `filament_protocol`).

`channel` normalmente identifica o cabeçote de destino. Quando o mapeamento opcional de suporte RFID está ativado para um leitor externo, ele identifica o suporte físico e é convertido para o cabeçote configurado antes da atualização do estado do filamento. O modo externo padrão mantém os clientes existentes da API inalterados.

## Integração openrfid {#openrfid-integration}

O OpenRFID chama `filament_detect/set` pelo Moonraker. `[components] openrfid_transport` em `extended2.cfg`, ou **OpenRFID Moonraker Transport** no [firmware-config](../firmware_config.md), seleciona como:

| Valor | Exportador | Arquivos de configuração | Com `force_logins` do Moonraker |
|---|---|---|---|
| `socket` (padrão) | `moonraker_socket_exporter`, JSON-RPC `printer.filament_detect.set` em `/oem/printer_data/comms/moonraker.sock` | `openrfid_u1_socket.cfg`, `openrfid_u1_{vendor,generic}_socket.cfg` | Funciona, o socket não precisa de login |
| `http` (legado) | `webhook_exporter`, `POST http://localhost/printer/filament_detect/set` | `openrfid_u1_http.cfg`, `openrfid_u1_{vendor,generic}_http.cfg` | Rejeitado com 401 |

Ambos enviam os mesmos dados. Uma seção de exportador em `openrfid_user.cfg` que altera apenas algumas chaves de uma seção acima precisa do nome da seção do transporte selecionado, por exemplo `[moonraker_socket_exporter success_exporter]`.

Exportadores:

| Exportador | Evento | Conteúdo | Efeito |
|---|---|---|---|
| `parse_error_exporter` | `tag_parse_error` | `{"channel": N, "info": {"CARD_UID": [...]}}` | Definição apenas de UID; captura o UID do hardware mesmo quando o conteúdo da etiqueta não pode ser decodificado |
| `not_present_exporter` | `tag_not_present` | `{"channel": N}` | Nenhuma etiqueta lida; encerra a detecção e mantém o cartão que o slot já contém |
| `success_exporter` | `tag_read` | `{"channel": N, "info": {...}}` | Atualização completa com os dados de filamento da etiqueta |

No modo de leitura por solicitação, um UID vazio conta como uma tentativa sem detectar a etiqueta. Quando as tentativas se esgotam, o OpenRFID emite `TAG_NOT_PRESENT`.

`success_exporter` envia `MULTI_MODE` `1` quando o processador informa `color_mode` `gradient`, e `0` caso contrário. O patch `05-openspool-gradient-color-mode.patch` adiciona `color_mode` e a leitura de `color_type` e `additional_color_hexes` ao processador OpenSpool do OpenRFID. O patch `19-snapmaker-color-mode.patch` adiciona `color_mode` ao processador Snapmaker: nas tags Snapmaker M1, um `MULTI_MODE` igual a `0` resulta em `segment`, e qualquer outro valor resulta em `gradient`. Os demais processadores informam `0`.

## Entrada do formato OpenSpool U1 Extended {#openspool-u1-extended-format-input}

Este firmware usa uma variante OpenSpool chamada **OpenSpool U1 Extended Format**.

Conteúdo mínimo:

```json
{
  "protocol": "openspool",
  "type": "PLA",
  "color_hex": "#FF6600"
}
```

Conteúdo estendido:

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

Perfil de mapeamento OpenSpool U1 Extended:

| Campo OpenSpool | `filament_detect/set.info` | Destino `print_task_config` | Regra |
|---|---|---|---|
| `brand` | `VENDOR` | `filament_vendor[channel]` | string passada sem alteração |
| `type` | `MAIN_TYPE` | `filament_type[channel]` | recomendado em maiúsculas |
| `subtype` | `SUB_TYPE` | `filament_sub_type[channel]` | string passada sem alteração |
| `color_hex` | `RGB_1` | `filament_color_rgba[channel]` | normalizar para `RRGGBB`, converter em inteiro; alfa acrescentado depois |
| `alpha` | `ALPHA` | `filament_color_rgba[channel]` | inteiro passado sem alteração; combinado com `RGB_1` como `RRGGBBAA` |
| `min_temp` | `HOTEND_MIN_TEMP` | `N/A` | armazenado somente em `filament_detect` |
| `max_temp` | `HOTEND_MAX_TEMP` | `N/A` | armazenado somente em `filament_detect` |
| `bed_min_temp`/`bed_max_temp` | `BED_TEMP` | `N/A` | reduzido a uma única temperatura de mesa |
| `protocol` | `N/A` | `N/A` | apenas validação do parser |
| `version` | `N/A` | `N/A` | sem campo no endpoint |
| `additional_color_hexes` | `RGB_2`..`RGB_N` | `N/A` | mapeado para `RGB_2`..`RGB_5`; `COLOR_NUMS` derivado da contagem total de cores |
| `color_type` | `MULTI_MODE` | `filament_color_multi[channel].mode` | valores OrcaSlicer para valores Snapmaker: `0` (gradiente) torna-se `1`; `1` ou ausente (padrão) torna-se `0` |
| `diameter` | `N/A` | `N/A` | sem campo no endpoint |
| `weight` | `N/A` | `N/A` | sem campo no endpoint |

### Exemplo {#example}

Conteúdo OpenSpool U1 Extended de origem:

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

Chamada 1 (transformação e gravação por ponte ou cliente externo):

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

Resposta da chamada 1:

```json
{
  "state": "success"
}
```

Chamada 2 (leitura de `filament_detect`):

```bash
curl -s 'http://<host>/printer/objects/query?filament_detect'
```

Resposta da chamada 2 (subconjunto relevante):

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

Chamada 3 (leitura de `print_task_config`):

```bash
curl -s 'http://<host>/printer/objects/query?print_task_config'
```

Resposta da chamada 3 (subconjunto relevante):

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

Rastreamento da transformação neste exemplo:

| Origem | Valor transformado | Campo de destino |
|---|---|---|
| `brand = "Generic"` | `VENDOR = "Generic"` | `filament_detect.info[0].VENDOR` |
| `type = "PLA"` | `MAIN_TYPE = "PLA"` | `filament_detect.info[0].MAIN_TYPE` |
| `subtype = "Basic"` | `SUB_TYPE = "Basic"` | `filament_detect.info[0].SUB_TYPE` |
| `color_hex = "#3366CC"` | `RGB_1 = 3368652` | `filament_detect.info[0].RGB_1 = 3368652` |
| `alpha = 128` | `ALPHA = 128` | `filament_detect.info[0].ALPHA = 128` |
| derivado | `ARGB_COLOR = (0x80 << 24) \| 0x3366CC` | `filament_detect.info[0].ARGB_COLOR = 2150852300` |
| `min_temp = 205` | `HOTEND_MIN_TEMP = 205` | `filament_detect.info[0].HOTEND_MIN_TEMP` |
| `max_temp = 225` | `HOTEND_MAX_TEMP = 225` | `filament_detect.info[0].HOTEND_MAX_TEMP` |
| `bed_min_temp = 55`, `bed_max_temp = 60` | `BED_TEMP = 55` | `filament_detect.info[0].BED_TEMP` |
| regra `OFFICIAL` | `info` não vazio | `filament_detect.info[0].OFFICIAL = true` |
| `RGB_1 + ALPHA` | `3366CC80` | `print_task_config.filament_color_rgba[0]` |
| identidade espelhada | `Generic PLA Basic` | `print_task_config.filament_vendor/type/sub_type[0]` |

## Referências {#references}

Overlays do repositório:

- `overlays/firmware-extended/13-patch-rfid/root/home/lava/klipper/klippy/extras/filament_protocol_ndef.py`
- `overlays/firmware-extended/13-patch-rfid/patches/02-add-ndef-protocol.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/05-add-filament-detect-set-endpoint.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/09-add-card-event-time.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/11-clear-stale-spool-on-load.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/12-add-ntag-raw-tag-access.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/04-moonraker-socket-exporter.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/05-openspool-gradient-color-mode.patch`
- `overlays/firmware-extended/64-app-openrfid/root/usr/local/share/openrfid/extended/`

Código-fonte do Klipper:

- `/home/lava/lava/klipper/klippy/extras/filament_detect.py`
- `/home/lava/lava/klipper/klippy/extras/filament_protocol.py`
- `/home/lava/lava/klipper/klippy/extras/print_task_config.py`
