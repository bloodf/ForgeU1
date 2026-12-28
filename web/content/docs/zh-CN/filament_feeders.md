---
title: "耗材进料器"
---

# 耗材进料器 {#filament-feeders}

选择 U1 使用的耗材进料器配置。各配置的主要区别是**预装载长度**：插入耗材时进料器向工具头推进的距离。原厂值为 950 mm，适用于 U1 的内置进料器。将进料器移得更远的配置需要更长的预装载距离，否则耗材会在到达工具头之前停止。

为支持更长路径，`klippy/extras/filament_feed.py` 中 `preload_length` 的上限从 1500 mm 提高到 2500 mm。此更改始终应用。原厂默认值 950 mm 不变，因此配置更长的值之前不会产生影响。

## 配置 {#configuration}

在 Firmware Config 网页界面的 **Snapmaker 组件 → 耗材进料器**下选择进料器配置：

| 选项 | 预装载长度 | 适用场景 |
|---|---|---|
| 默认 | 950 mm（原厂） | U1 内置进料器位置 |
| BIQU PopStation mini | 2000 mm | 安装在 [BIQU PopStation mini](#biqu-popstation-mini) 中的进料器 |

选择**默认**以外的选项会在 `extended/klipper/` 中链接一个配置文件，为 `[filament_feed left]` 和 `[filament_feed right]` 覆盖 `preload_length`，然后重启 Klipper。`printer.cfg` 不会修改。如果降级到不支持此功能的固件，链接会在下次启动时自动删除。

> **仅在安装对应硬件时选择非默认选项。**
> 对于原厂进料器位置，更长的预装载距离可能将耗材用力推入
> 工具头。

## BIQU PopStation mini {#biqu-popstation-mini}

[BIQU PopStation mini](https://neo.bttwiki.com/en/docs/more-series/pop-module/popstation-mini/) 是放在 U1 下方的耗材存储和进料站，U1 的进料器移入其抽屉中。

BIQU 设置指南要求通过 SSH 登录，执行 `touch /oem/.debug`，将 `filament_feed.py` 中的限制提高到 2500，并在 `printer.cfg` 中设置 `preload_length: 2000`。原厂固件更新会覆盖这些编辑。使用 ForgeU1 时，跳过这些步骤，改为选择 **Snapmaker 组件 → 耗材进料器 → BIQU PopStation mini**。

## 自定义预装载长度 {#custom-preload-length}

如果没有选项适合您的耗材路径，请将**耗材进料器**保持为**默认**，并通过 Fluidd/Mainsail 在 `extended/klipper/` 中创建自己的文件（参见 [Klipper 自定义包含文件](klipper_includes.md)）：

```cfg
[filament_feed left]
preload_length: 2000

[filament_feed right]
preload_length: 2000
```

接受 600 至 2500 之间的值。保存后重启 Klipper。

## 故障排查 {#troubleshooting}

**耗材在到达工具头前停止**：检查**耗材进料器**是否与硬件匹配。如果使用自定义文件，请检查它是否位于 `extended/klipper/` 且扩展名为 `.cfg`。

**Klipper 启动失败并显示 `preload_length` 错误**：该值超出 600–2500 mm 范围。
