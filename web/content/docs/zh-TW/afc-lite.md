---
title: "AFC-Lite 虛設實作"
---

# AFC-Lite 虛設實作 {#afc-lite-stub-implementation}

**實驗性功能**：此功能仍在實驗階段，可能隨時移除而不另行通知。

## 概覽 {#overview}

模擬 [ArmoredTurtle AFC-Klipper-Add-On](https://github.com/ArmoredTurtle/AFC-Klipper-Add-On/) 的精簡相容層，用於啟用 Fluidd/Mainsail 中的 AFC 介面面板。此功能僅為狀態回報虛設實作，並未實作實際 AFC 硬體控制。

## 功能目的 {#why-this-exists}

提供透過 `Fluidd/Mainsail` 介面管理 U1 擠出機的能力。

## 提供的功能 {#what-it-provides}

**狀態整合：**

- 為 Fluidd/Mainsail 介面提供相容 AFC 的狀態端點
- 將 U1 的 4 個擠出機對應至 AFC 料道（E0-E3）
- 顯示來自 `print_task_config` 的線材資訊
- Fluidd 列印開始對話框可為各工具選擇料道（Moonraker 回報
  `filament_weights` 和 `filament_colors` 中繼資料；更新前上傳的檔案須重新掃描中繼資料）

**巨集：**

- `CHANGE_TOOL` - 包裝 `AUTO_FEEDING`
- `LANE_UNLOAD` - 包裝 `AUTO_FEEDING UNLOAD=1`
- `SET_COLOR` - 包裝 `SET_PRINT_FILAMENT_CONFIG`
- `SET_MATERIAL` - 包裝 `SET_PRINT_FILAMENT_CONFIG`
- `SET_MAP` - 包裝 `SET_PRINT_EXTRUDER_MAP`

## 限制 {#limitations}

**不支援：**

- Spoolman 整合（計畫於未來版本推出）
- 線材追蹤和資料庫
- 線材耗盡料道設定
- 將單一擠出機對應至多個邏輯工具
- AFC 硬體（集線器、緩衝器、實體裝置）

**技術限制：**

- AFC.cfg 設定皆不適用於 AFC-Lite
- 不支援透過 AFC 變更 RFID 載入線材的資訊（顏色、材料等），此操作會產生錯誤
- 不支援變更重量，重量鎖定為 1000 g
- 不支援變更線材耗盡料道
- 所有線材操作使用 U1 原生 `AUTO_FEEDING`
- 僅回報狀態，沒有實際 AFC 控制

## 啟用／停用 {#enablingdisabling}

> **AFC Lite 與完整 AFC-Klipper-Add-On 無法同時
> 啟用。** 啟用完整附加元件會先關閉 AFC Lite；
> 完整附加元件啟用時，啟用 AFC Lite 的要求會被拒絕 —
> 請先停用完整附加元件。

在 Fluidd/Mainsail 設定的**整合 > 透過 Fluidd/Mainsail 使用 AFC Lite**下啟用，或手動啟用：

```bash
ln -sf /usr/local/share/firmware-config/tweaks/klipper/afc.cfg \
       /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

若要停用：

```bash
rm /oem/printer_data/config/extended/klipper/afc.cfg
/etc/init.d/S60klipper restart
```

## 範例 {#examples}

**Snapmaker Orca 同步：**

![AFC Snapmaker Orca 同步](images/afc_snpamaker_orca.gif)

**工具重新對應：**

![AFC 工具重新對應](images/afc_tools.gif)

## 另請參閱 {#see-also}

- [Spoolman 整合](spoolman.md) — 透過 SpoolLink 元件自動查找捲盤、綁定卡片 UID 和追蹤作用中捲盤
