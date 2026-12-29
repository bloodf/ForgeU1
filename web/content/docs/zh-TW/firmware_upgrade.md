---
title: "韌體升級通道"
---

# 韌體升級通道 {#firmware-upgrade-channels}

ForgeU1 透過韌體設定直接從 [`bloodf/ForgeU1`](https://github.com/bloodf/ForgeU1/releases) GitHub Releases 更新，並封鎖上游 Snapmaker 和 `paxx12` OTA 更新檢查。

## ForgeU1 GitHub Releases 更新 {#forgeu1-github-releases-updates}

每個 `bloodf/ForgeU1` 建置版本（本機、拉取請求、滾動及發行版）都會將 `https://github.com/bloodf/ForgeU1` 嵌入 `/etc/FIRMWARE_SOURCE_URL`、省略 `/etc/FIRMWARE_UPGRADE_URL`，並在建置時（`01_store_version.sh`）及開機時（`10-firmware-imposter.sh`）拒絕上游 `paxx12` 鏡像 URL。先前使用舊版 `bloodf/SnapmakerU1-Extended-Firmware` 來源 URL 刷寫的印表機仍可從 `bloodf/ForgeU1` 下載已驗證的發行資產。

在韌體設定的**整合 → 韌體升級通道**下設定通道，設定儲存於 `extended/extended2.cfg`：

```ini
[components]
fork_upgrade: auto   # or: stable, testing, rolling, none
```

- **auto**（預設）— 當 `/etc/FULLVERSION` 包含 `-develop-` 時檢查 `rolling`，發行版建置則檢查 `stable`。
- **stable** — 查詢 `https://api.github.com/repos/<owner>/<repo>/releases/latest` 以取得最新非預先發行版建置。
- **testing** — 查詢 `https://api.github.com/repos/<owner>/<repo>/releases?per_page=10` 並選擇 `rolling` 以外最新的非草稿發行版。
- **rolling** — 查詢 `https://api.github.com/repos/<owner>/<repo>/releases/tags/rolling` 以取得滾動更新的 `develop` 建置。
- **none** — 停用 ForgeU1 更新檢查並隱藏**檢查韌體升級**。

此更新程式從韌體設定（`fork-firmware-upgrade.py`）執行，使用 `/usr/local/bin/curl`（若已安裝）搭配 `--proto =https --proto-redir =https`；變更通道不需要 Snapmaker Cloud 或重新開機：

1. **檢查韌體升級**會讀取 `/etc/FIRMWARE_SOURCE_URL`、`/etc/BUILD_PROFILE`（`extended`、`extended-afc` 或 `extended-multiace`）和 `/etc/FULLVERSION`，比對目前設定檔的 `U1_<profile>_*_upgrade.bin` 資產，驗證下載 URL 符合允許的 `bloodf/ForgeU1` 前綴（或裝置設定的 GitHub 儲存庫前綴），從版本資訊的 `## Checksums` 表格解析位元組大小及 SHA256 摘要，將發行版本與 `/etc/FULLVERSION` 比較，並在有可用更新時寫入 `/run/fork-upgrade/pending.json`（位於模式為 `0700` 的目錄）。
2. 出現 `/run/fork-upgrade/pending.json` 時會顯示**安裝韌體升級**；此操作會驗證 `pending.json` 符合 `/etc/BUILD_PROFILE` 及 `github.com` 上允許的儲存庫 `releases/download/` 前綴，僅透過 HTTPS 下載相符的 `.bin` 資產，依已檢查的發行版中繼資料驗證確切位元組大小及 SHA256 摘要（任何不符都會移除暫存檔並中止），然後執行 `/home/lava/bin/systemUpgrade.sh upgrade all /userdata/firmware_upgrade.bin`。

韌體設定和觸控螢幕更新 API 會在版本變更清單之前列出 `## Notice` 中的段落和項目符號清單。安裝基礎映像檔或模組化層之前，請先閱讀這些警告。

在保留舊版 **安裝韌體升級** 操作的韌體中，印表機會在執行 `curl` 前檢查已儲存的下載網址。印表機只接受透過 HTTPS 下載且來自 `/etc/FIRMWARE_SOURCE_URL` 所指定 GitHub 儲存庫的發行檔案。如果該設定檔不存在，預設使用 `bloodf/ForgeU1`。

`firmware-upgrade-install` 和 `fork-firmware-upgrade-install` 均設定 `block_while_printing: true`，使韌體設定在列印進行中拒絕開始升級。

實作方式請參閱 [`overlays/firmware-extended/40-feature-upgrade-firmware`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/40-feature-upgrade-firmware)。

若要進行約 8–15 MB 的輕量更新而不重新刷寫完整 `.bin` 映像，請參閱[分離式模組化韌體更新](modular_updates.md)。

## MCU 韌體 {#mcu-firmware}

原廠韌體每次升級都會刷寫主 MCU 和每個列印頭 MCU。啟用**整合 → 略過已更新的 MCU 刷寫**（`extended/extended2.cfg` 中的 `[components] skip_current_mcu_flash: true`）時，`systemUpgrade.sh` 會先讀取各 MCU 的執行版本，並略過已執行升級檔案中版本的 MCU。這可加快相同原廠基礎版本的建置之間的升級，同時仍刷寫版本不同或無法讀取的 MCU。

預設情況下（`skip_current_mcu_flash: false`），`systemUpgrade.sh` 會如原廠一樣刷寫所有 MCU。

```ini
[components]
skip_current_mcu_flash: false   # or: true
```

升級由升級前的韌體執行，因此啟用此選項會從下一次韌體升級開始生效。

實作方式請參閱 [`overlays/firmware-extended/45-feature-skip-current-mcu`](https://github.com/bloodf/ForgeU1/tree/develop/overlays/firmware-extended/45-feature-skip-current-mcu)。

## 觸控螢幕介面 OTA 端點 {#touchscreen-gui-ota-endpoint}

登入 Snapmaker Cloud 時，原廠韌體會定期詢問 `https://id.snapmaker.com/api/device/firmware/latest` 是否有新建置版本。

ForgeU1 將 `unisrv` 更新檢查透過 `libfirmware-imposter.so`（`10-firmware-imposter.sh`）重新導向至 `https://forgeu1.vercel.app/api/device/firmware/latest`（除非 `[components] fork_upgrade` 為 `none`），僅傳送非個人建置參數：`channel`、`version`、`fullversion`（基礎 `/etc/FULLVERSION`）、`build_version` 和 `build_profile`。`libfirmware-imposter.so` 會從改寫的 `/latest` 請求及對相同來源的後續請求（例如 `/api/device/firmware/upgrade_desc` 和 `/api/device/firmware/current`）移除 `Authorization` 標頭。

ForgeU1 省略 `/etc/FIRMWARE_UPGRADE_URL`、在韌體設定中隱藏舊版 `components.upgrade`，並在建置時及開機時拒絕 `paxx12` / `snapmakeru1-extended-firmware.pages.dev` 鏡像 URL。
