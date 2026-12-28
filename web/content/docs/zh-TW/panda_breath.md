---
title: "DragonBreath 與 Panda Breath 腔體加熱器"
---

# 腔室加熱器 {#chamber-heater}

Snapmaker U1 可透過 Klipper 驅動外接腔體加熱器，使用 [BIQU Panda Breath](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation) 控制板及以下兩種韌體之一：

- **[DragonBreath](#dragonbreath) — 建議使用。** 社群開放韌體，燒錄
  至 Panda Breath 控制板。此韌體持續由社群維護，具備裝置端安全機制，也是本韌體標準採用的方案。
- **[Panda Breath](#panda-breath)。** BIQU 原廠韌體，透過其
  WebSocket API 控制。

兩者皆使用 300 W PTC 腔體加熱器與 HEPA／活性碳空氣過濾，且在 Klipper 中皆呈現為標準 `heater_generic`，因此切片軟體的腔體溫度命令（`M141`/`M191`）可直接運作。**同一時間只能啟用其中一種。**

如果已持有 Panda Breath，可透過無需 USB 的[遷移程序](#migrating-from-panda-breath-no-usb)，經 Wi-Fi 將其轉換為 DragonBreath。

## 風險與保固 {#risks-and-warranty}

> 以下事項適用於**任一種**腔體加熱器，原因是在 U1 上使用高溫
> 腔體，與特定裝置無關。

### 保固 {#warranty}

安裝及使用腔體加熱器會大幅提高外殼內持續運作溫度。這會使電子元件、馬達及其他元件在超出額定條件下加速磨損。高溫應力造成的損壞不太可能包含在保固範圍內。**使用風險由您自行承擔。**

### 主機板過熱 {#motherboard-overheating}

U1 主機板沒有足夠的散熱餘裕來長時間承受較高腔體溫度。已有主機板過熱導致列印中途失敗的紀錄。RK3562 主處理器在 85 °C 開始因溫度降頻，使 Klipper 即時效能下降，並造成移動或通訊錯誤。

**使用腔體加熱器前，必須為主機板加裝主動散熱。**

MakerWorld 上提供的可列印散熱方案：

- [Snapmaker U1 MCU Mainboard Cooler Fan Holder](https://makerworld.com/pl/models/2396929-snapmaker-u1-mcu-mainboard-cooler-fanholder) — 涵蓋整片主機板，包括 RK3562 主處理器（**建議使用**）。
- [Cooling of drivers on Snapmaker U1 (6015)](https://makerworld.com/pl/models/2464667-cooling-of-drivers-on-snapmaker-u1-6015) — 僅冷卻步進驅動器，**未**涵蓋 RK3562 主處理器，單獨使用不足。

另請參閱：[Quick overview on fan mods applied for Snapmaker U1](https://www.reddit.com/r/SnapmakerU1/comments/1tlk27r/quick_overview_on_fan_mods_applied_for_snapmaker/) — 討論其他風扇改裝方法的社群文章（尚待評估）。

---

# DragonBreath {#dragonbreath}

[DragonBreath](https://github.com/plastikman/DragonBreath) 是 Panda Breath 控制板的社群開放韌體。它驅動相同的 PTC 加熱器和過濾鼓風機，新增裝置端安全機制（感測器檢查、目標值限制、加熱元件降功率、過溫關閉、冷卻氣流及通訊看門狗），並以 `heater_generic` 與 Klipper 整合。

> ⚠️ **安全注意事項。** DragonBreath 驅動**市電供電**的加熱器，且**不提供
> 保固**。故障可能導致過熱、火災或損壞。使用風險由您自行承擔，
> 並且**絕不可在無人看管時運作。** 必須加裝主機板散熱，請參閱
> [風險與保固](#risks-and-warranty)。

## 事前準備 {#prerequisites}

1. **安裝主機板散熱** — 請參閱[風險與保固](#risks-and-warranty)。
2. 一塊**已燒錄 DragonBreath 韌體並完成網路設定**的 Panda Breath 控制板 —
   請參閱[裝置設定](#device-setup)，或[遷移](#migrating-from-panda-breath-no-usb)現有 Panda Breath。
3. 為 DragonBreath 裝置設定**靜態 DHCP 租約** — Klipper 每次列印都透過 IP
   位址連線，因此 IP 不可變更。

## 啟用 {#enabling}

在 `http://<printer-ip>/firmware-config/` 的韌體設定網頁介面中，開啟**整合 → PandaBreath / DragonBreath 腔體加熱器**，並選擇 **DragonBreath（建議）**。

系統會要求您：

- 閱讀警告並輸入 **`I UNDERSTAND`** 接受，以及
- 輸入 DragonBreath 裝置的 **IP 位址**。

啟用時會寫入 Klipper 設定並重新啟動 Klipper。此操作**不會**更動裝置：DragonBreath 自行維持與印表機的連線（參閱[使用方式](#usage)），因此裝置必須事先燒錄並完成設定。

> 如果目前已啟用 Panda Breath，兩者互斥，請先將
> 設定改為**停用**，或使用
> [遷移至 DragonBreath](#migrating-from-panda-breath-no-usb)。

![DragonBreath 腔體加熱器設定](screenshots/dragonbreath-setting.png)

## 從 Panda Breath 遷移（無需 USB） {#migrating-from-panda-breath-no-usb}

如果已設定 Panda Breath，韌體設定提供**遷移至 DragonBreath**動作，可透過 Wi-Fi 轉換，無需 USB 或手動燒錄：

1. 它會將隨附的 DragonBreath 韌體燒錄至控制板的**非作用中** OTA 插槽，
   並重新啟動至該插槽。原廠韌體保留在另一插槽，因此變更**可以還原**。
2. 首次開機時會從原廠設定**沿用** Wi-Fi 和 Moonraker 設定，
   因此裝置可重新加入網路，無須重新設定。
3. 系統會移除 Panda 綁定，並寫入 DragonBreath Klipper 設定
   取代之。

![遷移至 DragonBreath](screenshots/dragonbreath-migrate.png)

若要還原，請讓裝置重新啟動至原廠插槽：在裝置上選擇**設定 → 維護 → 啟動非作用中插槽**（在下一次 DragonBreath 韌體更新覆寫該插槽前有效）。

## 裝置設定 {#device-setup}

如果不進行遷移，請直接設定裝置：

1. **燒錄 DragonBreath。** 在 Panda Breath **原廠**網頁介面中，開啟**韌體
   更新**，並上傳從 [DragonBreath 發行版本](https://github.com/plastikman/DragonBreath/releases)取得的 `dragonbreath-<version>.bin`。原廠韌體會將其寫入非作用中插槽並重新啟動至該插槽。
2. **Wi-Fi。** DragonBreath 首次開機時會從原廠設定沿用 Wi-Fi
   憑證。如果無法加入網路（例如網路已變更），裝置會啟動存取點 **`DragonBreath_XXXX`**（密碼 **`987654321`**）；連線後設定頁面會自動開啟，也可瀏覽至 `http://192.168.4.1`。
3. **控制來源。** 在裝置的 **`/setup`** 頁面（存取點入口網站也有）中，將
   **Control source** 設為 **Klipper / Moonraker**（預設值），並輸入印表機的 Moonraker 主機。此項只能選擇一個來源，其他來源（Bambu、Home Assistant、Klipper-MQTT）互斥。
4. **靜態 DHCP。** 保留裝置的 IP 位址；Klipper 每次列印都透過 IP
   連線。

完整裝置文件請參閱 [DragonBreath 儲存庫](https://github.com/plastikman/DragonBreath)。

## 設定檔 {#configuration-file}

啟用時會寫入由您管理的連線設定：

```
/home/lava/printer_data/config/extended/klipper/dragonbreath.cfg
```

在 Fluidd/Mainsail 中或透過 SSH 編輯以變更 IP 或連接埠，然後重新啟動 Klipper：

```ini
[dragonbreath]
host: 192.168.1.100
#port: 80
#token: web
```

- 只有在裝置上設定**控制權杖**時才需要 `token`（儲存於
  裝置的 NVS）；Klipper 會將它作為 `X-DragonBreath-Auth` 標頭傳送。除非已設定權杖，否則請保留註解。
- 加熱器本身定義於**韌體管理**的檔案
  （`dragonbreath_heater.cfg`）中，並自動包含。**請勿編輯該檔案**，韌體升級時會覆寫。它將可設定的腔體目標溫度限制為 **70 °C**，這是 DragonBreath 韌體強制執行的硬性上限。

## 使用方式 {#usage}

DragonBreath 在 Fluidd/Mainsail 中顯示為腔體加熱器（`heater_generic dragonbreath`）及過濾開關。使用標準 G-code：

| 命令 | 效果 |
|---------|--------|
| `M141 S45` | 將腔體目標溫度設為 45 °C |
| `M191 S45` | 將腔體目標溫度設為 45 °C 並等待達到目標 |
| `M141 S0` | 關閉腔體加熱 |

在切片軟體中照常設定線材設定檔的腔體溫度，起始 G-code 中的 `M141`/`M191` 命令會自動處理。起始巨集範例、熱床與腔體順序及 OrcaSlicer 命令順序陷阱，請參閱[使用腔體加熱器](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md)。

**過濾鼓風機。** 鼓風機是簡單的開關輸出（`output_pin dragonbreath_filter`），使用 `SET_PIN PIN=dragonbreath_filter VALUE=1`（開）／`VALUE=0`（關）控制。基於安全考量，裝置在加熱或冷卻期間會拒絕**開啟**鼓風機；隨時都可**關閉**。

**控制方式。** 沒有獨立的自動／手動模式。Klipper 傳送目標值並與裝置維持心跳「租約」；DragonBreath 在自己的控制器上自主維持該目標，並在 **Klipper 停止或當機時鎖定關閉加熱器**（通訊看門狗）。腔體依切片軟體／巨集命令運作，裝置提供備援安全機制。

### 原生命令 {#native-command}

| 命令 | 說明 |
|---------|-------------|
| `DRAGONBREATH_RESET` | 清除已鎖定的 DragonBreath 裝置故障 |

## 停用 {#disabling}

將**整合 → PandaBreath / DragonBreath 腔體加熱器**設為**停用**。Klipper 設定會被移除，Klipper 會重新啟動。此操作不會還原裝置韌體，如何將控制板啟動回原廠韌體請參閱[從 Panda Breath 遷移](#migrating-from-panda-breath-no-usb)。

## 疑難排解 {#troubleshooting}

**Klipper 顯示加熱器錯誤／`verify_heater` 失敗。** DragonBreath 加熱較慢，溫度回報精度為 1 °C；受管理的設定已採用較寬鬆的 `verify_heater` 時間範圍。如果仍觸發錯誤，請檢查印表機與裝置之間的 Wi-Fi。

**無法連線至裝置。** 設定靜態 DHCP 租約，並在 `dragonbreath.cfg` 中使用 IP 位址；mDNS 可能不可靠。

**加熱器在列印中途鎖定關閉。** 若 Klipper 連線停止通訊，裝置會關閉加熱器（通訊看門狗）。檢查 Wi-Fi 穩定性，然後使用 `DRAGONBREATH_RESET` 清除鎖定的故障。

**無法登入／失去網路連線。** 在裝置上按住**電源 + 自動 5 秒**，清除網路和設定並返回設定存取點。韌體不受影響，加熱器會關閉。

**長時間高溫列印時列印失敗或印表機重新啟動。** 這是主機板過熱的症狀。請參閱[主機板過熱](#motherboard-overheating)。

---

# Panda Breath {#panda-breath}

整合執行**原廠**韌體的 [BIQU Panda Breath](https://biqu.equipment/products/biqu-panda-breath-smart-air-filtration-and-heating-system-with-precise-temperature-regulation)。此韌體逆向分析 Panda Breath WebSocket API，並將裝置呈現為標準 Klipper `heater_generic`，因此切片軟體的腔體溫度命令（`M141`/`M191`）可直接運作。

> 如果正在設定新裝置或希望使用持續維護的方案，請改用
> [DragonBreath](#dragonbreath)。

## 事前準備 {#prerequisites-1}

1. **安裝主機板散熱** — 請參閱[風險與保固](#risks-and-warranty)。
2. 執行韌體 **v1.0.3 或 v1.0.4** 的 Panda Breath 裝置。（v1.0.4 只新增
   選用的 Home Assistant MQTT 介面；此整合使用的 WebSocket 控制方式沒有變更，因此兩個版本在此的運作相同。）
3. 在路由器上為印表機和 Panda Breath 裝置都設定
   **靜態 DHCP 租約**。設定期間印表機 IP 會寫入 Panda Breath 裝置，重新開機後不可變更。Klipper 每次列印都透過 IP 位址連線至 Panda Breath。
4. 啟用前請將 Panda Breath 斷電再通電，並等待至少 5 秒。

## 啟用 {#enabling-1}

在韌體設定網頁介面的**整合 → PandaBreath / DragonBreath 腔體加熱器 → Panda Breath**下啟用。

設定期間，網頁介面會要求輸入 Panda Breath IP 位址，並自動將裝置綁定至印表機。

Panda 自動模式先在 Klipper 控制下將腔體加熱至目標溫度，再將保溫及冷卻交給 Panda 原生自動模式（需要裝置韌體 v1.0.3 或 v1.0.4）。舊版純 `heater_generic` **手動模式**仍然存在但已隱藏：若列印中途失去裝置或網路連線，安全性較低，因此不建議使用。

## 設定檔 {#configuration-file-1}

啟用後，設定檔會放置於：

```
/home/lava/printer_data/config/extended/klipper/panda_breath.cfg
```

若要變更 IP 位址或連接埠，請直接在 Fluidd/Mainsail 中或透過 SSH 編輯該檔案：

```ini
[panda_breath]
host: 192.168.1.100
port: 80
```

儲存後重新啟動 Klipper。

## 使用方式 {#usage-1}

啟用後，Panda Breath 會在 Fluidd/Mainsail 中顯示為腔體加熱器。使用標準 G-code 命令控制：

| 命令 | 效果 |
|---------|--------|
| `M141 S45` | 將腔體目標溫度設為 45 °C |
| `M191 S45` | 將腔體目標溫度設為 45 °C 並等待達到目標 |
| `M141 S0` | 關閉腔體加熱 |

在切片軟體中照常設定線材設定檔的腔體溫度，起始 G-code 中的 `M141`/`M191` 命令會自動處理。

### 同時加熱熱床與腔體 {#heating-the-bed-and-chamber-together}

若要在腔體加熱時使用熱床，請在機器起始 G-code 中先啟動熱床，再使用不會等待的 `M141` 設定腔體目標溫度：

```gcode
M140 S{bed_temperature_initial_layer_single}
M141 S{overall_chamber_temperature}
```

`overall_chamber_temperature` 是 OrcaSlicer 的腔體溫度佔位符。`M191` 會等待，因此在腔體達到溫度前不會執行後續命令。如果 G-code 在這些行之前有 `M191`，那是切片軟體加入的：請關閉線材設定檔中的腔體溫度控制選項，否則熱床會保持關閉直到腔體達到溫度。

### 等待冷卻 {#waiting-for-cool-down}

若列印開始時腔體溫度高於目標值，`M191` 會等待冷卻。若要立即開始，請在韌體設定中將**整合 → Panda Breath 冷卻等待**設為**停用**。啟用 Panda Breath 時會顯示此設定。等待腔體升溫的行為不變。

PLA 等材料在高溫腔體中可能軟化並堵塞，因此若在加熱列印後列印這些材料，請保持等待功能啟用。

### 原生命令 {#native-commands}

可使用其他命令直接控制裝置：

| 命令 | 參數 | 說明 |
|---------|-----------|-------------|
| `PANDA_BREATH_AUTO` | `ENABLE=1/0 TARGET=<°C>` | 啟用／停用 Panda 原生自動模式 |
| `PANDA_BREATH_DRY_RUN` | `TARGET=<°C> DURATION=<min>` | 啟動原生線材乾燥週期 |
| `PANDA_BREATH_DRY_STOP` | — | 停止進行中的乾燥週期 |

## 停用 {#disabling-1}

透過**整合 → PandaBreath / DragonBreath 腔體加熱器 → 停用**來停用。裝置會自動解除與印表機的綁定，設定檔也會移除。

## 疑難排解 {#troubleshooting-1}

**Klipper 顯示加熱器錯誤／verify_heater 失敗**

Panda Breath 是加熱較慢的外接加熱器，溫度回報精度為 1 °C。預設 `verify_heater` 設定使用較長的增益檢查與錯誤時間範圍，避免誤判。如果仍發生錯誤，請檢查印表機與 Panda Breath 裝置之間的 WiFi 連線。

**無法在 `PandaBreath.local` 連線至裝置**

mDNS 解析可能不可靠。設定靜態 DHCP 租約，並在 `panda_breath.cfg` 中直接使用 IP 位址。

**長時間高溫列印時列印失敗或印表機重新啟動**

這是主機板過熱的症狀。散熱方案請參閱[主機板過熱](#motherboard-overheating)。

---

## 相關文件 {#related-documentation}

- [韌體設定](firmware_config.md) — 在網頁介面的整合項目下啟用腔體加熱器
- [Klipper 和 Moonraker 自訂包含檔](klipper_includes.md) — 進一步自訂產生的 `dragonbreath.cfg` / `panda_breath.cfg`
- [DragonBreath](https://github.com/plastikman/DragonBreath) — 裝置韌體、安全機制與設定
- [使用腔體加熱器](https://github.com/plastikman/DragonBreath/blob/main/docs/USING_THE_HEATER.md) — 控制流程與切片軟體起始 G-code 指引
