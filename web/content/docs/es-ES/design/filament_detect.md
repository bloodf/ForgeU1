---
title: "Compatibilidad con RFID externo"
---

# Compatibilidad con RFID externo {#external-rfid-support}

Este documento define el contrato de integración RFID externo para ForgeU1. Para el contexto del flujo de compilación y capas, consulte [Compilar desde el código fuente](../development.md).

## Campos de `filament_detect` {#filament_detect-fields}

El objeto `filament_detect` contiene el estado del filamento por canal en `FILAMENT_INFO_STRUCT`. Los mismos nombres de campos son:

- devueltos por `GET /printer/objects/query?filament_detect` en `result.status.filament_detect.info[channel]`
- aceptados por `POST /printer/filament_detect/set` en el objeto `info` (subconjunto editable; se rechazan claves desconocidas)

Campos editables:

| Campo | Tipo | Valores / formato aceptados | Notas |
|---|---|---|---|
| `VENDOR` | `string` | Cualquier cadena | |
| `MAIN_TYPE` | `string` | `PLA`, `PETG`, `ABS`, `TPU`, `PVA`, `ASA`, `PA`, `PA-CF`, `PA-GF`, `PC`, `PETG-CF`, `PLA-CF`, `PEBA`, `TPE`, `PAHT-CF`, `PA6-CF`, `PA6-GF`, `ASA-CF` | Se aceptan otros valores, pero no se asignan al protocolo RFID |
| `SUB_TYPE` | `string` | `Basic`, `Matte`, `SnapSpeed`, `Silk`, `Support`, `HF`, `95A`, `95A HF` | Se aceptan otros valores, pero no se asignan al protocolo RFID |
| `RGB_1` | `int` | Valor RGB entero | |
| `RGB_2` | `int` | Valor RGB entero | Requiere `COLOR_NUMS` >= 2 al leer |
| `RGB_3` | `int` | Valor RGB entero | Requiere `COLOR_NUMS` >= 3 al leer |
| `RGB_4` | `int` | Valor RGB entero | Requiere `COLOR_NUMS` >= 4 al leer |
| `RGB_5` | `int` | Valor RGB entero | Requiere `COLOR_NUMS` >= 5 al leer |
| `MULTI_MODE` | `int` | `0` = segmento, `1` = degradado | Modo de visualización multicolor (valores Snapmaker); se informa como `filament_color_multi[channel].mode` |
| `ALPHA` | `int` | Entero 0..255 | |
| `HOTEND_MIN_TEMP` | `int` | Entero | |
| `HOTEND_MAX_TEMP` | `int` | Entero | |
| `BED_TEMP` | `int` | Entero | |
| `CARD_UID` | `list[int]` | Matriz de bytes enteros | Indica que hay una etiqueta física presente; independiente de los datos de filamento |
| `CARD_TYPE` | `string` | `NTAG`, `M1` | Tipo de hardware de la etiqueta; independiente de los datos de filamento |
| `SKU` | `int` | Entero | |

Campos de solo lectura (devueltos por la consulta, no aceptados por `set`):

| Campo | Notas |
|---|---|
| `ARGB_COLOR` | Derivado: `(ALPHA << 24) \| RGB_1` |
| `OFFICIAL` | `true` cuando `info` contiene al menos un campo de filamento distinto de `CARD_UID` |
| `CARD_EVENT_TIME` | `float`, `self.reactor.monotonic()` en el momento de la última escritura del registro de este canal, por `filament_detect/set` o por lectura de hardware nativo M1/NTAG |
| `MANUFACTURER` | |
| `VERSION` | |
| `TRAY` | |
| `COLOR_NUMS` | Derivado: cantidad de campos `RGB_x` proporcionados (mínimo 1) |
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

## Contrato de API: `filament_detect/set` {#api-contract-filament_detectset}

Punto de acceso:

- `POST /printer/filament_detect/set`

Estructura de la solicitud:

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

| Campo | Obligatorio | Tipo | Valores aceptados |
|---|---|---|---|
| `channel` | Sí | `int` | `0..3` |
| `info` | No | `object` | Consulte la semántica de asignación a continuación |
| `clear` | No | `int` o `bool` | `0` (predeterminado) o `1`. Con `1` y sin campos de filamento, también vacía la ranura en `print_task_config` |

Respuesta:

- Correcto: `{"state": "success"}`
- Error: `{"state": "error", "message": "..."}`

### Semántica de asignación {#set-semantics}

El punto de acceso tiene cuatro modos determinados por los campos de filamento presentes en `info`. `CARD_UID` es independiente: puede aparecer en cualquier modo para registrar la presencia de una etiqueta física, incluso cuando la etiqueta no contiene datos de filamento:

