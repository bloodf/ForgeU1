---
title: External RFID Support
---

# External RFID Support

This document defines the external RFID integration contract for ForgeU1.
For build and overlay workflow context, see [Building from Source](../development.md).

## `filament_detect` Fields

The `filament_detect` object holds per-channel filament state in `FILAMENT_INFO_STRUCT`. The same
field names are:

- returned by `GET /printer/objects/query?filament_detect` at `result.status.filament_detect.info[channel]`
- accepted by `POST /printer/filament_detect/set` in the `info` object (writable subset; unknown keys rejected)

Writable fields:

| Field | Type | Accepted values / format | Notes |
|---|---|---|---|
| `VENDOR` | `string` | Any string | |
| `MAIN_TYPE` | `string` | `PLA`, `PETG`, `ABS`, `TPU`, `PVA`, `ASA`, `PA`, `PA-CF`, `PA-GF`, `PC`, `PETG-CF`, `PLA-CF`, `PEBA`, `TPE`, `PAHT-CF`, `PA6-CF`, `PA6-GF`, `ASA-CF` | Other values accepted but not RFID-protocol-mapped |
| `SUB_TYPE` | `string` | `Basic`, `Matte`, `SnapSpeed`, `Silk`, `Support`, `HF`, `95A`, `95A HF` | Other values accepted but not RFID-protocol-mapped |
| `RGB_1` | `int` | Integer RGB value | |
| `RGB_2` | `int` | Integer RGB value | Requires `COLOR_NUMS` >= 2 on read |
| `RGB_3` | `int` | Integer RGB value | Requires `COLOR_NUMS` >= 3 on read |
| `RGB_4` | `int` | Integer RGB value | Requires `COLOR_NUMS` >= 4 on read |
| `RGB_5` | `int` | Integer RGB value | Requires `COLOR_NUMS` >= 5 on read |
| `MULTI_MODE` | `int` | `0` = segment, `1` = gradient | Multicolor display mode (Snapmaker values); reported as `filament_color_multi[channel].mode` |
| `ALPHA` | `int` | Integer 0..255 | |
| `HOTEND_MIN_TEMP` | `int` | Integer | |
| `HOTEND_MAX_TEMP` | `int` | Integer | |
| `BED_TEMP` | `int` | Integer | |
| `CARD_UID` | `list[int]` | Array of byte ints | Indicates a tag is physically present; independent of filament data |
| `CARD_TYPE` | `string` | `NTAG`, `M1` | Tag hardware type; independent of filament data |
| `SKU` | `int` | Integer | |

Read-only fields (returned by query, not accepted by `set`):

| Field | Notes |
|---|---|
| `ARGB_COLOR` | Derived: `(ALPHA << 24) \| RGB_1` |
| `OFFICIAL` | `true` when `info` contains at least one filament field other than `CARD_UID` |
| `CARD_EVENT_TIME` | `float`, `self.reactor.monotonic()` at the time this channel's record was last written, by `filament_detect/set` or a native M1/NTAG hardware read |
| `MANUFACTURER` | |
| `VERSION` | |
| `TRAY` | |
| `COLOR_NUMS` | Derived: count of `RGB_x` fields provided (minimum 1) |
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

## API Contract: `filament_detect/set`

Endpoint:

- `POST /printer/filament_detect/set`

Request shape:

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

| Field | Required | Type | Accepted values |
|---|---|---|---|
| `channel` | Yes | `int` | `0..3` |
| `info` | No | `object` | See set semantics below |
| `clear` | No | `int` or `bool` | `0` (default) or `1`. With `1` and no filament fields, also empties the slot in `print_task_config` |

Response:

- Success: `{"state": "success"}`
- Error: `{"state": "error", "message": "..."}`

### Set semantics

The endpoint has four modes determined by the filament fields present in `info`. `CARD_UID` is orthogonal — it can appear in any mode to record that a physical tag is present, even when the tag carries no filament data:

| Mode | `info` content | `OFFICIAL` | Update path |
|---|---|---|---|
| Full update | One or more filament fields (± `CARD_UID`) | `true` | `_filament_info_update` called; `print_task_config` mirrored |
| Tag present, no data | `CARD_UID` only | `false` | Direct assignment; `print_task_config` unchanged |
| No filament data | Empty (`{}`) | `false` | Direct assignment; filament fields reset to `FILAMENT_INFO_STRUCT` defaults; `print_task_config` unchanged |
| No tag read | Missing | unchanged, or `false` | While the slot holds a non-zero `CARD_UID`, only `state` is set to idle and the record is kept. Otherwise the same as an empty `info` |

