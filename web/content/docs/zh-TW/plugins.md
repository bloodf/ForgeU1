---
title: "配套外掛與工具"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# 配套外掛與工具 {#companion-plugins-and-tools}

這些開源外掛與硬體工具專為搭配 **ForgeU1** 和 Snapmaker U1 而設計。

## OrcaSlicer 外掛 {#orcaslicer-plugins}

| 專案 | 用途 | 如何搭配 ForgeU1 |
| --- | --- | --- |
| [U1 Control (`u1control`)](https://github.com/bloodf/u1control) | OrcaSlicer 2.5+ 列印設定外掛，具備工具頭對應、即時攝影機、RFID 耗材設定檔、Spoolman 同步、檔案管理及韌體設定 | 讀取 `GET /firmware-config/api/capabilities` 並使用 [Wave 7 API](u1_apis.md)（`X-Api-Key`、Bearer、Cookie 或 `?token=` 驗證） |
| [Spooler](https://github.com/bloodf/spooler) | OrcaSlicer 的 Spoolman 庫存工具，可自動同步耗材設定檔與即時印表機插槽 | 與 [SpoolLink](spoolman.md) 搭配使用，使切片預設值符合已載入的料捲 |
| [Orca Print Calculator](https://github.com/bloodf/orca_print_calculator) | 使用 Spoolman 耗材成本、電力、人工、費用、批次定價與報價計算每個列印板的價格 | 從 ForgeU1 使用的同一個 Spoolman 執行個體讀取耗材成本資料 |
| [Embedder](https://github.com/bloodf/embedder) | 為 OrcaSlicer 2.5+ 建立磁鐵和 NFC 凹槽，並自動暫停列印 | 搭配 Klipper `PAUSE`/`RESUME` 和 ForgeU1 逐件列印安全暫停使用 |
| [Orca Organizer](https://github.com/bloodf/orca_organizer) | 根據實際零件幾何形狀排列列印板，使凹形物件相互契合 | 純切片軟體端的配置工具，相容於 ForgeU1 列印工作 |

## 配套硬體與桌面工具 {#companion-hardware-and-desktop-tools}

| 專案 | 用途 | 如何搭配 ForgeU1 |
| --- | --- | --- |
| [Spoolancer](https://github.com/bloodf/spoolancer) | 開源 ESP32-S3 耗材磅秤，具備 NFC、本機網頁庫存、選用 Spoolman 和可列印 CAD | 搭配 ForgeU1 [OpenRFID](design/rfid.md#enabling-openrfid) 和 [Spoolman](spoolman.md) 追蹤剩餘料捲重量與標籤 |
| [PeekForge](https://github.com/bloodf/peekforge) | 適用於 3D 列印／CAD 檔案（STL、多色 3MF、STEP、IGES、GLB、OBJ）和 Markdown 的 macOS 快速查看擴充功能 | 在 macOS 上本機預覽匯出的 U1 列印板和儲存庫指南 |

## 搭配 ForgeU1 使用 U1 Control {#using-u1-control-with-forgeu1}

1. 在 OrcaSlicer 2.5+ 中安裝 [U1 Control](https://github.com/bloodf/u1control)。
2. 將其指向您的印表機位址（`http://<printer-ip>`）。
3. 若[韌體設定](firmware_config.md)中啟用**需要登入**（`force_logins: true`），請提供 Moonraker API 金鑰（`X-Api-Key`）或登入，讓 `/firmware-config/`、`/screen/` 和 `/webcam*/` 的 nginx 驗證檢查通過。
4. `u1control` 呼叫 `GET /firmware-config/api/capabilities` 以偵測 `brand: "ForgeU1"`、使用中的層版本、攝影機、螢幕介面、僅檢視模式和可用端點。

完整端點參考請參閱 [ForgeU1 API 與契約](u1_apis.md)。