| Modo | Contenido de `info` | `OFFICIAL` | Ruta de actualización |
|---|---|---|---|
| Actualización completa | Uno o más campos de filamento (± `CARD_UID`) | `true` | Se llama a `_filament_info_update`; se refleja `print_task_config` |
| Etiqueta presente, sin datos | Solo `CARD_UID` | `false` | Asignación directa; `print_task_config` sin cambios |
| Sin datos de filamento | Vacío (`{}`) | `false` | Asignación directa; campos de filamento restablecidos a valores predeterminados `FILAMENT_INFO_STRUCT`; `print_task_config` sin cambios |
| Sin lectura de etiqueta | Ausente | sin cambios, o `false` | Mientras la ranura tenga un `CARD_UID` distinto de cero, solo se establece `state` en inactivo y se conserva el registro. En caso contrario, igual que un `info` vacío |

`clear: 1` cambia los últimos tres modos: si la ranura es oficial en `print_task_config`, se llama a `_filament_info_update` para vaciarla también allí. El filamento establecido por el usuario no es oficial y nunca se elimina. Con `clear: 1` y sin `info`, el registro se borra incluso cuando contiene un `CARD_UID`.

Un lector que quiera vaciar una ranura debe enviar `clear: 1`:

```json
{"channel": 0, "info": {}, "clear": 1}
```

Un lector que no encuentra etiqueta omite `info`: una lectura fallida no elimina una tarjeta leída anteriormente. El registro se borra cuando se retira el filamento, con `FILAMENT_DT_CLEAR` o mediante una llamada con `info` o `clear: 1` vacío.

Tanto `CARD_UID` como `CARD_TYPE` se extraen antes de calcular `has_params`, por lo que nunca contribuyen a `OFFICIAL`. `CARD_TYPE` se rellena automáticamente en lecturas de hardware (`NTAG` mediante `filament_protocol_ndef`, `M1` mediante `filament_protocol`).

Normalmente `channel` identifica el cabezal de destino. Cuando se activa la asignación opcional de soportes RFID para un lector externo, identifica el soporte físico y se traduce al cabezal configurado antes de actualizar el estado del filamento. El modo externo predeterminado mantiene sin cambios los clientes API existentes.

## Integración con openrfid {#openrfid-integration}

OpenRFID llama a `filament_detect/set` mediante Moonraker. `[components] openrfid_transport` en `extended2.cfg`, o **Transporte Moonraker de OpenRFID** en [firmware-config](../firmware_config.md), selecciona cómo:

| Valor | Exportador | Archivos de configuración | Con `force_logins` de Moonraker |
|---|---|---|---|
| `socket` (predeterminado) | `moonraker_socket_exporter`, JSON-RPC `printer.filament_detect.set` en `/oem/printer_data/comms/moonraker.sock` | `openrfid_u1_socket.cfg`, `openrfid_u1_{vendor,generic}_socket.cfg` | Funciona; el socket no necesita inicio de sesión |
| `http` (antiguo) | `webhook_exporter`, `POST http://localhost/printer/filament_detect/set` | `openrfid_u1_http.cfg`, `openrfid_u1_{vendor,generic}_http.cfg` | Rechazado con un 401 |

Ambos envían los mismos datos. Una sección de exportador en `openrfid_user.cfg` que cambia solo algunas claves de una sección anterior necesita el nombre de sección del transporte seleccionado, por ejemplo `[moonraker_socket_exporter success_exporter]`.

Exportadores:

| Exportador | Evento | Datos | Efecto |
|---|---|---|---|
| `parse_error_exporter` | `tag_parse_error` | `{"channel": N, "info": {"CARD_UID": [...]}}` | Asignación solo de UID; captura el UID de hardware aunque no se puedan decodificar los datos de la etiqueta |
| `not_present_exporter` | `tag_not_present` | `{"channel": N}` | Sin lectura de etiqueta; termina la detección y conserva la tarjeta que ya contiene la ranura |
| `success_exporter` | `tag_read` | `{"channel": N, "info": {...}}` | Actualización completa con los datos de filamento de la etiqueta |

En el modo de lectura bajo demanda, un UID vacío cuenta como un intento sin detectar la etiqueta. Cuando se agotan los intentos, OpenRFID emite `TAG_NOT_PRESENT`.