`clear: 1` changes the last three modes: if the slot is official in
`print_task_config`, `_filament_info_update` is called to empty it there too.
Filament set by the user is not official and is never removed. With `clear: 1` and
no `info`, the record is cleared even when it holds a `CARD_UID`.

A reader that wants to empty a slot must send `clear: 1`:

```json
{"channel": 0, "info": {}, "clear": 1}
```

A reader that finds no tag leaves out `info`: one failed read does not remove a
card that was read before. The record is cleared when the filament is removed,
with `FILAMENT_DT_CLEAR`, or by a call with an empty `info` or `clear: 1`.

`CARD_UID` and `CARD_TYPE` are both popped before `has_params` is computed, so they never contribute to `OFFICIAL`. `CARD_TYPE` is populated automatically on hardware reads (`NTAG` via `filament_protocol_ndef`, `M1` via `filament_protocol`).

The `channel` normally identifies the destination toolhead. When the optional
RFID holder mapping is enabled for an external reader, it instead identifies
the physical holder and is translated to the configured toolhead before the
filament state is updated. The default external mode keeps existing API clients
unchanged.

## openrfid Integration

OpenRFID calls `filament_detect/set` through Moonraker. `[components]
openrfid_transport` in `extended2.cfg`, or **OpenRFID Moonraker Transport** in
[firmware-config](../firmware_config.md), selects how:

| Value | Exporter | Config files | With Moonraker's `force_logins` |
|---|---|---|---|
| `socket` (default) | `moonraker_socket_exporter`, JSON-RPC `printer.filament_detect.set` on `/oem/printer_data/comms/moonraker.sock` | `openrfid_u1_socket.cfg`, `openrfid_u1_{vendor,generic}_socket.cfg` | Works, the socket needs no login |
| `http` (legacy) | `webhook_exporter`, `POST http://localhost/printer/filament_detect/set` | `openrfid_u1_http.cfg`, `openrfid_u1_{vendor,generic}_http.cfg` | Rejected with a 401 |

Both send the same data. An exporter section in `openrfid_user.cfg` that changes
only some keys of a section above needs the section name of the selected transport,
for example `[moonraker_socket_exporter success_exporter]`.

Exporters:

| Exporter | Event | Payload | Effect |
|---|---|---|---|
| `parse_error_exporter` | `tag_parse_error` | `{"channel": N, "info": {"CARD_UID": [...]}}` | UID-only set; captures the hardware UID even when the tag payload cannot be decoded |
| `not_present_exporter` | `tag_not_present` | `{"channel": N}` | No tag read; ends the detection, and keeps the card the slot already holds |
| `success_exporter` | `tag_read` | `{"channel": N, "info": {...}}` | Full update with the filament data of the tag |

In request-driven mode, an empty UID counts as a failed attempt to find a tag. OpenRFID emits `TAG_NOT_PRESENT` when no attempts remain.

`success_exporter` sends `MULTI_MODE` `1` when the processor reports
`color_mode` `gradient`, and `0` otherwise. Patch `05-openspool-gradient-color-mode.patch`
adds `color_mode` and the reading of `color_type` and `additional_color_hexes` to
OpenRFID's OpenSpool processor. Patch `19-snapmaker-color-mode.patch` adds
`color_mode` to the Snapmaker processor: on Snapmaker M1 tags, a `MULTI_MODE` of `0`
gives `segment` and any other value gives `gradient`. The other processors report `0`.

## OpenSpool U1 Extended Format Input

This firmware uses an OpenSpool variant named **OpenSpool U1 Extended Format**.

Minimum payload:

```json
{
  "protocol": "openspool",
  "type": "PLA",
  "color_hex": "#FF6600"
}
```

Extended payload:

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

OpenSpool U1 Extended mapping profile:

