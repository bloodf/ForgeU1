---
title: "分支變更"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# 分支變更 {#fork-changes}

[ForgeU1](https://github.com/bloodf/ForgeU1) 是 [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware) 的 `GPL-3.0-or-later` 分支。它結合 Snapmaker U1 原廠韌體 `2.2.0.262`、社群補丁及來自 `Snapmaker/u1-klipper` 和 `Snapmaker/u1-moonraker` 的回植。ForgeU1 與 Snapmaker 無關。

## 分支識別與建置設定 {#fork-identity-and-build-configuration}

- **儲存庫**：`bloodf/ForgeU1`（由 `bloodf/SnapmakerU1-Extended-Firmware` 更名；公告見 [README.md](../README.md)、[RELEASE.md](../RELEASE.md) 和 [RELEASE.dev.md](../RELEASE.dev.md)）。
- **原廠基準**：`2.2.0.262`（`U1_2.2.0.262_20261207151246_upgrade.bin`，設定於 [vars.mk](../vars.mk)）。
- **版本方案**：發行版透過 [`scripts/next_version.sh`](../scripts/next_version.sh) 和 [`scripts/generate_changelog.py`](../scripts/generate_changelog.py) 遵循語意化版本（`vMAJOR.MINOR.PATCH`，從 `v1.0.0` 開始，[vars.mk](../vars.mk) 中 `FORGEU1_VERSION` 的預設值），忽略舊版上游 `*-paxx12-*` 標籤。手動滾動預覽使用 `v<next>-develop-<sha>`，拉取請求使用 `v<next>-pr<num>`。`GET /firmware-config/api/capabilities` 保留 `"fork": "bloodf"` 和 `"codename": "bloodf"`，以相容 `u1control`。
- **OTA 更新**：每次建置都會將 `https://github.com/bloodf/ForgeU1`（[vars.mk](../vars.mk) 中的 `FORK_SOURCE_URL`）嵌入 `/etc/FIRMWARE_SOURCE_URL`，並在建置與開機時拒絕上游 `paxx12` 升級鏡像。已刷入 `bloodf/SnapmakerU1-Extended-Firmware` 的現有印表機仍可下載 `bloodf/ForgeU1` 發行資產。Firmware Config 的 **Firmware Upgrade Channel** 預設為 `auto`（發行建置為 `stable`，滾動建置為 `rolling`），支援 `testing` 與 `none`，燒錄前會驗證儲存庫前綴、建置設定檔、大小及 SHA-256 校驗和，並使用 `/usr/local/bin/curl` 且只允許 HTTPS 重新導向。[安裝指南](install.md)中的 USB Local Update 仍可使用。
- **Cloudflare Pages 防護**：[`.github/workflows/cloudflare_pages.yaml`](../.github/workflows/cloudflare_pages.yaml) 限制為 `paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`，因此分支推送不會執行上游文件部署。
- **上游同步模式**：上游變更透過 `git merge upstream/develop` 整合，分支識別檔及移植的 PR 分支保留在上游提交之上。

## ForgeU1 develop {#forgeu1-develop}

- 在 `64-app-openrfid` 中，OpenRFID 將 Creality 材料代碼 `01004` 辨識為 Hyper Stardust PLA。由於該設定檔未指定烘乾資料，它將烘乾溫度和烘乾時間都回報為 `0`。
- HelixScreen 從 `1.1.6` 更新至 `1.1.7`。新版本包含針對 U1 輸入整形和熱床螺絲畫面的上游修正，並阻止在列印過程中從移動畫面移動列印頭。如果已安裝 HelixScreen，請在更新韌體後於 Firmware Config 中執行**升級 HelixScreen**。尚未在 U1 實機上測試。
- Pushraker `0.4.10` 取代 `0.4.9`，限制通知範本的記憶體用量，並為列印時間、重量或檔名異常的 G-code 檔案照常傳送通知。

## ForgeU1 1.3.0 {#forgeu1-130}

請安裝符合目前設定檔的完整 Base `.bin` 檔案，以更新 `extended-module` 的資訊清單讀取功能。此版本尚未在 U1 實機上測試。

- 實驗性的 `extended-multiace` 設定檔現使用 multiACE `2.02`。Firmware Config 和安裝程式會忽略指定 `2.01.1` 等舊版的本機設定。請在印表機閒置時另行更新此套件。印表機將重新啟動。
- 在 `64-app-openrfid` 中，OpenRFID 現在可多辨識 72 個 TigerTag 品牌 ID（共 210 個），`vendor` 範本會顯示對應的名稱。這 72 個先前未知的品牌的 `unique_id` 會改變，使用自訂匯出器時需要留意。
- TigerTag 材料 ID 10222（MABS）現在可被辨識，並回報為 `ABS`。其他材料對應維持不變。溫度仍取自標籤。MABS 和 ABS 現在使用不同的 `unique_id` 值。
- 在 `64-app-openrfid` 中，`openrfid_user.cfg` 裡 `[webhook_exporter]` 的 `headers` 現在接受名稱和值皆為文字的 JSON 物件，例如 `headers = {"X-Source": "OpenRFID"}`。不需要標頭時，請省略此選項或使用 `{}`。空白選項、`null` 或其他無效值只會阻止該 webhook 傳送，服務保持執行。傳送錯誤的記錄不包含 URL。
- 在 `64-app-openrfid` 中，OpenRFID 現在會保留 Snapmaker M1 標籤的顏色模式（`MULTI_MODE`），因此漸層色不會顯示為分段顏色。
- 在 `64-app-openrfid` 中，對於子類型代碼為 0 的 Snapmaker M1 標籤，OpenRFID 現在會像原廠韌體一樣回報空的子類型，而不是 `Reserved`。`unique_id` 維持不變。
- 在 Firmware Config 中，設定重新載入後會立即確認儲存成功，無需等待較慢的狀態或更新檢查。

## ForgeU1 1.2.0 {#forgeu1-120}

如要更新 SSH、開機指令碼、攝影機二進位檔、Prometheus 匯出器、HTTPS 工具和 `rsync`，請安裝符合設定檔的完整 Base 映像檔（`.bin`）。此版本尚未在 U1 實機上測試。

- `64-app-openrfid` 納入了 `OpenRFID#40`（OpenTag3D 2.004 版面配置，2.004 標籤不再記錄版本過新的警告）和 `OpenRFID#31`（TigerTag 資料庫更新，新增 17 種材料和 20 個品牌）。
- 以 root 執行的服務 hook（`38-feature-spoollink`, `46-feature-u1-apis`, `60-app-camera`）和 Wi-Fi 持久化（`49-feature-wifi-persistence`）在僅限 root 存取的 `/oem/.hook-tmp` (`0700`) 中準備暫存檔，該目錄位於 `lava` 擁有的目錄之外。攝影機 hook 在複製 `.bak` 備份之前，會先用硬連結固定現有的設定檔。
- `S49extended-config` 和 `S49modular-layer` 使用 `sync-extended-config` 同步預設檔案，略過 `printer_data`, `config`, `extended` 或子資料夾為符號連結的路徑；復原流程會略過任何已存在的 `extended.backup.N` 項目，包括符號連結。`firmware-config.py` 中的設定還原在僅限 root 存取的 `/oem/.firmware-config-restore` (`0700`) 中準備檔案，使用 `lchown`，並拒絕準備位置或替換目標處的符號連結。以 root 執行時，`extended-config.py` 拒絕本身是符號連結的設定檔，且只對自己獨占建立的鎖定檔呼叫 `fchown`。讀取或鎖定時，它也會拒絕 FIFO 等非一般檔案。Pull request CI 會執行 `test_extended_config_sync.py`。
- `67-app-monitoring` 將 `prometheus-klipper-exporter` 更新至 `v0.19.0`（上游已包含 U1 收集器），並保留 ForgeU1 的線材顏色十六進位驗證。即使 `temperature` 缺少或為 `null`，仍會匯出擠出機的其他讀數；缺少的欄位會省略，回報的零值會保留。
- `60-app-camera` 在編碼前捨棄多餘的 V4L2 影格，讓內建攝影機的串流維持要求的影格率。
- 遠端螢幕、OpenRFID、雲端、VPN 和 Prometheus 匯出器的 init 指令稿在常駐程式無法啟動時回報 `FAIL`；`extended-pkg` 在無法移除套件時回報失敗。
- `30-feature-ssh` 將 `authorized_keys_root` 和 `dropbear_ed25519_host_key` 儲存在僅 root 可存取的 `/oem/dropbear/`（`0700`），位於 `lava` 擁有的 `/oem/printer_data/` 之外。現有檔案只遷移一次，舊的 `/root/.ssh/authorized_keys` 符號連結會改指向新路徑。`authorized_keys_lava` 仍在 `/oem/printer_data/dropbear/`。非一般檔案的金鑰儲存（例如 FIFO 或目錄）會被拒絕，避免 `S50dropbear` 在開機時卡住。[SSH 存取](ssh_access.md)說明如何重新產生已遷移的主機金鑰。
- 以 root 執行的服務掛鉤（`60-app-camera`、`38-feature-spoollink`、`46-feature-u1-apis` 和 `69-app-helixscreen`）會檢查 `printer_data` 路徑上的符號連結，並透過暫存檔以不可分割方式寫入設定檔，避免經由符號連結覆寫檔案以及遞迴 `chown` 越界。
- 舊版 `18_firmware_upgrade.yaml` 將待處理的升級狀態儲存在僅 root 可存取的 `/run/firmware-upgrade`（`0700`），而非 `/tmp`。`export-extended-config` 使用 Python `tarfile` 建立備份，略過跨擁有者的硬連結，以及指向 `extended/` 和 `/usr/local/share/` 之外的符號連結。
- 拉取請求的 CI 會執行 `test_init_launch.py`、`test_dropbear_keys.py`（包括針對原廠 `S50dropbear` 的測試）、`test_camera_hooks.py`、`test_fps_pacer.py`、`test_moonraker_hook.py`、`test_config_backup.py`，以及 `#941` 的 Moonraker 子目錄縮圖測試套件（`test_metadata_thumbnails_941.py` 和 `test_metadata_thumbnails_941_slic3rpe.py`）。
- `64-app-openrfid` 納入 `OpenRFID#28`、`OpenRFID#32` 的熱床溫度修正，以及 `OpenRFID#37` 的多色處理改進。未設定 `bed_temp` 時，OpenTag3D 使用 `min_bed_temp` 或 `max_bed_temp`。TigerTag 回報標籤上記錄的熱床溫度，而非 `0`。OpenSpool 忽略非清單類型的 `additional_color_hexes` 值，並將所有解碼的顏色納入 `unique_id` 的雜湊計算。
- 拉取請求的 CI 會執行 `spool_history_test.py`、`test_openrfid_wrapper.py`、`test_helixscreen_wifi_hook.py` 和 `test_multiace_config_sanitizer.sh`。測試已安裝的 OpenRFID 套件時，迴圈會略過獨立的包裝程式測試。
- `48-feature-https` 將 `acme.sh` 更新至 `3.1.8`，並將 `dnspython` 更新至 `2.9.2`。`forgeu1-https` 請求 `ec-384` 金鑰，並在 `--issue` 時使用 `acme.sh` 的分階段金鑰輪換，讓排程續約不需 `--force` 即可遷移現有的 `ec-256` 憑證。
- `01-system-utils` 以 OpenSSL 3 從原始碼建置 `rsync` `3.2.9`（3.2 LTS），在維持協定 31 的同時納入 `3.2.8` 與 `3.2.9` 的安全性及資料保護修正。

- `octoeverywhered` 在背景服務的程序內讀取 Moonraker API 金鑰。金鑰不會出現在啟動時的 JSON 引數、環境變數、啟動記錄或 `syslog` 中。若 `octoeverywhere.conf` 不存在，服務會以 `0600` 權限建立檔案。服務會拒絕符號連結，若無法寫入配套服務的設定，就會中止啟動。如果先前使用 OctoEverywhere 時已啟用 Moonraker 身分驗證，請在更新後更換 Moonraker API 金鑰。
- `15_settings_security.yaml` 透過標準輸入（`--data-binary @-`）將 Moonraker 的 `admin` 帳號新密碼傳給 `curl`，不再使用命令列引數。`extended-config.py` 使用 `O_NOFOLLOW` 開啟鎖定檔，發生錯誤時會關閉檔案描述元。`S49extended-config` 會在複製預設設定檔前移除失效的符號連結，確保在透過 USB 復原 SSH 存取權之前還原 `extended2.cfg`。
- `30-helixscreen.sh` 存取 `/oem/printer_data/gui/wpa_supplicant.conf` 前，會檢查該檔案和各層上層目錄是否為符號連結。指令碼會將已儲存的 Wi-Fi 設定檔權限設為 `0600`。若 `chmod` 或 `chown` 失敗，就不會重新啟動 `wpa_supplicant`。
- `S99openrfid` 將路徑 `/var/run/openrfid.cfg` 傳給 `openrfid.py`。該指令碼使用 `O_NOFOLLOW` 寫入合併後的設定，並將檔案權限設為 `0600`。指令碼使用 `O_DIRECTORY | O_NOFOLLOW` 開啟記錄目錄，以 `fstat` 檢查 `openrfid.log`，並在午夜輪替記錄檔及清理備份時略過符號連結。若系統拒絕寫入記錄檔，指令碼仍會將記錄輸出至 `syslog` 和 `stderr`。
- `OpenRFID#47` 當 UID 為空時，OpenRFID 會在原有次數限制內重試。掃描期間收到的新請求保留全部嘗試次數。
- `#725` SpoolLink 會在 Moonraker 工作記錄中依料盤記錄耗材用量（`spool_usage`），單位為毫米。Moonraker 使用 `basic` 策略追蹤此歷史欄位。
- `#1031` 透過 USB 進行 SSH 診斷時，系統會在背景等候 Dropbear 的識別訊息和 `eth0` 或 `wlan0` 上範圍為全域的 IPv4 位址（DHCP 指派或靜態設定），最多等候 90 秒。
- `#1023` `#981` Firmware Config 在自身程序中判斷 `if_config` 條件，最多使用兩個執行緒進行讀取。
- `stream-webrtc` 在連線提議中加入 `"iceServers": []`，讓 Fluidd `v1.39.0` 能轉送稍後收到的 ICE 候選項目。
- `#553` `#1029` 指南介紹包含 Syncthing `v2.2.0` 在內的全部五個獨立套件，也說明 U1 如何使用內建攝影機錄製縮時影片，以及如何用 `fix_timelapse` 復原現有的影格。
- 所有更新用戶端都會保留每個 `## Notice` 章節。舊版 OTA 用戶端會在下載前核對韌體來源網址。
- OctoEverywhere 獨立套件從 `5.4.1` 升級至 `5.5.2`。
- `OpenRFID#36` OpenRFID 可讀取 TigerTag 標籤上的第二種和第三種顏色。
- `OpenRFID#42` OpenRFID 可辨識 Snapmaker 原廠的全部 18 種材料主類型，包括 `PEBA` 和 `TPE`。
- `#1034` SpoolLink 測試嚴格查找元件，並驗證在沒有 Moonraker 的 `spoolman` 元件時，重新掃描卡片仍能重新載入料盤。

## ForgeU1 1.1.0 {#forgeu1-110}

- ForgeU1 已同步 `upstream/develop` 至 `cf0fc0d8`。保留 HelixScreen `1.1.6`，並使用自有助理取代 `#1026`。
- Base `1.1.0` 支援為每個用戶端單獨恢復 RTSP 串流，並新增四個熱端、使用中工具及送料器通道的 Prometheus 指標。
- Firmware Config 和 Filament Manager 共用瀏覽器語言設定。網頁面板及網站支援 15 種語言，包括希伯來語。[離線指南](firmware_config.md)仍為英文。[自訂觸控螢幕翻譯](touchscreen_translations.md)遵循上游 `#1032`。
- SpoolLink 和 Filament Manager 可分頁取得 Spoolman 中超過 1,000 個線軸的結果。OpenRFID 會以正確的位元組順序讀取雙色 Bambu 標籤的第二種顏色（`OpenRFID#50`）。
- 工具切換失敗時會清除計時器。[智慧工具切換預擠料](u1_apis.md#smart-toolchange-prime)（`u1-klipper#21`）、驅動器風扇增強（`#932`）及噴嘴快速冷卻（`#903`）均須選擇啟用。使用前請確認主機板支援情況及列印行為。
- [USB 裝置規則](data_persistence.md#usb-device-rules)使用獨立的選擇啟用設定及受限制的規則格式（`#1046`、`#1047`）。已儲存的 Wi-Fi 網路會在重新啟動後保留（`#592`）。診斷資料會遮蓋 `psk` 值。內建相機預設自動曝光（`#862`）。
- 安裝新的 Base 映像以使用 [HTTPS](https.md)（`#848`）、[Syncthing](syncthing.md)（`#1042`）及 Pushraker `0.4.9`（`#1048`）。HTTPS 和 Syncthing 預設關閉。Pushraker 讀取大型列印檔案時會限制記憶體使用量。
- 相機手動曝光、重新啟動後保留 Wi-Fi 網路和 Ask AI 也需要 `1.1.0` 基礎映像檔。使用舊版基礎映像檔時，請透過 Firmware Config 收集診斷資訊。命令列仍使用舊版篩選器。
- [Ask AI](assistant.md) 是獨立的唯讀實作，使用本機指南及選用的瀏覽器模型。它不會在印表機上執行模型，也不包含 `paxx12/ai-assistant` 的程式碼。
- 主機資源封裝工具可處理高位元整數和短檔名。拉取請求檢查也會建置 `extended-paxx12`。

## 已整合的上游拉取請求 {#integrated-upstream-pull-requests}

這些上游拉取請求已整合至分支 `develop`。所有 Klipper、`fluidd.cfg` 和 Moonraker 補丁都已針對原廠 `2.2.0` 原始碼進行試套用驗證。日常使用前仍需在印表機上測試。

| PR | 標題 | 備註 |
|---|---|---|
| `#853` | `fix: do not copy stray Python caches into the image` | 位於 [`scripts/create_firmware.sh`](../scripts/create_firmware.sh)。 |
| `#1025` | `OpenRFID: carry PR #49 (Moonraker subscription retry) until merged` | OpenRFID 啟動時會重試 Moonraker 訂閱。 |
| `#827` | `Remote screen: proxy /screen/stream` | 請參閱[遠端螢幕存取](remote_screen.md)。 |
| `#1027` | `Match the Firmware Config button by hostname and open it in a new tab` | 在 `topbar.js` 中比較不含連接埠的主機名稱。 |
| `#993` | `Run Firmware Config read commands in a small thread pool` | 包含單元測試。 |
| `#950` | `Wait for Firmware Config settings to refresh after saving` | 重新整理時保留動作確認，並對停滯的讀取設定逾時。 |
| `#963` | `41-feature-generic-purifier: drop the exhaust fan M106 mapping (#706)` | 擴充至 `printer_v2.cfg`（`gd32h757`），並包含單元測試。 |
| `#930` | `fix(klipper): allow PCTG on a 0.2 mm nozzle` | `09_pctg_allowed_on_02_nozzle.patch` |
| `#869` | `Patch Klipper: Resume after a skipped object (u1-klipper#22)` | `10_exclude_object_manual_move.patch` |
| `#1013` | `Expire SpoolLink card cache entries after 14 days` | 請參閱 [Spoolman 整合](spoolman.md)。 |
| `#748` | `feat(spoollink): implement resilience and recovery guardrails` | 改善 HTTP 錯誤處理，並在 Spoolman 重新連線時復原通道。 |
| `#987` | `feat(spoollink): mirror loaded spools to Spoolman location` | 載入時取代位置；卸載時只清除 `<printer> T<n>`。 |
| `#999` | `SpoolLink/RFID: combined stacked changes for bulk review (#952 #954 #955 #957 #965 #967)` | 僅挑選提交：OpenRFID 子類型代碼 9–18 及未知子類型後備處理，另加 `2.2.0` `Gradient`（`19`）。 |
| `#999`（`6d5ae7e5`） | `openrfid: derive SKU from card UID` | 穩定的非零 `SKU`，讓 `print_task_config` 不會遺漏 OpenSpool 交換。 |
| `#942` | `Add configurable RFID holder mapping` | 支架對應、交換預覽鎖定及重新啟動失敗回報。 |
| `#938` | `Wait for the park detector to settle before post-park/pre-pick checks` | `09_park_detector_settle.patch` |
| `#787` | `Synchronize part cooling fan (M106/M107) with the motion queue` | `09_fan_gcode_sync.patch`；工具切換期間保留未縮放的速度。 |
| `#929` | `fix(klipper): check mixed nozzle diameters per file tool, not per head` | `09_nozzle_diameter_per_tool.patch` |
| `#989` | `Fix false Top Cover disconnect warning after Klipper restart` | 以 `11_purifier_startup_detection.patch` 移至 `11-patch-klipper`；原廠 `2.2.0` 仍有此錯誤。 |
| `#750` | `fix(moonraker): strip unescaped quotes in slicer metadata` | 僅 Moonraker 補丁，不包含 Klipper `toolchange_guard.cfg` 變更。 |
| `#960` | `12-patch-moonraker: fix .thumbs paths for G-code in subdirectories (#941)` | 也更新 `extended-afc` 縮圖補丁。 |
| `#971` | `12-patch-moonraker: fix .thumbs paths for UFP thumbnails in subdirectories (sibling of #941)` | `03-metadata-thumbnail-subdir-path-cura.patch` |
| `#937` | `Add pubkey_only SSH mode and persistent SSH keys` | `root` 的金鑰和主機金鑰儲存在 `/oem/dropbear/`（從 `/oem/printer_data/dropbear/` 遷移）；`lava` 的金鑰仍在 `/oem/printer_data/dropbear/`。請參閱 [SSH 存取](ssh_access.md)。 |
| `#891` | `Start lmd with the stock camera on an unknown [camera] internal value` | 重新套用至 `libv4l2-imposter.so` 的上下文。 |
| `#896` | `fix(gui): redirect DRM connector status blanking to backlight bl_power` | `14-patch-gui-screen`（`libgui-screen-fix.so`），也會停用 DRM 連接器輪詢。 |
| `#933` | `Add Fluidd camera mods: zoom and status overlay` | 請參閱[相機支援](camera_support.md)。 |
| `#962` | `AFC Lite + full AFC add-on: refuse the combination that halts Klipper (#709)` | 請參閱[從原始碼建置](development.md)。 |
| `#1010` | `Update multiACE to v2.01` | 請參閱 [multiACE](multiace.md)。 |
| `#763` | `Park safely when pausing a print-by-object job` | 重新移植至原廠 `2.2.0` `fluidd.cfg`：`INNER_PAUSE` 會避開較高的已完成物件，`INNER_RESUME` 會先移動 `XY`。 |
| `#1043` | `Add a skew correction guide for extended/klipper/` | 請參閱[歪斜校正](skew_correction.md)。 |
| `#1052` | `Print start: make the start steps work from any slicer` | `02-extruders-used-from-file.patch`。這三項設定在列印進行中無法變更。請參閱[列印開始步驟](tweaks.md#print-start-steps)。 |
| `#1054` | `feat: add SWITCH_PRINT_EXTRUDER to move a running print to another toolhead` | 新增覆蓋層 `43-feature-switch-print-extruder`。未納入該 PR 中固定 Pushraker 版本的提交（本分支已提供 `0.4.10`）。請參閱[列印中切換工具頭](switch_print_extruder.md)。 |
| `#1056` | `Add a backup toolhead for stuck and empty spools` | 新增覆蓋層 `44-feature-backup-toolhead`，預設停用。本分支會忽略 `SWITCH_PRINT_EXTRUDER` 引起的暫停，並安全處理還原檔案。請參閱[備用工具頭](backup_toolhead.md)。 |
| `OpenRFID#43` | `Runtime: don't drop a read request that arrives during export` | `07-runtime-keep-read-request-during-export.patch` |
| `OpenRFID#38` | `OpenSpool: read alpha as decimal number or hex string` | `08-openspool-numeric-alpha.patch`，重新套用至漸層補丁 `05`。 |

## 以合併至上游為目標的修正（`wave-3`） {#upstream-targeted-fixes-wave-3}

這些分支直接基於 `upstream/develop`（`7a94b56a`），並整合至分支 `develop`：

| 問題 / 分支 | 摘要 | 整合備註 |
|---|---|---|
| `chore/helixscreen-1.1.4` | 將內附 HelixScreen 從 `1.1.3` 更新至 `1.1.4` | 已在 `69-app-helixscreen` `extended-pkg/helixscreen` 驗證封存檔 SHA-256 與配置（與 `#1012`/`#1021` 相關）。 |
| `#977`（`fix/octoeverywhere-oom-supervision-977`） | 將 OctoEverywhere cgroup 限制提高至 `128M`，並以 `fake-service --retry 5` 監督 | 保護日誌輪替、移除 `S99cloud` 中損壞的 `-u lava` 比對篩選器，並修正 `octoeverywhered` 中的 `$DIR`/`$STATE_DIR` 處理。 |
| `#1028`（`fix/usb-enable-ssh-1028`） | 支援 `S49extended-config` 中的 `enable-ssh.txt` 與 `enable-ssh.txt.txt` USB 觸發 | 在 `S50dropbear` 啟動前重新啟用 `[remote_access] ssh = true`，並在[韌體設定](firmware_config.md)及 [SSH 存取](ssh_access.md)記錄復原行為。 |
| `#986`（`fix/spoollink-direct-assign-986`） | 新增 `POST /server/spoollink/assign`（`server.spoollink.assign`）及 Klipper `status: "clear"` | 從 Filament Manager 繞過 G-code 佇列（僅在 `-32601` 時回退至 `SET_SPOOL_ID`）。清除時不執行 `FLOW_RESET_K`。 |

已在 `wave-4` 解決：SpoolLink 現在支援 Spoolman 的 `variant` 欄位使用特殊值 `-` 與 `none`，明確表示空子類型；表單將 `variant` 留空或設為 `'""'` 時，仍保留 Snapmaker `Basic` 後備處理。

## Wave 4 強化、修正與 Firmware Config 切換選項 {#wave-4-hardening-fixes-and-firmware-config-toggles}

- **Firmware Config**：`extended-config.py` 使用容錯剖析器、檔案鎖定與原子寫入。網頁後端加入同源 CSRF 檢查、一次一項動作（`409`）、進行中列印防護、選用輸入，以及以 `.tar.gz` 備份與還原設定。動作在各自的 cgroup 中執行，用戶端中斷連線後仍會繼續。`S49extended-config` 不再因唯讀 USB 磁碟而反覆重新啟動，v1 微調檔案會在 `gd32h757` 時移除。
- **執行環境與診斷**：`fake-service` 以指數退避重新啟動服務，穩定 60 秒後重設。它監督 VPN、雲端、遠端螢幕及 Prometheus 匯出器服務。新增已遮蓋敏感資料的 `extended-diag` tarball 及記憶體與 cgroup 狀態面板，讓 `extended-pkg` 具原子性並設定下載逾時，並拒絕符號連結的 SSH 金鑰存放區。
- **Moonraker、OTA 與相機**：修正 `notify_klippy_ready` / `_klippy_started` 競爭及子資料夾縮圖查詢（也適用於 `extended-afc`），新增 `fork-firmware-upgrade.py`（使用 SHA-256 驗證的 GitHub Releases），並新增內建相機串流模式與相機控制連結。
- **SpoolLink 與 RFID**：將顏色數量限制為 5、傳遞標籤 `SKU`、依通道序列化位置鏡像並在重新連線時重播，也不再阻擋 Moonraker 啟動。新增重複 UID 防護（`#694`）、漸層及 alpha 顏色（`#818`）、線軸 ID 遺漏診斷（`#1003`）、`variant` 特殊值（`#897`）及保留 `CARD_UID`（`#847`）。包含 OpenRFID PR `#45` 的 Unix socket 匯出器。Filament Manager 會清理 G-code 引數，並在隱藏分頁中暫停輪詢。
- **Klipper 安全性**：讓逐物件列印安全暫停可設定，新增錯誤隔離的生命週期掛鉤（`print_hooks.py`），在 `TURN_OFF_HEATERS` 後執行 `_CANCEL_PRINT_`，並移除 `tmc_autotune.cfg` 中未使用的 TMC 驅動器設定。
- **CI 與建置**：修正變更日誌標籤比對、滾動版本說明及快取鍵，依提交 SHA 解決 PR 留言，對拉取請求執行更多單元測試，固定 `AFC-Klipper-Add-On` 版本，並新增 `scripts/check_patches.sh` 和 `upstream_sync_check.yaml`。

### 新增的 Firmware Config 頁面與切換選項 {#new-firmware-config-pages-and-toggles}

| 區段 | 鍵 / ID | 控制項 | 預設值 |
|---|---|---|---|
| Web | `protect_active_print` | 保護進行中的列印（`true` / `false`） | `true` |
| Web | `config_restore` | 還原擴充設定（`true` / `false`） | `true` |
| 復原（動作） | `export-extended-config` | 匯出擴充設定備份（`tarfile`） | — |
| 攝影機 | `camera-internal-stream-mode` | 內建攝影機串流模式（`webrtc` / `h264` / `mjpeg`） | `webrtc` |
| 攝影機（連結） | `internal-camera-controls`、`usb-camera-controls` | `/webcam/control`、`/webcam2/control` | — |
| 服務（動作） | `restart-cameras` | 重新啟動攝影機串流 | — |
| 整合 | `fork-firmware-upgrade` | 分支韌體更新（GitHub）（`none` / `stable` / `rolling`） | `none` |
| 升級（動作） | `fork-firmware-upgrade-check`、`fork-firmware-upgrade-install` | 檢查並安裝 GitHub 發行版更新 | — |
| 整合 | `spoolman_mirror_location` | 同步 Spoolman 位置（現已顯示，選用 `PRINTER_NAME`） | `disabled` |
| 整合 | `spoolman_duplicate_uid_guard` | 防止 UID 重複（`#694`） | `true` |
| 整合 | `spoolman_extended_colors` | 擴充色彩中繼資料（`#818`） | `true` |
| 整合 | `spoolman_drop_logging` | 料盤 ID 遺失診斷（`#1003`） | `false` |
| Snapmaker 元件 | `openrfid_transport` | OpenRFID 與 Moonraker 的傳輸方式（`socket` / `http`） | `socket` |
| 列印偏好設定 | `pbo_safe_pause` | 逐物件列印安全暫停（`enabled_2mm` / `enabled_5mm` / `disabled`） | `enabled_2mm` |
| 微調 | `klipper_hooks` | Klipper 生命週期掛鉤（`enabled` / `disabled`） | `enabled` |
| 微調 | `wlan_powersave_disable` | 停用 Wi-Fi 省電模式（`true` / `false`） | `true` |
| 監控與除錯 | `service_supervisor` | 服務自動重啟監控（`true` / `false`） | `true` |
| 監控與除錯 | `memory_status` | 擴充記憶體狀態面板（`true` / `false`） | `true` |
| 狀態 | `memory` | 記憶體與 cgroups 面板（`ext/*`、`oom_kill`、`memory.peak`） | — |
| 疑難排解（動作） | `collect-extended-diag` | 收集擴充診斷資料（已遮蓋敏感資料的 tarball） | — |

## Wave 7 `u1control` 合約、AI 螢幕獨立性及模組化 API {#wave-7-u1control-contracts-ai-screen-independence-and-modular-apis}

請參閱 [ForgeU1 API 與合約](u1_apis.md)，了解請求與回應結構及 Klipper 狀態物件。所有 Wave 7 新增內容都位於 `04-modular-updates` 路徑內（`U1_layer_*.tar.gz`）。

- **合約**：nginx `auth_request` 搭配 `X-Api-Key`、JWT、cookie 或一次性 token；每個重新啟動 Klipper 或印表機的設定與動作都有 `block_while_printing: true`；淨化器排風狀態；SpoolLink 狀態；以及 `GET /firmware-config/api/capabilities`。
- **API**：具備唯讀 NTAG213 讀取的 RFID、列印排程器、校正摘要與產物、健康遙測、相機控制及列印預檢。
- **Klipper 物件與微調**：`CHAMBER_SOAK`、`u1_pause_at_layer`、`U1_QUIET_MODE`、`u1_toolchange_stats`，以及選擇啟用的 `phase_stepping_unlocked` 與 `adaptive_pa_coil`。
- **AI 瑕疵偵測**：兩種螢幕都可使用（`25-ai-detection-guard.sh`、`17_defect_detection_webhooks_reply.patch`）。

## 從 Snapmaker `u1-klipper` 與 `u1-moonraker` 回植的修正 {#backported-fixes-from-snapmaker-u1-klipper-and-u1-moonraker}

| 上游 PR | 補丁 | 摘要 |
| --- | --- | --- |
| `Snapmaker/u1-klipper#39` | `18_filament_feed_phase3_duty_ramp.patch` | 將 `max(1.0, duty + 0.05)` 改為 `min(1.0, duty + 0.05)`，使第 3 階段載入重試時，`0.85` 逐步增加至 `1.0`，而非跳至 `1.0`–`1.20`。 |
| `Snapmaker/u1-klipper#37` | `19_flow_calibrator_keep_file_temp.patch` | 即使其他速度欄位遭拒絕，仍在 `FLOW_CALIBRATE` 保留 G-code 檔案經驗證的噴嘴溫度。 |
| `Snapmaker/u1-klipper#36` | `20_toolhead_max_z_status.patch` | 若 `self.kin` 上定義了 `max_z_velocity` 和 `max_z_accel`，就在 `toolhead` 狀態中回報。 |
| `Snapmaker/u1-klipper#28` | `21_exclude_object_lift_before_travel.patch` | 離開跳過的物件後，第一次 XY 移動前先抬升 Z 軸（疊加於 `#24`）。 |
| `Snapmaker/u1-klipper#27` | `22_print_task_config_keep_flow_on_runout.patch` | 缺料暫停期間重新送入相同線材時，保留量測的流量係數。 |
| `Snapmaker/u1-moonraker#14` | `09-job-state-copy-initial-print-stats.patch` | 以 `dict(...)` 複製 `result.get("print_stats", {})`，使沒有 WebSocket 用戶端連線時也會觸發暫停或取消事件。 |
| `Snapmaker/u1-moonraker#13` | `10-metadata-base-slicer-u1-parsers.patch` | 新增缺少的五個 `BaseSlicer` U1 剖析器虛設項目，讓非 Orca 切片軟體（例如 Cura）不會引發 `AttributeError`。 |
| `Snapmaker/u1-moonraker#8` | `11-cors-allow-x-request-id.patch` | 將 `X-Request-Id` 加入 Moonraker CORS 回應的 `Access-Control-Allow-Headers`。 |

從 Snapmaker 上游略過：`u1-fluidd`（`1.36.2`，早於 ForgeU1 的 `v1.39.0`）、`u1-moonraker#12`（與 `extended-afc` 衝突；`01_fix_unescaped_quotes.patch` 已移除引號）、`u1-moonraker#11`（已包含在原廠 `2.2.0`）、`u1-klipper#19` 與 `u1-moonraker#16`（標記為僅供審查）、`u1-klipper#26`（包含 198 個檔案的大型 PR），以及 `u1-klipper#16`（未測試、在 XY 重新歸零後重試停放）。

Filament Manager 靜態頁面沒有 nginx `auth_request`，因為載入頁面時不會傳送 Bearer token，若使用 `force_logins` 將回傳 `401`。其資料仍使用經驗證的 Moonraker WebSocket。

## Wave 5 應用程式更新與發行準備 {#wave-5-application-updates-and-release-readiness}

| 元件 | 先前版本 | 更新後 | 備註 |
|---|---|---|---|
| Fluidd（`62-app-fluidd`） | `v1.38.2` | `v1.39.0` | `01-sw-extended-pages.sh` 接受新的僅限 root 導覽 `allowlist`。 |
| `multiACE`（`mods/multiace`） | `v2.01` | `v2.01.1` | 來自提交 `ce7017c` 的緊急修正預發行版。 |
| `prometheus-klipper-exporter`（`67-app-monitoring`） | `9eacec28` | `7c0c8206` | 設定 `GOTOOLCHAIN=auto`，因為 `go.mod` 需要 `go 1.25`。 |
| `pandabreath-klipper`（`37-feature-chamber-heater`） | `2fc8c03b` | `28541550` | 相容 `v1.0.3` 和 `v1.0.4`。 |
| `AFC-Klipper-Add-On`（`mods/afc`） | `9d18ca2b` | `790e74d4` | 僅文件的 PR `#992`。 |

- [`.github/workflows/release.yaml`](../.github/workflows/release.yaml) 在語意化版本標籤或手動觸發時執行。它會建置 `extended`、`extended-afc` 和 `extended-multiace`，附上模組層及應用程式資訊清單，並從 [CHANGELOG.md](../CHANGELOG.md) 撰寫發行說明及校驗和。
- `extended-config.py` 將鎖定檔儲存為點號開頭的檔案，在 Fluidd 中隱藏。
- `extended-diag` 也會遮蓋 `auth` 金鑰及網址內的登入資料。
- 若 OctoEverywhere cgroup 未在 10 秒內結束，`S99cloud` 會將其終止。
- `01-check-ssh-config.patch` 拒絕符號連結的 `.ssh` 目錄。

也已處理：`#981`（Firmware Config 記憶體不足：讀取池、`64M` cgroup 限制及 `fake-service`）、`#883`（`02-subscription-cache-exclusions.patch`）、`#835`（`#999` 子類型代碼）及 `#792`（**RFID Reader Power (Slots 3 and 4)** 切換開關）。

## Wave 6 上游移植、修正與 Firmware Config 切換選項 {#wave-6-upstream-grabs-fixes-and-firmware-config-toggles}

- **建置與文件**：針對 OpenSSL 3 從原始碼建置 `rsync 3.2.7`（`#970`、`#632`），新增 shebang、換行及建置環境檢查與原子下載快取（`#801`），並記錄 AllMyPrinters（`#1011`）、復原檔案（`#926`）及 Wi-Fi 相容性（`#877`）。
- **Klipper**：各擠出機的壓力前進鎖定（`#745`）、流量校正與列印工作中的百分比線寬（`#824`）、淨化器啟動逾時（`#989`）、排氣風扇手動鎖定及最低轉速（`#851`、`#895`）、選用的 Panda Breath 冷卻等待（`#708`、`#552`），以及 `#842`、`#766`、`#735` 和 `#913` 的微調。`14_resonance_tester_debug_shapers.patch` 修正 `TEST_RESONANCES` `TypeError`。Smart Flow Calibration（`#906`、`#556`）已重新設計，並與 `multiACE` 共用 `[save_variables]`。
- **Moonraker、驗證與相機**：`#824` 中繼資料支援、mDNS 主機名稱別名（`#975`），以及透過 Desterly 的 `sudo` 相容層（`#783`）從 Fluidd 重新啟動及關閉主機；列印期間會以 `409` 拒絕。OctoEverywhere 可與 Web Authentication 搭配運作（`#752`）。相機串流可要求登入（`#653`）；`:8554` 和 `:8555` 上的 RTSP 仍保持開放。
- **SpoolLink 與 RFID**：修正 `extended-afc` 上的 `SET_SPOOL_ID` 衝突並修剪材料及廠商名稱（`#617`），從 Spoolman 重新整理快取卡片（`#902`），保留標籤子類型（`#366`），可指派 Fluidd 中選取的線軸（`#617`），並記錄 `SPOOLMAN_CORS_ORIGIN`（`#703`）。OpenRFID 新增 OpenSpool 漸層色彩（`#818`）、Bambu 支撐材料（`#762`），以及選用的無標籤線軸清除功能（`#999`）。選用寫入器支援 OpenSpool NTAG215 與 NTAG216 標籤（`#1030`）。
- **系統**：裝置主機名稱（`#979`）、略過已是最新版本的 MCU 燒錄（`#1024`）、自訂 Tailscale 控制伺服器如 Headscale（`#517`），以及 USB 上的 SSH 診斷日誌（`#1031`）。
- **觸控螢幕語言**：波蘭語、義大利語及歐洲葡萄牙語（`#1007`、`#917`），原廠 `gui` 二進位檔保持不變。

### Wave 6 新增的 Firmware Config 設定 {#new-wave-6-firmware-config-settings}

| 區段 | 鍵 / ID | 控制項 | 預設值 |
|---|---|---|---|
| Web | `host_power_actions` | 透過 Fluidd 重新啟動或關閉主機（`true` / `false`） | `true` |
| 遠端存取 | `protect_cameras` | 保護攝影機串流（`true` / `false`） | `false` |
| 遠端存取 | `vpn_login_server` | Tailscale 控制伺服器網址（選填）（`LOGIN_SERVER`） | — |
| 網路 | `hostname_mode` / `hostname` | 主機名稱（`stock` / `auto` / `override`） | `stock` |
| 網路 | `mdns_hostname_alias` | mDNS 主機名稱別名（`true` / `false`） | `true` |
| 耗材偵測 | `rfid_tag_writer` | RFID 標籤寫入器（`true` / `false`） | `false` |
| 耗材偵測 | `rfid_clear_stale` | 清除無標籤的料盤（`true` / `false`） | `false` |
| Snapmaker 元件 | `gui_language` | 觸控螢幕語言（`stock` / `pl-PL` / `it-IT` / `pt-PT`） | `stock` |
| 整合 | `skip_current_mcu_flash` | 略過韌體已是最新版的 MCU 燒錄（`true` / `false`） | `false` |
| 整合 | `spoolman_cache_reconcile` | 清除 Spoolman 卡片快取（`true` / `false`） | `true` |
| 整合 | `spoolman_keep_tag_subtype` | 保留標籤子類型（`true` / `false`） | `true` |
| 整合 | `spoolman_fluidd_assign` | 指派在 Fluidd 中選取的料盤（`true` / `false`） | `false` |
| 整合 | `panda_wait_cooldown` | 等待 Panda Breath 冷卻（`enabled` / `disabled`） | `enabled` |
| 列印偏好設定 | `smart_flow_calibration` | 智慧流量校正（`disabled` / `enabled`） | `disabled` |
| 列印偏好設定 | `exhaust_manual_lock` | 手動鎖定排風扇（`disabled` / `enabled`） | `disabled` |
| 列印偏好設定 | `exhaust_min_speed` | 排風扇最低轉速（`0` / `10` / `20` / `30`） | `0` |
| 微調 | `host_temperature_sensor` | 主機板溫度感測器（`disabled` / `enabled`） | `disabled` |
| 微調 | `z_accel` | Z 軸加速度（`stock` / `300` / `200` / `100`） | `stock` |
| 微調 | `idle_timeout` | 閒置逾時（`stock` / `600` / `1200` / `1800` / `3600`） | `stock` |
| 微調 | `gcode_arcs` | 圓弧解析度（`stock` / `fine`） | `stock` |
| 微調 | `shaper_graphs` | 輸入整形圖表（`disabled` / `enabled`） | `disabled` |

### Wave 6.1 修整與原廠 `2.2.0.262` 驗證 {#wave-61-polish-and-stock-220262-verification}

- **電源防護（`08-guard-power-during-print.patch`）**：`systemUpgrade.sh` 或 `rk_ota` 執行時，`/machine/reboot` 和 `/machine/shutdown` 會回傳 `409`，即使無法連接 Klipper 或 `protect_active_print` 已關閉亦然。
- **mDNS 別名（`07-mdns-hostname-alias.patch`）**：在 `stock` 主機名稱模式下不註冊 `U1.local`，避免多台印表機發生衝突。在其他模式下，原廠 `U1` 會解析至系統主機名稱。自訂 `mdns_hostname` 值一律註冊。
- **Smart Flow Calibration（`15_flow_calibrator_end_result.patch`）**：僅在目標擠出機有 `current_k` 時略過校正，並記錄套用的值。
- **NDEF 剖析（`12-add-ntag-raw-tag-access.patch`）**：只有啟用 `[components] rfid_tag_writer` 時才嚴格檢查，未啟用時仍可讀取舊版及複製標籤。
- **已針對原廠 `2.2.0.262` rootfs 驗證（Docker，未使用印表機）**：主機名稱檔案、`matplotlib 3.8.2`、`systemUpgrade.sh`、保護所有四個相機位置的 `nginx -t`、在原廠載入器下的 `rsync 3.2.7` 建置，以及套用於 `printer.cfg` 和 `printer_v2.cfg` 的 `41-feature-generic-purifier` 補丁。

## 上游同步（`5f58921a`）及內附應用程式更新 {#upstream-sync-5f58921a-and-bundled-app-updates}

- **已合併 `upstream/develop`（`5f58921a`）**：包含 `Update HelixScreen to v1.1.4 (#1035)`。
- **HelixScreen `1.1.6`**（在 `1.1.5` 之後）：新增 U1 缺料、主畫面工具切換器、大型床面網格及重新連線重試修正。
- **`prometheus-klipper-exporter` `v0.18.0`**（`61658f12`）：新增用於上蓋指標的選用 `snapmaker_purifier` 模組。
- **Mainsail `v2.20.0`（`#1039`）**：挑選套用 `1f26f66b`。
- **DragonBreath `v1.1.22`**：還原原廠 NTC 溫度曲線（修正約 2 °C 偏移），並以 3 個樣本的中位數過濾孤立 PTC ADC 尖峰。
- **RFID 標籤寫入器回報（`#1030`）**：挑選套用 `01f49801`。`FILAMENT_TAG_PEEK` 在主控台回報標籤缺失及讀取失敗，不再作為 U1 螢幕上的例外；`FILAMENT_TAG_WRITE` 等待標籤檢查最多 `30 s`。
- **NTAG213 讀取支援（`#1033`）**：除非標籤回報為 NTAG215 或 NTAG216，否則 `13-read-ntag213.patch` 會在第 45 頁停止。請參閱 [RFID 支援](design/rfid.md)。
- **SpoolLink 缺少標籤時清除（`#1034`）**：**Clear Spool When Tag Missing**（`[spoolman] clear_missing_card`，預設 `true`）。
- **燒錄復原文件（`#1037`）**：將 `37437566` 挑選套用至[安裝指南](install.md)。
- **SSH 主機金鑰（`30-feature-ssh`）**：拒絕符號連結的 Ed25519 主機金鑰，並強制執行 `root:root` 與 `0600`。
- **僅限分支的韌體更新**：建置與開機掛鉤拒絕上游鏡像，`fork_upgrade` 預設為 `auto`。請參閱[韌體升級](firmware_upgrade.md)。
- **拆分模組化韌體更新（`04-modular-updates`）**：在完全相符的 `BASE_VERSION` 上唯讀掛載層、僅資料的應用程式覆寫、兩次未確認開機後回復，以及 USB 復原清理。請參閱[拆分模組化韌體更新](modular_updates.md)。

## Snapmaker U1 Studio 介面、離線說明文件及 Fluidd/Mainsail 主題 {#snapmaker-u1-studio-ui-offline-help-docs-and-fluiddmainsail-themes}

- 重新設計的[韌體設定](firmware_config.md)採用 U1 Studio 深色與淺色調色盤、響應式導覽列、指令面板（`/` 或 `Ctrl+K`/`⌘K`）、遙測卡片（系統、網路、eMMC 損耗、記憶體）、僅顯示修改項目與類別篩選、`T0–T3` RFID 支架交換圖，以及帶計時器與即時日誌的執行抽屜。
- 新增離線文件，由 `scripts/build_docs_bundle.py` 封裝為 `docs-bundle.json`（操作員文件及完整索引）和 `docs-reference.json`（依需求載入的開發與設計文件）。可抵禦 XSS、僅使用 DOM 的 Markdown 呈現器會在 **Help & Docs** 檢視及依上下文顯示的說明抽屜中顯示文件。
- 為 Fluidd 和 Mainsail 新增 U1 Studio 主題（`[web] theme`：`u1-dark`、`u1-light` 或 `stock`，預設 `u1-dark`）。緊急停止維持高對比深紅色，使用者的 `.theme/` 與 `.fluidd-theme/` 覆寫仍然適用，兩個應用程式都使用四工具頭 `u1.svg` 標誌。

## 已知的 `2.2.0` 上游問題 {#known-220-upstream-issues}

- **HelixScreen 連線中斷（`#1012`、`#1021`）**：未結案的上游問題回報 HelixScreen 失去連線（`disconnected`），或在 `2.2.0` 滾動建置上無法連線及更新（`v2.2.0-paxx12-develop-f312e3a`、`v2.2.0-paxx12-develop-12cdc9c`）。Wave 4 在 `12-patch-moonraker` 新增 `03-fix-klippy-ready-state.patch`，修正就緒通知期間暴露 `startup` 的 `notify_klippy_ready` / `_klippy_started` 競爭；啟用 `gui: helixscreen` 前，請在印表機上驗證 HelixScreen。
- **間歇性網路中斷（`#973` 回報）**：多位使用者回報 `2.2.0.262` 建置每 2–3 分鐘發生 Wi-Fi／網路中斷，且 ping 延遲尖峰超過 `3000 ms`；其他使用者則回報連線正常。長時間列印前請確認目標印表機的連線穩定。
- **TMC 微調與馬達振動補償（未測試）**：`32-feature-klipper-tweaks`（`tmc_autotune.cfg` 和 `tmc_current.cfg`）會覆寫配備 TMC 的主機板之 TMC2240/TMC2209 驅動器參數（在 `gd32h757` 主機板上隱藏；請參閱 [Klipper 微調](tweaks.md)與[印表機版本](design/printer_versions.md)）。這些覆寫與 `2.2.0` 馬達振動補償之間的相互作用尚未在硬體上驗證。
- **搭配 `[camera] internal: paxx12` 的結塊偵測（未測試）**：當 `[camera] internal` 為 `paxx12` 時，`60-app-camera` 會以 `libv4l2-imposter.so` 啟動 `lmd`（透過 `/tmp/capture-mipi-raw.sock` 和 `/dev/video11` 使用 `1920x1080` NV12）。原廠 `2.2.0` 結塊偵測尚未在 `paxx12` 相機替代服務下驗證。

## 印表機安全驗證清單 {#printer-safety-verification-checklist}

將分支建置作為日常使用韌體前，請在測試印表機上完成這些檢查。

### 待完成的 1.2.0 檢查 {#pending-120-checks}

- 檢查 SSH 金鑰移轉和重新啟動後的登入情況。由於 `1.1.0` 會在舊位置尋找金鑰，降版前請準備其他登入方式。
- 測量內建攝影機的影格率。儲存 Wi-Fi 設定後，確認只有 `root` 能存取 `/oem/.hook-tmp`，並確認重新啟動後 Wi-Fi 能重新連線。

### 待完成的 1.1.0 檢查 {#pending-110-checks}

這些檢查需要操作員核准及實體印表機。本機測試與模擬無法確認這些項目。

- 在 Moonraker 執行及停止時，檢查 Fluidd 登入、受保護的相機、遠端螢幕及 Firmware Config。確認 HTTPS 復原與用戶端驗證。
- 在較舊的 Base 上安裝模組化更新。檢查確認、開機失敗回復、USB 復原、Wi-Fi 重新連線及 USB 裝置權限。
- 比較切換失敗後的工具切換時間。檢查預擠料、精確 Z 軸歸零溫度、擦拭、清料、Smart Flow Calibration，以及完成和取消後的風扇還原。
- 檢查支援主機板的驅動器冷卻、手動相機曝光、噴嘴結塊偵測、觸控螢幕語言及 HelixScreen 重新連線。
- 記錄 Syncthing 傳輸期間閒置與列印時的記憶體峰值。比較 Ask AI 開啟及關閉時的印表機記憶體。另行量測瀏覽器記憶體。

### MCU 燒錄 {#mcu-flashing}

- 確認目標設定檔乾淨建置，沒有補丁偏移或拒絕（`./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin`，以及任何模組設定檔）。
- 在 FAT32 USB 隨身碟保留已知正常的原廠或先前 `.bin` 映像，以供復原。
- USB Local Update 後，確認 `mcu0` 與所有已連接的工具頭 MCU（`head0`–`head3`）回報預期版本，且 Klipper 到達 `ready` 時沒有開機階段的 `check-restore` 失敗。

### 運動 {#motion}

- 驗證 `G28` 歸零及全部四個工具頭的停靠／離座轉換，檢查是否有錯誤的停放偵測器故障（`#938`）。
- 執行跳過物件的暫停／繼續測試（`#869`），以及已有較高列印物件時逐物件列印的暫停／繼續淨空測試（`#763`）。
- 在 TMC 主機板上，若啟用 `tmc_autotune.cfg` 或 `tmc_current.cfg`，請以短列印測試相對於 `2.2.0` 振動補償的漏步、層移，以及異常馬達噪音或發熱。確認 `gd32h757` 主機板不會載入 TMC 設定。

### 溫度與風扇 {#thermal-and-fans}

- 確認熱床與熱端在環境溫度及設定溫度下的讀數準確，並確認 `Heated Bed Type`（`Stock` 與 `R3men Graphite Bed`）符合已安裝硬體。
- 驗證工具切換時模型冷卻風扇的轉速變化及 `M106`/`M107` 時序（`#787`）。
- 驗證 Klipper 重新啟動期間的 `[fan_generic exhaust_fan]` 和 `[fan_generic circulation_fan]`（`#963`）及上蓋存在偵測（`#989`）。

### 列印開始前的檢查 {#print-start-gating}

- 將 G-code 檔案上傳至子目錄（包括切片軟體線材中繼資料中含引號的檔案及 UFP 縮圖），確認縮圖與列印啟動參數能正常剖析（`#750`、`#960`、`#971`）。
- 依預期的工具對應驗證混合噴嘴檢查（`#929`）及 `0.2 mm` PCTG 允許設定（`#930`）。
- 確認無法同時啟用 `afc-lite` 與完整的 `afc` 模組（`#962`），並驗證 [Klipper 列印掛鉤](klipper_hooks.md)在 `PRINT_START`、`PRINT_END` 和 `CANCEL_PRINT` 時觸發。

### SSH 鎖定風險 {#ssh-lockout}

- 切換至 `pubkey_only` 模式（`#937`）前，請確認現有 root SSH 登入正常，且公鑰已持續保存。
- 關閉目前的 root 工作階段前，請在新的終端機工作階段測試金鑰登入。
- 確認需要 `Reset Extended to Defaults` 時，仍可透過 HTTP 存取[韌體設定](firmware_config.md)。

### 顯示器 {#display}

- 讓原廠觸控螢幕多次進入睡眠並喚醒，確認實體 LCD 能恢復，沒有黑畫面 DRM/IOMMU 錯誤（`#896`）。
- 確認實體背光開啟及關閉時，[遠端螢幕存取](remote_screen.md)（`/screen/stream`、`#827`）都能顯示並更新畫面。
- 測試 HelixScreen 時，請在重新啟動與閒置期間監控 Moonraker 和 Klipper 連線狀態（`#1012`、`#1021`），並將 `[camera] internal` 保持為 `paxx12` 或 `snapmaker`，使 `lmd` 能啟動。

### 線材識別 {#filament-identity}

- 確認開機及 Klipper 重新啟動後，四個進料槽都能偵測原廠 Snapmaker 標籤與 OpenRFID 標籤（`#1025`），並檢查實體支架順序及交換行為（`#942`）。
- 驗證 Snapmaker 子類型解碼（`#999` 代碼 9–18、`Gradient` = 19，以及未知子類型回退至 `Basic`）。
- 若使用 Spoolman，請驗證 14 天卡片快取到期（`#1013`）、Spoolman 重新啟動後的復原（`#748`），以及已載入線軸的位置鏡像（`#987`）。
