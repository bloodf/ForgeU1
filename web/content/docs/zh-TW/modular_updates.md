---
title: "分離式模組化韌體更新"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# 分離式模組化韌體更新 {#split-modular-firmware-updates}

ForgeU1 將更新分為三層。刷寫基礎 `.bin` 後，您可以從 [ForgeU1 發行版](https://github.com/bloodf/ForgeU1/releases)分別更新延伸功能和隨附應用程式。

## 分層 {#layers}

| 層 | 發行成品 | 典型大小 | 更新時機 |
|---|---|---|---|
| 基礎 `.bin` | `U1_<profile>_<version>_upgrade.bin` | 約 260 MB | 原廠 Snapmaker 作業系統版本提升、核心／模組更新、MCU 刷寫，或早期開機／復原指令碼變更 |
| 延伸層 | `U1_layer_<profile>_<version>.tar.gz` | 約 8–15 MB | 韌體設定介面／後端、SpoolLink、耗材管理員、OpenRFID 設定、Fluidd/Mainsail、nginx 片段、掛鉤，以及修補過的 Klipper/Moonraker Python 檔案 |
| 獨立應用程式 | `U1_apps_manifest_<version>.json` + `extended-pkg` | 各 2–25 MB | `helixscreen`、`octoeverywhere`、`tailscale`、`multiace`、`syncthing` (`v2.2.0`) |

清單只能更新已安裝的基礎韌體中定義的應用程式。[Syncthing](syncthing.md) 需要 ForgeU1 Base `v1.1.0` 以上版本，MultiACE 需要 `extended-multiace` 設定檔。

核心開機、SSH（`S50dropbear`）、`S49extended-config`、`S49modular-layer`、`extended-module`、`fake-service`、`limits-helper.sh` 和復原指令碼一律保留在唯讀 SquashFS 基礎映像中，無法被模組化層覆寫。

## 運作方式 {#how-it-works}

1. 在韌體設定（**概覽**或**更新與備份**）中按一下**檢查模組化更新**（使用 `[components] fork_upgrade`，預設為 `auto`）。
   - 若發行版包含 `U1_apps_manifest_<version>.json`，`extended-module` 會驗證其儲存庫 URL 前綴、位元組大小和 SHA256 摘要，依基礎套件定義驗證每個項目的 HTTPS 主機名稱，並將純資料覆寫寫入 `/oem/modules/extended-pkg/<name>.override`。
   - 若發行版包含符合 `/etc/BUILD_PROFILE` 且版本較新的 `U1_layer_<profile>_<version>.tar.gz`，`extended-module` 會寫入 `/run/modular-upgrade/pending-layer.json`。
2. 按一下**安裝模組化延伸層**，下載並驗證大小和 SHA256、安全解壓縮至 `/oem/modules/extended/layer-<version>`、驗證 `manifest.json`（`profile` 和 `base_version`）、以原子方式更新 `active`/`previous` 符號連結，然後重新開機。
3. 開機時，`S49modular-layer` 會在 `S49extended-config` 之後及 `S49nginx_conf`、`S50dropbear`、`S60klipper`、`S61moonraker` 和 `S90lmd` 之前執行 `extended-module boot-activate`。
   - 唯讀繫結掛載會取代 `bind_dirs` 和 `bind_files`，但 `etc/nginx/fluidd.d` 除外：它會先嘗試由可寫入 tmpfs 支援的 `overlayfs`（讓 `bespok3d-pkg` 可放置 `web-location` 符號連結），若 `overlayfs` 無法使用則退回唯讀繫結掛載。
   - `overlay_dirs`（`klippy`、`moonraker`、`origin_printer_data/config`）會先嘗試由可寫入 tmpfs 支援的 `overlayfs`，再嘗試唯讀 `overlayfs`；若 `overlayfs` 無法使用則退回逐檔唯讀繫結掛載。
4. `S99modular-confirm` 在背景輪詢（30 次嘗試、間隔 3 秒、共約 90 秒），當 Moonraker 在 `http://127.0.0.1:7125/server/info` 回應 HTTP `200` 或 `401`、韌體設定在 `http://127.0.0.1:9091/api/enabled` 回應 HTTP `200`（當 `[web] firmware_config` 為 `true` 且 `/oem/printer_data/.fluidd` 存在時），以及 Klipper（`klippy.py`）正在執行後，執行 `extended-module confirm-boot`。它不要求 Klipper `ready`，也不檢查 `S50nginx` 或 `S90lmd`；若這些檢查通過但其他服務失敗，請手動使用**回復模組化延伸層**或 `extended-module rollback`。

## 安全與復原 {#safety-and-recovery}

- **基礎版本鎖定：** 延伸層要求 `/etc/BASE_VERSION` 完全相符。若刷寫基礎版本不同的較新完整 `.bin`，`boot-activate` 會停用過時延伸層，並以基礎映像正常啟動。
- **開機循環保護：** 若連續兩次開機未達到 `confirm-boot`，`S49modular-layer` 會自動將 `active` 回復至 `previous`（若不存在 `previous`，則停用延伸層以啟動基礎映像）。
- **手動回復：** 在韌體設定中按一下**回復模組化延伸層**，或透過 SSH 執行 `extended-module rollback`。
- **USB 復原：** `extended-recover.txt` 會清除 `active`、`.boot-pending` 和 `/oem/modules/extended-pkg/*.override`。`full-recover.txt` 會完全移除 `/oem/modules`。
- **覆寫安全性：** `extended-pkg` 絕不對 `.override` 檔案執行 `source`；它僅解析 `PKG_VERSION`、`PKG_URL`（`https://`）、`PKG_SHA256`（64 位十六進位）和 `PKG_STRIP_COMPONENTS`（`0` 或 `1`）。

## 在本機建置模組化成品 {#building-modular-artifacts-locally}

```bash
BUILD_MODULAR_LAYER=1 ./dev.sh make build PROFILE=extended OUTPUT_FILE=U1_extended_local_upgrade.bin
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/build_apps_manifest.py \
  --version local \
  --source-url https://github.com/bloodf/ForgeU1 \
  --output U1_apps_manifest_local.json
```

## 停用模組化更新 {#disabling-modular-updates}

將**整合 → 模組化更新（層與應用程式）**設為**已停用**（`extended2.cfg` 中的 `[components] modular_updates: false`）。
