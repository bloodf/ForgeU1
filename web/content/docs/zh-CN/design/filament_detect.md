---
title: "外部 RFID 支持"
---

# 外部 RFID 支持 {#external-rfid-support}

本文档定义 ForgeU1 的外部 RFID 集成契约。有关构建和叠加层工作流的背景，请参阅[从源码构建](../development.md)。

## `filament_detect` 字段 {#filament_detect-fields}

`filament_detect` 对象在 `FILAMENT_INFO_STRUCT` 中保存各通道的耗材状态。相同的字段名称：

- 由 `result.status.filament_detect.info[channel]` 处的 `GET /printer/objects/query?filament_detect` 返回
- 由 `POST /printer/filament_detect/set` 在 `info` 对象中接受（可写子集；拒绝未知键）

可写字段：

| 字段 | 类型 | 接受的值 / 格式 | 备注 |
|---|---|---|---|
| `VENDOR` | `string` | 任意字符串 | |
| `MAIN_TYPE` | `string` | `PLA`、`PETG`、`ABS`、`TPU`、`PVA`、`ASA`、`PA`、`PA-CF`、`PA-GF`、`PC`、`PETG-CF`、`PLA-CF`、`PEBA`、`TPE`、`PAHT-CF`、`PA6-CF`、`PA6-GF`、`ASA-CF` | 接受其他值，但不映射到 RFID 协议 |
| `SUB_TYPE` | `string` | `Basic`、`Matte`、`SnapSpeed`、`Silk`、`Support`、`HF`、`95A`、`95A HF` | 接受其他值，但不映射到 RFID 协议 |
| `RGB_1` | `int` | 整数 RGB 值 | |
| `RGB_2` | `int` | 整数 RGB 值 | 读取时要求 `COLOR_NUMS` >= 2 |
| `RGB_3` | `int` | 整数 RGB 值 | 读取时要求 `COLOR_NUMS` >= 3 |
| `RGB_4` | `int` | 整数 RGB 值 | 读取时要求 `COLOR_NUMS` >= 4 |
| `RGB_5` | `int` | 整数 RGB 值 | 读取时要求 `COLOR_NUMS` >= 5 |
| `MULTI_MODE` | `int` | `0` = 分段，`1` = 渐变 | 多色显示模式（Snapmaker 值）；报告为 `filament_color_multi[channel].mode` |
| `ALPHA` | `int` | 整数 0..255 | |
| `HOTEND_MIN_TEMP` | `int` | 整数 | |
| `HOTEND_MAX_TEMP` | `int` | 整数 | |
| `BED_TEMP` | `int` | 整数 | |
| `CARD_UID` | `list[int]` | 字节整数数组 | 表示实体标签存在；独立于耗材数据 |
| `CARD_TYPE` | `string` | `NTAG`、`M1` | 标签硬件类型；独立于耗材数据 |
| `SKU` | `int` | 整数 | |

只读字段（由查询返回，`set` 不接受）：

| 字段 | 备注 |
|---|---|
| `ARGB_COLOR` | 派生：`(ALPHA << 24) \| RGB_1` |
| `OFFICIAL` | 当 `info` 包含至少一个 `CARD_UID` 以外的耗材字段时为 `true` |
| `CARD_EVENT_TIME` | 上次由 `filament_detect/set` 或原生 M1/NTAG 硬件读取写入此通道记录时的 `float`、`self.reactor.monotonic()` |
| `MANUFACTURER` | |
| `VERSION` | |
| `TRAY` | |
| `COLOR_NUMS` | 派生：提供的 `RGB_x` 字段数量（至少为 1） |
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

## API 契约：`filament_detect/set` {#api-contract-filament_detectset}

端点：

- `POST /printer/filament_detect/set`

请求结构：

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

| 字段 | 必需 | 类型 | 接受的值 |
|---|---|---|---|
| `channel` | 是 | `int` | `0..3` |
| `info` | 否 | `object` | 参见下方设置语义 |
| `clear` | 否 | `int` 或 `bool` | `0`（默认）或 `1`。使用 `1` 且没有耗材字段时，还会清空 `print_task_config` 中的槽位 |

响应：

- 成功：`{"state": "success"}`
- 错误：`{"state": "error", "message": "..."}`

### 设置语义 {#set-semantics}

端点有四种模式，由 `info` 中存在的耗材字段决定。`CARD_UID` 独立于这些模式，可以在任意模式中出现，记录实体标签存在，即使标签不含耗材数据：