| OpenSpool field | `filament_detect/set.info` | `print_task_config` target | Rule |
|---|---|---|---|
| `brand` | `VENDOR` | `filament_vendor[channel]` | string passthrough |
| `type` | `MAIN_TYPE` | `filament_type[channel]` | recommended uppercase |
| `subtype` | `SUB_TYPE` | `filament_sub_type[channel]` | string passthrough |
| `color_hex` | `RGB_1` | `filament_color_rgba[channel]` | normalize to `RRGGBB`, convert to int; alpha appended later |
| `alpha` | `ALPHA` | `filament_color_rgba[channel]` | int passthrough; combined with `RGB_1` as `RRGGBBAA` |
| `min_temp` | `HOTEND_MIN_TEMP` | `N/A` | stored in `filament_detect` only |
| `max_temp` | `HOTEND_MAX_TEMP` | `N/A` | stored in `filament_detect` only |
| `bed_min_temp`/`bed_max_temp` | `BED_TEMP` | `N/A` | collapsed to single bed temp |
| `protocol` | `N/A` | `N/A` | parser validation only |
| `version` | `N/A` | `N/A` | no endpoint field |
| `additional_color_hexes` | `RGB_2`..`RGB_N` | `N/A` | mapped to `RGB_2`..`RGB_5`; `COLOR_NUMS` derived from total color count |
| `color_type` | `MULTI_MODE` | `filament_color_multi[channel].mode` | OrcaSlicer values to Snapmaker values: `0` (gradient) becomes `1`; `1` or missing (default) becomes `0` |
| `diameter` | `N/A` | `N/A` | no endpoint field |
| `weight` | `N/A` | `N/A` | no endpoint field |

### Example

Source OpenSpool U1 Extended payload:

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

Call 1 (external bridge/client transformation and write):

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

Call 1 response:

```json
{
  "state": "success"
}
```

Call 2 (read `filament_detect`):

```bash
curl -s 'http://<host>/printer/objects/query?filament_detect'
```

Call 2 response (relevant subset):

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

Call 3 (read `print_task_config`):

```bash
curl -s 'http://<host>/printer/objects/query?print_task_config'
```

Call 3 response (relevant subset):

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

Transformation trace for this example:

| Source | Transformed value | Target field |
|---|---|---|
| `brand = "Generic"` | `VENDOR = "Generic"` | `filament_detect.info[0].VENDOR` |
| `type = "PLA"` | `MAIN_TYPE = "PLA"` | `filament_detect.info[0].MAIN_TYPE` |
| `subtype = "Basic"` | `SUB_TYPE = "Basic"` | `filament_detect.info[0].SUB_TYPE` |
| `color_hex = "#3366CC"` | `RGB_1 = 3368652` | `filament_detect.info[0].RGB_1 = 3368652` |
| `alpha = 128` | `ALPHA = 128` | `filament_detect.info[0].ALPHA = 128` |
| derived | `ARGB_COLOR = (0x80 << 24) \| 0x3366CC` | `filament_detect.info[0].ARGB_COLOR = 2150852300` |
| `min_temp = 205` | `HOTEND_MIN_TEMP = 205` | `filament_detect.info[0].HOTEND_MIN_TEMP` |
| `max_temp = 225` | `HOTEND_MAX_TEMP = 225` | `filament_detect.info[0].HOTEND_MAX_TEMP` |
| `bed_min_temp = 55`, `bed_max_temp = 60` | `BED_TEMP = 55` | `filament_detect.info[0].BED_TEMP` |
| `OFFICIAL` rule | non-empty `info` | `filament_detect.info[0].OFFICIAL = true` |
| `RGB_1 + ALPHA` | `3366CC80` | `print_task_config.filament_color_rgba[0]` |
| mirrored identity | `Generic PLA Basic` | `print_task_config.filament_vendor/type/sub_type[0]` |

## References

Repository overlays:

- `overlays/firmware-extended/13-patch-rfid/root/home/lava/klipper/klippy/extras/filament_protocol_ndef.py`
- `overlays/firmware-extended/13-patch-rfid/patches/02-add-ndef-protocol.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/05-add-filament-detect-set-endpoint.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/09-add-card-event-time.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/11-clear-stale-spool-on-load.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/12-add-ntag-raw-tag-access.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/04-moonraker-socket-exporter.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/05-openspool-gradient-color-mode.patch`
- `overlays/firmware-extended/64-app-openrfid/root/usr/local/share/openrfid/extended/`

Klipper source code:

- `/home/lava/lava/klipper/klippy/extras/filament_detect.py`
- `/home/lava/lava/klipper/klippy/extras/filament_protocol.py`
- `/home/lava/lava/klipper/klippy/extras/print_task_config.py`