`success_exporter` envía `MULTI_MODE` `1` cuando el procesador informa `color_mode` `gradient`, y `0` en caso contrario. El parche `05-openspool-gradient-color-mode.patch` añade `color_mode` y la lectura de `color_type` y `additional_color_hexes` al procesador OpenSpool de OpenRFID. El parche `19-snapmaker-color-mode.patch` añade `color_mode` al procesador Snapmaker: en las etiquetas Snapmaker M1, un `MULTI_MODE` de `0` da `segment` y cualquier otro valor da `gradient`. Los demás procesadores informan `0`.

## Entrada del formato OpenSpool U1 Extended {#openspool-u1-extended-format-input}

Este firmware usa una variante de OpenSpool llamada **OpenSpool U1 Extended Format**.

Datos mínimos:

```json
{
  "protocol": "openspool",
  "type": "PLA",
  "color_hex": "#FF6600"
}
```

Datos extendidos:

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

Perfil de asignación OpenSpool U1 Extended:

| Campo OpenSpool | `filament_detect/set.info` | Destino `print_task_config` | Regla |
|---|---|---|---|
| `brand` | `VENDOR` | `filament_vendor[channel]` | cadena sin cambios |
| `type` | `MAIN_TYPE` | `filament_type[channel]` | se recomiendan mayúsculas |
| `subtype` | `SUB_TYPE` | `filament_sub_type[channel]` | cadena sin cambios |
| `color_hex` | `RGB_1` | `filament_color_rgba[channel]` | normalizar a `RRGGBB`, convertir a entero; alfa se añade después |
| `alpha` | `ALPHA` | `filament_color_rgba[channel]` | entero sin cambios; combinado con `RGB_1` como `RRGGBBAA` |
| `min_temp` | `HOTEND_MIN_TEMP` | `N/A` | guardado solo en `filament_detect` |
| `max_temp` | `HOTEND_MAX_TEMP` | `N/A` | guardado solo en `filament_detect` |
| `bed_min_temp`/`bed_max_temp` | `BED_TEMP` | `N/A` | reducido a una sola temperatura de cama |
| `protocol` | `N/A` | `N/A` | solo validación del analizador |
| `version` | `N/A` | `N/A` | sin campo de punto de acceso |
| `additional_color_hexes` | `RGB_2`..`RGB_N` | `N/A` | asignado a `RGB_2`..`RGB_5`; `COLOR_NUMS` derivado del número total de colores |
| `color_type` | `MULTI_MODE` | `filament_color_multi[channel].mode` | valores de OrcaSlicer a valores de Snapmaker: `0` (degradado) pasa a `1`; `1` o ausente (predeterminado) pasa a `0` |
| `diameter` | `N/A` | `N/A` | sin campo de punto de acceso |
| `weight` | `N/A` | `N/A` | sin campo de punto de acceso |

### Ejemplo {#example}

Datos de origen OpenSpool U1 Extended:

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

Llamada 1 (transformación y escritura del puente o cliente externo):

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

Respuesta de la llamada 1:

```json
{
  "state": "success"
}
```

Llamada 2 (leer `filament_detect`):

```bash
curl -s 'http://<host>/printer/objects/query?filament_detect'
```

Respuesta de la llamada 2 (subconjunto relevante):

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

Llamada 3 (leer `print_task_config`):

```bash
curl -s 'http://<host>/printer/objects/query?print_task_config'
```

Respuesta de la llamada 3 (subconjunto relevante):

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

Seguimiento de transformación para este ejemplo:

| Origen | Valor transformado | Campo de destino |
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
| regla `OFFICIAL` | `info` no vacío | `filament_detect.info[0].OFFICIAL = true` |
| `RGB_1 + ALPHA` | `3366CC80` | `print_task_config.filament_color_rgba[0]` |
| identidad reflejada | `Generic PLA Basic` | `print_task_config.filament_vendor/type/sub_type[0]` |

## Referencias {#references}

Capas del repositorio:

- `overlays/firmware-extended/13-patch-rfid/root/home/lava/klipper/klippy/extras/filament_protocol_ndef.py`
- `overlays/firmware-extended/13-patch-rfid/patches/02-add-ndef-protocol.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/05-add-filament-detect-set-endpoint.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/09-add-card-event-time.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/11-clear-stale-spool-on-load.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/12-add-ntag-raw-tag-access.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/04-moonraker-socket-exporter.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/05-openspool-gradient-color-mode.patch`
- `overlays/firmware-extended/64-app-openrfid/root/usr/local/share/openrfid/extended/`

Código fuente de Klipper:

- `/home/lava/lava/klipper/klippy/extras/filament_detect.py`
- `/home/lava/lava/klipper/klippy/extras/filament_protocol.py`
- `/home/lava/lava/klipper/klippy/extras/print_task_config.py`