| 模式 | `info` 内容 | `OFFICIAL` | 更新路径 |
|---|---|---|---|
| 完整更新 | 一个或多个耗材字段（可含 `CARD_UID`） | `true` | 调用 `_filament_info_update`；镜像 `print_task_config` |
| 标签存在，无数据 | 仅 `CARD_UID` | `false` | 直接赋值；`print_task_config` 不变 |
| 无耗材数据 | 空（`{}`） | `false` | 直接赋值；耗材字段重置为 `FILAMENT_INFO_STRUCT` 默认值；`print_task_config` 不变 |
| 未读取到标签 | 缺失 | 不变，或 `false` | 槽位持有非零 `CARD_UID` 时，仅将 `state` 设为空闲并保留记录。否则与空 `info` 相同 |

`clear: 1` 改变后三种模式：如果槽位在 `print_task_config` 中为官方状态，则调用 `_filament_info_update` 将其也清空。用户设置的耗材不是官方状态，永远不会被删除。使用 `clear: 1` 且没有 `info` 时，即使记录持有 `CARD_UID` 也会被清除。

希望清空槽位的读取器必须发送 `clear: 1`：

```json
{"channel": 0, "info": {}, "clear": 1}
```

未发现标签的读取器省略 `info`：一次读取失败不会删除之前读取的卡片。移除耗材时、使用 `FILAMENT_DT_CLEAR` 时，或使用空 `info` 或 `clear: 1` 调用时，记录会被清除。

`CARD_UID` 和 `CARD_TYPE` 均在计算 `has_params` 前被移除，因此不会计入 `OFFICIAL`。硬件读取时自动填充 `CARD_TYPE`（通过 `filament_protocol_ndef` 获取 `NTAG`，通过 `filament_protocol` 获取 `M1`）。

`channel` 通常标识目标工具头。为外部读取器启用可选 RFID 料架映射时，它改为标识实体料架，并在更新耗材状态前转换为配置的工具头。默认外部模式保持现有 API 客户端行为不变。

## openrfid 集成 {#openrfid-integration}

OpenRFID 通过 Moonraker 调用 `filament_detect/set`。`extended2.cfg` 中的 `[components] openrfid_transport` 或[固件配置](../firmware_config.md)中的 **OpenRFID Moonraker Transport** 选择调用方式：

| 值 | 导出器 | 配置文件 | 使用 Moonraker 的 `force_logins` 时 |
|---|---|---|---|
| `socket`（默认） | `moonraker_socket_exporter`，`/oem/printer_data/comms/moonraker.sock` 上的 JSON-RPC `printer.filament_detect.set` | `openrfid_u1_socket.cfg`、`openrfid_u1_{vendor,generic}_socket.cfg` | 可用，socket 无需登录 |
| `http`（旧版） | `webhook_exporter`、`POST http://localhost/printer/filament_detect/set` | `openrfid_u1_http.cfg`、`openrfid_u1_{vendor,generic}_http.cfg` | 以 401 拒绝 |

两者发送相同数据。`openrfid_user.cfg` 中只更改上述某个节部分键的导出器节需要使用所选传输方式的节名称，例如 `[moonraker_socket_exporter success_exporter]`。

导出器：

| 导出器 | 事件 | 负载 | 效果 |
|---|---|---|---|
| `parse_error_exporter` | `tag_parse_error` | `{"channel": N, "info": {"CARD_UID": [...]}}` | 仅设置 UID；即使无法解码标签负载也能获取硬件 UID |
| `not_present_exporter` | `tag_not_present` | `{"channel": N}` | 未读取到标签；结束检测并保留槽位已有的卡片 |
| `success_exporter` | `tag_read` | `{"channel": N, "info": {...}}` | 使用标签耗材数据进行完整更新 |

在按请求读取模式下，UID 为空与未检测到标签一样，都会消耗一次读取机会。次数用尽时，OpenRFID 会发出 `TAG_NOT_PRESENT` 事件。

处理器报告 `color_mode` `gradient` 时，`success_exporter` 发送 `MULTI_MODE` `1`，否则发送 `0`。补丁 `05-openspool-gradient-color-mode.patch` 为 OpenRFID 的 OpenSpool 处理器添加 `color_mode` 以及对 `color_type` 和 `additional_color_hexes` 的读取。补丁 `19-snapmaker-color-mode.patch` 为 Snapmaker 处理器添加 `color_mode`：Snapmaker M1 标签的 `MULTI_MODE` 为 `0` 时得到 `segment`，为其他任何值时得到 `gradient`。其他处理器报告 `0`。

## OpenSpool U1 扩展格式输入 {#openspool-u1-extended-format-input}

此固件使用名为 **OpenSpool U1 Extended Format** 的 OpenSpool 变体。

最小负载：

```json
{
  "protocol": "openspool",
  "type": "PLA",
  "color_hex": "#FF6600"
}
```

扩展负载：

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

OpenSpool U1 扩展映射配置：

