---
title: "耗材送料器"
---

# 耗材送料器 {#filament-feeders}

選擇 U1 使用的線材送料器配置。配置之間的主要差異是**預載長度**：插入線材時，送料器朝工具頭推送線材的距離。原廠值為 950 mm，適用於 U1 內建送料器。送料器距離工具頭更遠的配置需要較長的預載長度，否則線材會在抵達工具頭前停止。

為支援較長路徑，`klippy/extras/filament_feed.py` 中的 `preload_length` 上限從 1500 mm 提高至 2500 mm。此變更一律套用。原廠預設值 950 mm 不變，因此設定較長數值前不會產生影響。

## 設定 {#configuration}

在韌體設定網頁介面的 **Snapmaker 元件 → 線材送料器**下選擇送料器配置：

| 選項 | 預載長度 | 適用對象 |
|---|---|---|
| 預設 | 950 mm（原廠） | U1 內建送料器位置 |
| BIQU PopStation mini | 2000 mm | 安裝於 [BIQU PopStation mini](#biqu-popstation-mini) 的送料器 |

選擇**預設**以外的選項，會將設定檔連結至 `extended/klipper/`，覆寫 `[filament_feed left]` 和 `[filament_feed right]` 的 `preload_length`，然後重新啟動 Klipper。不會修改 `printer.cfg`。若降級至沒有此功能的韌體，下次開機時會自動移除連結。

> **只有安裝對應硬體時才選擇非預設選項。**
> 使用原廠送料器位置時，較長的預載可能將線材用力推入
> 工具頭。

## BIQU PopStation mini {#biqu-popstation-mini}

[BIQU PopStation mini](https://neo.bttwiki.com/en/docs/more-series/pop-module/popstation-mini/) 是放置在 U1 下方的線材儲存與送料站，U1 的送料器會移至該站的抽屜內。

BIQU 的設定指南要求透過 SSH 登入、`touch /oem/.debug`、將 `filament_feed.py` 中的上限提高至 2500，並在 `printer.cfg` 中設定 `preload_length: 2000`。原廠韌體更新會覆寫這些編輯。使用 ForgeU1 時可略過所有步驟，改為選擇 **Snapmaker 元件 → 線材送料器 → BIQU PopStation mini**。

## 自訂預載長度 {#custom-preload-length}

如果沒有任何選項符合線材路徑，請將**線材送料器**保持為**預設**，並透過 Fluidd/Mainsail 在 `extended/klipper/` 中建立自己的檔案（參閱 [Klipper 自訂包含檔](klipper_includes.md)）：

```cfg
[filament_feed left]
preload_length: 2000

[filament_feed right]
preload_length: 2000
```

接受 600 至 2500 之間的值。儲存後重新啟動 Klipper。

## 疑難排解 {#troubleshooting}

**線材在到達工具頭前停止：** 檢查**線材送料器**是否符合硬體。若使用自訂檔案，請檢查它是否位於 `extended/klipper/` 且副檔名為 `.cfg`。

**Klipper 啟動失敗並出現 `preload_length` 錯誤：** 數值超出 600–2500 mm 範圍。
