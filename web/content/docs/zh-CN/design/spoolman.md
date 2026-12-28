---
title: "Spoolman 集成设计"
---

# Spoolman 集成设计 {#spoolman-integration-design}

# Spoolman 自定义字段 {#spoolman-custom-fields}

| 实体 | 键 | 用途 |
|--------|-----|---------|
| `spool` | `card_uids` | 与线轴关联的逗号分隔大写十六进制 NFC UID |
| `filament` | `variant` | 耗材子类型 / 变体（例如 "Silk"、"Matte"） |

两个字段均使用 Spoolman 的双重序列化字符串约定：内部值在存储前经过 JSON 编码，因此单个 UID `"AABBCCDD"` 存储为 `"\"AABBCCDD\""`。`spoollink` 在读取时解码，在写入时重新编码。

## `card_uids` 自定义字段 {#card_uids-custom-field}

NFC 标签 UID 存储在线轴实体上名为 `card_uids` 的 Spoolman 自定义字段中。

### 字段定义（首次连接测试时创建） {#field-definition-created-on-first-connection-test}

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

### 传输格式 {#wire-format}

`extra.card_uids` 值是 **JSON 编码的字符串**：客户端发送前将字符串值本身用 JSON 引号包裹，因此收到的是包含另一个 JSON 字符串的 JSON 字符串：

```
extra.card_uids = "\"AABBCCDD,11223344\""
```

解码后，内部字符串是以逗号分隔的大写十六进制 UID 列表：

```
AABBCCDD,11223344
```

### 编码规则 {#encoding-rule}

写入前，必须对逗号分隔的 UID 字符串进行 JSON 编码：

```
jsonEncode("AABBCCDD,11223344") → "\"AABBCCDD,11223344\""
```

### 解码规则 {#decoding-rule}

读取时，如果存在外层 JSON 引号则将其去除；同时处理编码和原始形式：

```
raw = "\"AABBCCDD,11223344\""
decoded = AABBCCDD,11223344
uids = ["AABBCCDD", "11223344"]
```

### `card_uids` 的 PATCH 请求体 {#patch-body-for-card_uids}

```json
{
  "extra": {
    "card_uids": "\"AABBCCDD,11223344\""
  }
}
```

---

## UID 格式 {#uid-format}

NFC 标签 UID 格式为**无分隔符的大写十六进制**：

```
AABBCCDD        (4-byte UID)
04A1B2C3D4E5F6  (7-byte UID)
```

---

## 同步逻辑（“添加到当前线轴，从其他线轴移除”） {#sync-logic-add-to-current-remove-from-others}

扫描 NFC 标签或将其分配到线轴时：

1. 通过 `GET api/v1/spool/{id}` **获取**目标线轴。
2. 如果 `extra.card_uids` 中尚无标签 UID，则将其**追加**。
3. 通过 `PATCH api/v1/spool/{id}` **写入**更新后的 UID 列表。
4. **搜索**包含相同 UID 的其他活动线轴。分页获取线轴，
   使用 `limit` 和 `offset` 每页获取 1,000 个，然后按 `card_uids` 筛选。短页表示搜索结束。重复的线轴 ID 会使结果无效。
5. 从其他每个线轴的 `card_uids` 中**移除**该 UID，并通过 `PATCH` 写回。

缓存协调使用相同的分页快照，如果某页失败则保持缓存不变。耗材管理器也会分页读取活动线轴，每个线轴 ID 只显示一次。迁移工具包含已归档线轴。

---

## `variant` 自定义字段（耗材） {#variant-custom-field-filament}

耗材变体（例如 "Silk"、"Matte"）存储在耗材实体上名为 `variant` 的 Spoolman 自定义字段中。

### 字段定义（首次连接测试时创建） {#field-definition-created-on-first-connection-test-1}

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

该值遵循与 `card_uids` 相同的 JSON 编码字符串约定：

```
extra.variant = "\"Silk\""
```

### 带变体的创建耗材请求体 {#create-filament-body-with-variant}