| OpenSpool 字段 | `filament_detect/set.info` | `print_task_config` 目标 | 规则 |
|---|---|---|---|
| `brand` | `VENDOR` | `filament_vendor[channel]` | 字符串直接传递 |
| `type` | `MAIN_TYPE` | `filament_type[channel]` | 建议使用大写 |
| `subtype` | `SUB_TYPE` | `filament_sub_type[channel]` | 字符串直接传递 |
| `color_hex` | `RGB_1` | `filament_color_rgba[channel]` | 规范化为 `RRGGBB`，转换为整数；稍后附加透明度 |
| `alpha` | `ALPHA` | `filament_color_rgba[channel]` | 整数直接传递；与 `RGB_1` 合并为 `RRGGBBAA` |
| `min_temp` | `HOTEND_MIN_TEMP` | `N/A` | 仅存储在 `filament_detect` 中 |
| `max_temp` | `HOTEND_MAX_TEMP` | `N/A` | 仅存储在 `filament_detect` 中 |
| `bed_min_temp`/`bed_max_temp` | `BED_TEMP` | `N/A` | 合并为单一热床温度 |
| `protocol` | `N/A` | `N/A` | 仅供解析器验证 |
| `version` | `N/A` | `N/A` | 无端点字段 |
| `additional_color_hexes` | `RGB_2`..`RGB_N` | `N/A` | 映射到 `RGB_2`..`RGB_5`；`COLOR_NUMS` 由颜色总数派生 |
| `color_type` | `MULTI_MODE` | `filament_color_multi[channel].mode` | OrcaSlicer 值转为 Snapmaker 值：`0`（渐变）变为 `1`；`1` 或缺失（默认）变为 `0` |
| `diameter` | `N/A` | `N/A` | 无端点字段 |
| `weight` | `N/A` | `N/A` | 无端点字段 |

### 示例 {#example}

源 OpenSpool U1 扩展负载：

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

调用 1（外部桥接器或客户端转换并写入）：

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

调用 1 响应：

```json
{
  "state": "success"
}
```

调用 2（读取 `filament_detect`）：

```bash
curl -s 'http://<host>/printer/objects/query?filament_detect'
```

调用 2 响应（相关子集）：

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

调用 3（读取 `print_task_config`）：

```bash
curl -s 'http://<host>/printer/objects/query?print_task_config'
```

调用 3 响应（相关子集）：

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

此示例的转换过程：

| 来源 | 转换后的值 | 目标字段 |
|---|---|---|
| `brand = "Generic"` | `VENDOR = "Generic"` | `filament_detect.info[0].VENDOR` |
| `type = "PLA"` | `MAIN_TYPE = "PLA"` | `filament_detect.info[0].MAIN_TYPE` |
| `subtype = "Basic"` | `SUB_TYPE = "Basic"` | `filament_detect.info[0].SUB_TYPE` |
| `color_hex = "#3366CC"` | `RGB_1 = 3368652` | `filament_detect.info[0].RGB_1 = 3368652` |
| `alpha = 128` | `ALPHA = 128` | `filament_detect.info[0].ALPHA = 128` |
| 派生 | `ARGB_COLOR = (0x80 << 24) \| 0x3366CC` | `filament_detect.info[0].ARGB_COLOR = 2150852300` |
| `min_temp = 205` | `HOTEND_MIN_TEMP = 205` | `filament_detect.info[0].HOTEND_MIN_TEMP` |
| `max_temp = 225` | `HOTEND_MAX_TEMP = 225` | `filament_detect.info[0].HOTEND_MAX_TEMP` |
| `bed_min_temp = 55`, `bed_max_temp = 60` | `BED_TEMP = 55` | `filament_detect.info[0].BED_TEMP` |
| `OFFICIAL` 规则 | 非空 `info` | `filament_detect.info[0].OFFICIAL = true` |
| `RGB_1 + ALPHA` | `3366CC80` | `print_task_config.filament_color_rgba[0]` |
| 镜像身份 | `Generic PLA Basic` | `print_task_config.filament_vendor/type/sub_type[0]` |

## 参考 {#references}

仓库叠加层：

- `overlays/firmware-extended/13-patch-rfid/root/home/lava/klipper/klippy/extras/filament_protocol_ndef.py`
- `overlays/firmware-extended/13-patch-rfid/patches/02-add-ndef-protocol.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/05-add-filament-detect-set-endpoint.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/09-add-card-event-time.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/11-clear-stale-spool-on-load.patch`
- `overlays/firmware-extended/13-patch-rfid/patches/12-add-ntag-raw-tag-access.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/04-moonraker-socket-exporter.patch`
- `overlays/firmware-extended/64-app-openrfid/patches/05-openspool-gradient-color-mode.patch`
- `overlays/firmware-extended/64-app-openrfid/root/usr/local/share/openrfid/extended/`

Klipper 源码：

- `/home/lava/lava/klipper/klippy/extras/filament_detect.py`
- `/home/lava/lava/klipper/klippy/extras/filament_protocol.py`
- `/home/lava/lava/klipper/klippy/extras/print_task_config.py`
