---
title: "Klipper 和 Moonraker 自訂包含檔"
---

# Klipper 和 Moonraker 自訂包含檔 {#klipper-and-moonraker-custom-includes}


透過 Fluidd/Mainsail 網頁介面新增自訂 Klipper 和 Moonraker 設定檔。

設定檔會自動從下列位置包含：
- Klipper：`extended/klipper/*.cfg`
- Moonraker：`extended/moonraker/*.cfg`

## 使用方式 {#usage}

1. 開啟 Fluidd 或 Mainsail（`http://<printer-ip>`）
2. 前往**設定**分頁
3. 前往 **extended/klipper/** 或 **extended/moonraker/** 資料夾
4. 建立包含自訂設定的 `.cfg` 檔案
5. 變更後重新啟動對應服務

### 範例：自訂 Klipper 巨集 {#example-custom-klipper-macro}

建立 `extended/klipper/custom-macros.cfg`：

```cfg
[gcode_macro CUSTOM_MACRO]
gcode:
    G28
    G1 Z10 F600
```

攝影機設定範例請參閱[攝影機支援](camera_support.md#configuration)。

## 重要注意事項 {#important-notes}

- `extended/klipper/` 和 `extended/moonraker/` 中所有 `.cfg` 檔案都會自動包含
- 設定檔在重新開機後保留
- 請勿修改或移除 `00_keep.cfg` 佔位檔案
- 無效設定會導致 Klipper/Moonraker 無法啟動
- 列印前請仔細測試變更

## 設定復原 {#configuration-recovery}

若無效設定導致 Moonraker 故障（印表機無法連線至 WiFi），請參閱[韌體設定 - 復原與重設](firmware_config.md#recovery--reset)取得復原說明。

## 另請參閱 {#see-also}

- [Klipper 列印掛鉤](klipper_hooks.md) - 在自訂包含檔中回應 `PRINT_START`、`PRINT_END` 和 `CANCEL_PRINT` 事件