```json
{
  "name": "Galaxy Black Silk",
  "material": "PLA",
  "extra": {
    "variant": "\"Silk\""
  }
}
```

# Spoolman 原生标签 {#spoolman-native-tags}

Spoolman v0.27.0 新增以硬件 UID 为键的 NFC/RFID 标签（[Donkie/Spoolman#1096](https://github.com/Donkie/Spoolman/pull/1096)）。标签只能属于一个线轴或耗材，其 UID 规范化为无分隔符的大写十六进制，与 `card_uids` 使用的形式相同。

| 操作 | 请求 |
|-----------|---------|
| 查找 | `GET api/v1/spool?tag={uid}` |
| 关联 | `POST api/v1/spool/{id}/tag` 配合 `{"uid": "{uid}"}`；如果其他线轴持有该标签，则使用 `409` 配合 `spool_id` |
| 取消关联 | `DELETE api/v1/spool/{id}/tag/{uid}` |

线轴响应以 `tags: [{"uid": ...}]` 形式包含关联的标签。

## 选择存储方式 {#choosing-the-store}

SpoolLink 和耗材管理器只使用一种存储方式，由 `extended2.cfg` 的 `[spoolman]` 节中的 `tag_store` 设置，并写入 Moonraker 的 `[spoollink]` 节：

- `card_uids`（默认）- `card_uids` 自定义字段，适用于所有 Spoolman 版本。
- `native`（实验性）- 原生标签。SpoolLink 在启动时以及每次检查 `GET api/v1/info`，
  直到其报告 `0.27.0` 或更高版本；旧服务器上的卡片解析会报错，而不会回退。

## 切换和迁移 {#switching-and-migration}

固件配置中的 **Spoolman Tag Storage** 设置用于切换存储方式。它停止 Moonraker、运行 `spoollink_migrate.py --host {url} {store}`、仅在迁移成功时设置 `tag_store`，然后重新启动 Moonraker。脚本列出每个线轴（`limit=1000&offset=...&allow_archived=true`，遍历所有分页）并将每个关联移入所选存储方式。

切换到 `native` 时，对每个 `card_uids` 条目：

- 将其关联为原生标签，然后从 `card_uids` 中移除；
- 如果其他线轴已持有该标签，则从 `card_uids` 中删除而不关联
  （`409`），因为该标签是较新的关联；
- 如果相同 UID 存在于多个线轴，则将其保留在 `card_uids` 中并报告，或者
  在关联失败时也如此处理。

切换到 `card_uids` 时，对每个线轴标签：将其追加到 `card_uids`（缺少字段时创建），从其他线轴的 `card_uids` 中移除该 UID，然后取消标签关联。早于 `0.27.0` 的 Spoolman 没有标签，因此不会迁移任何内容。

**Retry Spoolman Tag Migration** 操作（固件配置的故障排查中）针对当前存储方式再次运行脚本，重试保留在原处的内容。

# `spoollink` 组件流程 {#spoollink-component-flow}

`spoollink` 是 Moonraker 组件（`moonraker/components/spoollink.py`），当 Moonraker 配置中存在 `[spoollink]` 节时加载。它在 Moonraker 事件循环中运行，直接使用内置的 `http_client`、`klippy_apis` 和 `spoolman` 组件，因此不维护自己的 WebSocket 连接。

1. 构造时，`spoollink` 调用 `server.register_remote_method("spoollink_resolve_spool", ...)`；
   Moonraker 在每次 Klippy `ready` 时将其重新注册到 Klipper，因此绑定在 Klipper 重启后仍然有效。
2. 启动时（`component_init`），`spoollink` 调用 `GET api/v1/field/spool` 和
   `GET api/v1/field/filament`，验证 `card_uids` 和 `variant` 自定义字段存在，缺失时通过 `POST api/v1/field/{entity}/{key}` 创建（`card_uids` 仅在使用[卡片 UID 存储](#choosing-the-store)时）。使用 `tag_store: native` 时，它首先检查 `GET api/v1/info` 是否支持原生标签。
3. Klipper（或 AFC）以 `channel`、`spool_id` 和/或 `card_uid` 调用 `spoollink_resolve_spool`。
   `POST /server/spoollink/assign` 直接执行相同步骤，无需 G-code。使用 `spool_id: 0` 时，它改为以 `status: "clear"` 调用 `spoollink/set` 并取消卡片关联。
4. `spoollink` 从 Spoolman 解析线轴：
   - 按 ID：`GET api/v1/spool/{id}`
   - 按卡片 UID：使用原生标签时为 `GET api/v1/spool?tag={uid}`，否则
     在客户端按 `extra.card_uids` 筛选 `GET api/v1/spool?limit=1000`
     （逗号分隔、JSON 编码的大写十六进制 UID）。
5. 如果同时提供 `spool_id` 和 `card_uid`，则先从持有相同 UID 的任何其他线轴
   中移除该 UID——一个 UID 同时只能属于一个线轴。然后，如果卡片尚未关联该线轴，`spoollink` 会将其关联：原生标签使用 `POST api/v1/spool/{id}/tag`，否则使用 `PATCH api/v1/spool/{id}` 配合 `{"extra": {"card_uids": "\"UID1,UID2\""}}`（按照 Spoolman 自定义字段 API 的要求使用 JSON 编码字符串）。
6. 成功后，`spoollink` 通过调用
   `spoollink/set` 端点（由 Klipper `[spoollink]` 路由器注册）将解析的耗材信息推送到 Klipper，该端点将信息合并到 `filament_protocol.FILAMENT_INFO_STRUCT` 并应用于 `print_task_config`。
7. 启用 SpoolLink `force_generic_vendor` 时，发送给 Klipper 的非 Snapmaker 耗材元数据
   使用 `Generic` 作为厂商并清除变体。解析后的 Spoolman 对象、线轴 ID、卡片 UID、缓存数据、活动线轴跟踪和用量报告保持不变。
8. Klipper 将元数据存储在 `print_task_config` 并通知订阅者。
   `AFC_lane.get_status()` 将 `spool_id` 提供给 Fluidd/Mainsail。
9. 启用 `clear_missing_card`（默认）时，`filament_detect` 更新如果带有
   较新的 `CARD_EVENT_TIME`、无 `CARD_UID`、无 `CARD_TYPE` 且 `OFFICIAL` 为 false，表示读取时未发现卡片。如果通道的线轴由 `spoollink` 根据卡片读取应用，且 `print_task_config` 仍持有该线轴 ID，`spoollink` 会通过 `spoollink/set` 使用空信息清除通道（在通道锁上串行执行），与原厂 Klipper 在移除耗材时的行为相同。Spoolman 中的线轴不受影响，卡片仍保持关联，因此下次读取卡片时会再次加载。对于无卡片应用的线轴（空通道上的 `SET_SPOOL_ID`）、响应但无法读取的标签（设置了 `CARD_TYPE`）、通道线轴在其他位置更改之后、通过 `/server/spoollink/assign` 直接清除之后，以及 Klipper 重启后的首次读取，均不清除任何内容，因为设置线轴的卡片只在 Moonraker 内存中跟踪。


# 测试 {#testing}

`overlays/firmware-extended/38-feature-spoollink/test/run-spoolman.sh` 对每个版本使用全新的 `ghcr.io/donkie/spoolman` 容器运行 `spoolman_test.py`（默认 `0.27.0` 和 `0.26.1`，或指定版本）。测试加载真实的 `spoollink` 组件，并使用桩替代 Moonraker 的部分组件；还针对临时 `extended2.cfg` 运行 `spoollink_migrate.py` 和固件配置命令。它涵盖两种卡片 UID 存储、双向迁移，以及旧版 Spoolman 拒绝原生标签。它需要 Docker、Python 3 和用于固件配置检查的 PyYAML。

同目录下的 `spoollink_assign_test.py` 无需 Docker，针对内存中的 Spoolman 测试 `/server/spoollink/assign` 和 `spoollink/set` 清除。
