---
title: "Bespok3d 外掛"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# Bespok3d 外掛 {#bespok3d-plugins}

ForgeU1 包含 `bespok3d-pkg`，這是以潔淨室方式開發的 GPL-3.0 套件管理員，讓您無需離開韌體設定即可瀏覽並安裝 [Bespok3d](https://github.com/Bespok3d) 目錄中相容的社群 `.b3` 外掛。

`.b3` 格式和索引由 Bespok3d 貢獻者依 `AGPL-3.0-or-later` 維護。ForgeU1 未隨附 Bespok3d 原始碼或 `.b3` 封存檔；套件由印表機視需要透過 HTTPS 下載。

## 在 ForgeU1 上的運作方式 {#how-it-works-on-forgeu1}

在[韌體設定](firmware_config.md)中開啟**更新與外掛**並選擇 **Bespok3d** 區段：

1. 按一下**重新整理目錄**，從 `Bespok3d/main-index` 擷取 `index.json`。
2. 瀏覽標記為**相容**的項目，例如 `panda-pwr`、`u1-audio` 或 `layer-intervalometer`。
3. 直接從網頁介面安裝、更新、控制服務（`start`、`stop`、`restart`）或解除安裝。

ForgeU1 保持原廠 `S90lmd` 不變，並在 `S99bespok3d-plugins` 下執行外掛背景服務，使用 `96M` cgroup 記憶體限制及選用的 `fake-service` 監督。

## 衝突防護與驗證 {#conflict-guards-and-verification}

安裝任何 `.b3` 封存檔前，`bespok3d-pkg` 會：

- 拒絕已內建於 ForgeU1 的外掛（包括 `fluidd`、`mainsail`、`camera-hw-accel`、`remote-screen`、`spoolman`、`tailscale`、`octoeverywhere`、`pushraker`、`moonraker-auth`、`afc-lite`、`panda-breath`、`timelapse`、`u1-base-*` 和 `rfid-*`）。
- 拒絕 `install.instrument` 差異、`kernel-module` 放置及與非其擁有路徑的檔案衝突。
- 拒絕非 HTTPS URL、過大的封存檔（`> 48 MB`）、絕對路徑、`..` 路徑穿越、ZIP 符號連結，以及未列於 `manifest.json["files"]` 的檔案（`manifest.json` 和 `manifest.json.sig` 除外）。
- 檢查目錄 `fingerprint` 變更偵測摘要（若有），並驗證 `manifest.json["files"]` 中列出的每個 `sha256` 項目。目前尚未驗證獨立 GPG 簽章（`manifest.json.sig`）。

每個已安裝檔案和服務描述檔均記錄於 `/oem/bespok3d/installed/<name>.json`，因此解除安裝時會完整移除所有放置的符號連結和描述檔。

## 使用中模組化層需求與 nginx 檢查 {#active-modular-layer-requirement-and-nginx-checks}

- **可寫入的 rootfs 覆蓋層：** 目標為 `/etc/nginx/fluidd.d`（`web-location`）、`/home/lava/klipper/klippy/extras`（`klipper-extra`）或 `/home/lava/moonraker/moonraker/components`（`moonraker-component`）的放置需要使用中的[模組化延伸層](modular_updates.md)，讓 `extended-module boot-activate` 以可寫入 tmpfs 支援的 `overlayfs` 掛載這些目錄。在沒有使用中模組化層的基礎 SquashFS 開機狀態下，這些目錄保持唯讀，`bespok3d-pkg` 會在可寫入性事前檢查時拒絕安裝。
- **Nginx 驗證：** `bespok3d-pkg` 在安裝與更新時使用 `nginx -t` 驗證 nginx 設定（發生錯誤時回復），並在開機期間的 `S49zbespok3d-relink` 驗證（缺少 `/var/log/nginx` 和 `/var/cache/nginx` 時建立，驗證失敗時取消連結 `bespok3d-*` 片段，使 `S50nginx` 能啟動）。安裝或解除安裝後不會自動重新載入執行中的 `nginx`；請重新載入 `S50nginx` 或重新開機，以啟用新增或移除的路由。

## 設定 {#configuration}

在<strong>設定 → 整合 → Bespok3d 外掛（.b3）</strong>下或在 `extended2.cfg` 中切換 Bespok3d 外掛支援：

```ini
[components]
bespok3d_plugins: true
```

印表機上的 CLI 命令：

```sh
bespok3d-pkg refresh
bespok3d-pkg status --json
bespok3d-pkg install panda-pwr
bespok3d-pkg service restart panda-pwr
bespok3d-pkg uninstall panda-pwr
```
