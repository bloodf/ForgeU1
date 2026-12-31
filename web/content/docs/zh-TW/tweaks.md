---
title: "Klipper 微調"
---

# Klipper 微調 {#klipper-tweaks}

適用於 Klipper 設定和印表機功能的進階實驗性微調。這些設定透過[韌體設定](firmware_config.md)網頁介面配置。**加熱床類型**位於**設定 → Snapmaker 元件**，**逐件列印安全暫停**和**自適應網格物件處理**位於**設定 → 列印偏好設定**，本頁其餘設定位於**設定 → 微調**。列印進行中會封鎖重新啟動 Klipper 的設定。

> **警告**：這些實驗性功能可能修改底層印表機設定。請謹慎使用，啟用後仔細監控印表機。

## 使用 `gd32h757` 晶片的主機板 {#mainboards-with-the-gd32h757-chip}

部分印表機的主機板使用 `gd32h757` 晶片。這些印表機載入 `printer_v2.cfg` 而非 `printer.cfg`，並在不使用 TMC 驅動器的情況下驅動 X、Y 和 Z 馬達。若要確認，請在系統日誌中尋找 `Main MCU model:`。

在這些主機板上，**TMC AutoTune**、**TMC 降低電流**、**驅動器風扇增速**和**最高速度**會隱藏，因為它們是為 TMC 主機板設計。完整 AFC-Klipper-Add-On 也會隱藏。其他設定和您在 `extended/klipper/` 中的檔案照常運作。

`extended/klipper/` 中的檔案不得使用 `[tmc2240 stepper_x]`、`[tmc2240 stepper_y]` 或 `[tmc2209 stepper_z]`，否則 Klipper 無法啟動。若先前已有 `tmc_autotune.cfg`、`tmc_current.cfg` 或 `10_max_speed.cfg`，請將其刪除。

詳情請參閱[印表機版本](design/printer_versions.md)。

## TMC AutoTune {#tmc-autotune}

調整 X 和 Y TMC2240 步進驅動器的 SpreadCycle 斬波與延遲暫存器。

原廠 `2.2.0` 韌體以 SpreadCycle 模式運行 X 和 Y TMC2240 驅動器（未啟用 StealthChop 和 CoolStep 閾值），並在歸位後透過 `SET_TMC_FIELDS` 套用 `TOFF=5`、`TBL=1`、`HSTRT=7`、`HEND=8`、`TPFD=2` 和 `SLOPE_CONTROL=2`。由於 StealthChop（`driver_PWM_*`）和 CoolStep（`driver_SE*`）暫存器在原廠 SpreadCycle 模式下無作用，`tmc_autotune.cfg` 省略這些暫存器，僅保留有效的 SpreadCycle 參數（`driver_TOFF`、`driver_HSTRT`、`driver_HEND: 9`、`driver_TBL`、`driver_TPFD`、`driver_MULTISTEP_FILT`、`driver_IHOLDDELAY` 和 `driver_IRUNDELAY`）。

**功能：**
- 將 `stepper_x` 和 `stepper_y` 的 `driver_HEND` 從原廠 `8` 提高至 `9`（歸位後的 `SET_TMC_FIELDS` 巨集也會採用）
- 設定 `driver_MULTISTEP_FILT: True`、`driver_IHOLDDELAY: 12` 和 `driver_IRUNDELAY: 0`
- 保留原廠 `driver_TOFF: 5`、`driver_HSTRT: 7`、`driver_TBL: 1` 和 `driver_TPFD: 2`

**風險：**
- 可能改變馬達共振或使馬達溫度升高
- 高負載下可能導致扭力降低或跳步
- 變更會覆寫原廠預設值的底層驅動器參數

**建議：**
- 啟用或停用此微調後，重新執行馬達振動補償（輸入整形器 / `SHAPER_CALIBRATE`）
- 首次使用時監控馬達溫度
- 正式工作前先以簡單列印測試
- 發生問題時改回停用

**設定：** 在韌體設定網頁介面的**設定 → 微調 → TMC AutoTune**下配置。列印進行中會封鎖。

## 驅動器風扇增速 {#driver-fan-boost}

**設定 → 微調 → 驅動器風扇增速**預設關閉。在 TMC2240 主機板上，此功能允許 X 和 Y 驅動器溫度提高電源風扇轉速。溫度較高的驅動器在 55 °C 時設定 40% 最低轉速，並在 75 °C 時提高至 100%。低於 52 °C 或兩個驅動器溫度皆無法取得時，最低轉速限制會解除。原廠噴嘴規則仍可要求更高轉速。

在 Klipper 主控台執行 `DRIVER_FAN_STATUS`，查看兩個溫度、增速和電源風扇轉速。驅動器溫度高時，風扇運轉聲可能變大。

## TMC 降低電流 {#tmc-reduced-current}

將 X 和 Y 軸步進馬達運行電流從 1.2A 降至 1.0A。

**功能：**
- 將 X 和 Y 軸馬達電流降至 1.0A
- 降低馬達發熱
- 降低馬達運轉噪音

**風險：**
- 高負載或快速移動時可能跳步
- 要求較高的列印可能發生層移
- 高加速度下可能降低定位精度

**建議：**
- 啟用或停用此微調後，重新執行馬達振動補償（輸入整形器 / `SHAPER_CALIBRATE`）
- 啟用後監控列印品質
- 注意層移或定位問題
- 發生移動問題時請停用

**設定：** 在韌體設定網頁介面的**設定 → 微調 → TMC 降低電流**下配置。列印進行中會封鎖。

## 最高速度 {#max-speed}

提高 XY 移動限制並加快工具切換。僅變更移動設定，不變更步進驅動器暫存器，因此不影響無感測器歸位。

兩個等級均使印表機超過 Snapmaker 出廠的移動限制運行；下表的 `Stock` 欄是額定設定，其右側所有數值均超出機器規格。這些數值經社群測試，未經廠商驗證，額外速度會增加磨損。

數值來自 [@JNP-1](https://github.com/JNP-1/Snapmaker-U1-Config)。

**兩個等級：**

| | 原廠 | 平衡 | 積極 |
|---|---|---|---|
| XY 最高速度 | 500 mm/s | 600 mm/s | 750 mm/s |
| 最大加速度 | 20000 mm/s² | 22000 mm/s² | 25000 mm/s² |
| 工具切換速度 | 400 mm/s | 550 mm/s | 700 mm/s |
| 慢速進入停靠座速度 | 60 mm/s | 40 mm/s | 60 mm/s |
| 停靠抓取速度 | 10 mm/s | 30 mm/s | 50 mm/s |
| 工具切換加速度 | 5000 mm/s² | 12000 mm/s² | 25000 mm/s² |

**如何選擇：** 先使用 `Balanced`，只有在工具切換穩定後才改用 `Aggressive`。`Balanced` 的進入停靠座速度刻意低於原廠；此移動距離很短，因此接近停靠座時稍慢是預期行為，並非退化。

**要求：**
- 停靠座位置已正確校準
- 皮帶張力正確
- 已為印表機校準輸入整形器（執行 `SHAPER_CALIBRATE`）
- 原廠設定下的工具切換已穩定

**風險：**
- 印表機超過額定限制運行會加速磨損
- 停靠座位置不正確時可能撞上工具停靠座
- 高負載下可能層移和跳步
- 驅動器與馬達溫度較高
- 輸入整形器未校準時可能出現振紋及其他品質瑕疵

**建議：**
- 啟用前完整校準印表機
- 從 `Balanced` 和小型測試列印開始，並觀察前幾次工具切換
- 若發現停靠座對位問題或層移，請停用

**注意：** 此微調無法與 [TMC 降低電流](#tmc-reduced-current)併用，因為 X/Y 馬達以 1.0A 搭配這些提高的速度限制尚未經過測試。韌體設定會拒絕此組合並提示先停用哪項微調。[TMC AutoTune](#tmc-autotune) 可與最高速度並用；兩者已不再變更任何共同設定。

**設定：** 此功能**只能**透過韌體設定網頁介面設定，不支援手動設定。

## 加熱床類型 {#heated-bed-type}

選擇已安裝熱床的設定。預設為 `Stock`；只有安裝該熱床時才選擇 `R3men Graphite Bed`。

**功能：**
- 套用 R3men 熱敏電阻定義和熱床加熱器設定，包括 120°C 的最高溫度
- 將 Z 軸限位和最大位置設為 265 mm，並將停放移動限制在 260.5 mm
- 變更選項後重新啟動 Klipper

**熱敏電阻說明：** 原廠和 R3men 熱床都使用標準 100K NTC 熱敏電阻。R3men 設定使用不同的 beta 值（`4157.62`）刻意造成溫度測量偏移，因此熱床實際溫度高於顯示值。R3men 加入此偏移以協助熱床四角達到目標溫度，並在其[安裝說明](https://www.r3men.com/products/graphite-heated-bed-for-snapmaker-u1)中公布此數值。依原廠感測器表計算：

| 顯示溫度 | 實際溫度 |
|-------|--------|
| 50°C | 51.5°C |
| 60°C | 62.2°C |
| 80°C | 82.9°C |
| 100°C | 103.7°C |
| 120°C（上限） | 123.9°C |

R3men 指定此熱床最高可達 130°C。選用 R3men 設定並非必要，但選用後會設定 `sensor_type: R3men_bed`，需要 R3men 熱敏電阻定義。R3men 選項也會變更上述加熱器和 Z 軸設定。

若要保留其他 R3men 設定，但不使用 beta 值偏移：
1. 在韌體設定中選擇 `R3men Graphite Bed`
2. 在 Fluidd 或 Mainsail 中開啟 `extended/klipper/r3men_bed.cfg`
3. 將 `sensor_type: R3men_bed` 替換為 `sensor_type: Generic 3950`
4. 儲存檔案並重新啟動 Klipper

`Generic 3950` 是 Klipper 內建的熱敏電阻類型，不需要自訂定義。韌體設定無法單獨選擇熱敏電阻：再次選擇 `R3men Graphite Bed` 會覆寫檔案並還原 `sensor_type: R3men_bed`，必要時請重新編輯。

**風險：**
- 對其他熱床選擇 R3men 設定，會將加熱器和 Z 軸設成不符合硬體的設定
- 錯誤的加熱器或 Z 軸設定可能導致不安全的加熱或移動

**建議：**
- 在切片軟體的印表機設定中將**可列印高度**設為 260.5 mm。R3men 熱床較厚，Z 軸可用行程較短
- 選擇前確認已安裝 R3men 石墨熱床
- 首次加熱熱床及移動 Z 軸時，請仔細監看印表機
- 裝回原廠熱床時，請先選擇 `Stock` 再加熱或歸位。在此之前，120°C 上限、溫度偏移及 265 mm Z 軸高度仍會生效

**設定：** 在韌體設定網頁介面的**設定 → Snapmaker 元件 → 熱床類型**下選擇已安裝的熱床，並確認警告。Klipper 會重新啟動以套用選項。

## 逐件列印安全暫停 {#print-by-object-safe-pause}

暫停或繼續逐物件列印工作時，防止工具頭撞上較高的已完成物件。

**功能：**
- 在 `PRINT_START` 中將 `INNER_PAUSE.max_printed_z` 重設為 `0.0`
- 每當目前 Z 高度超過儲存值時，在 `SET_PRINT_STATS_INFO` 中單調更新 `max_printed_z`，因此切片軟體對每個物件重設 `CURRENT_LAYER` 時不會清除追蹤的高度
- 暫停時降低熱床，下降距離取原廠的 5 mm 或避開 `max_printed_z` 加上設定間隙（預設 `2.0` mm 或 `5.0` mm）所需距離中的較大值，最高不超過 `move_z_max_heigh`
- 繼續時將 `XY_FIRST=1` 傳給 `RESUME_BASE`，使工具頭先水平移到目前物件上方，再升起熱床
- 設為 `Disabled` 時，略過 `INNER_PAUSE` 中的額外 Z 軸間隙及 `INNER_RESUME` 中的 `XY_FIRST=1`，以還原原廠暫停和繼續行為

**選項：**
- `Enabled — 2 mm clearance`（預設）：在最高列印物件上方保留 2 mm 間隙
- `Enabled — 5 mm clearance`：在最高列印物件上方保留 5 mm 間隙
- `Disabled`：使用原廠暫停下降和繼續時斜向移動

**設定：** 在韌體設定網頁介面的**設定 → 列印偏好設定 → 逐物件列印安全暫停**下設定。列印進行中無法變更。

## Klipper 生命週期掛鉤 {#klipper-lifecycle-hooks}

透過 `print_hooks` Klipper 擴充功能（`RUN_PRINT_HOOKS`），執行以 `_PRINT_START_`、`_PRINT_END_` 和 `_CANCEL_PRINT_` 前綴註冊的自訂 `gcode_macro` 掛鉤。巨集範例請參閱 [Klipper 列印掛鉤](klipper_hooks.md)。

**功能：**
- 依巨集名稱的字母順序執行符合的掛鉤
- 每個掛鉤各有獨立的錯誤處理：若某個掛鉤失敗，錯誤會記錄並顯示於主控台，其餘掛鉤和呼叫巨集仍會繼續
- 在 `CANCEL_PRINT` 中的 `TURN_OFF_HEATERS` 之後執行 `_CANCEL_PRINT_` 掛鉤，確保執行取消掛鉤前已關閉加熱器
- 使用 `{% if 'print_hooks' in printer %}` 保護 `fluidd.cfg` 中的掛鉤呼叫，避免設定缺失時出現未知命令錯誤

**選項：**
- `Enabled (Error-Isolated)`（預設）：在 `extended/klipper/01_print_hooks.cfg` 中設定 `enabled: True`
- `Disabled`：在 `extended/klipper/01_print_hooks.cfg` 中設定 `enabled: False`，以略過所有生命週期掛鉤

**設定：** 在韌體設定網頁介面的**設定 → 調整 → Klipper 生命週期掛鉤**下設定。列印進行中無法變更。

## 自適應網格物件處理 {#object-processing-for-adaptive-mesh}

啟用 Moonraker 檔案管理員中的物件處理，以支援自適應網格功能。

**功能：**
- 處理 gcode 檔案以擷取物件資訊
- 為自適應網格調平產生邊界
- 允許逐物件列印設定與控制

**風險：**
- 大型 gcode 檔案（> 100MB）的處理時間可能非常長
- 上傳檔案可能延遲較久
- 使用 Snapmaker Orca 傳送列印工作時，進度可能長時間停在 100%
- 處理檔案時記憶體使用量高
- 可能延遲列印開始

**重要：**
- 只啟用此設定不足以使用自適應網格
- 還必須將切片軟體的起始 gcode 更新為使用：`BED_MESH_CALIBRATE ADAPTIVE=1`
- 這會指示 Klipper 只對物件列印區域建立網格

**建議：**
- **建議做法：** 在切片軟體設定中啟用 `Exclude Object`，而非此選項
- 切片軟體產生的物件標籤較可靠，且不需要伺服器端處理
- 只有切片軟體不支援排除物件時，才啟用 Moonraker 物件處理
- 若經常列印大型 gcode 檔案，請停用此功能
- 啟用後留意檔案上傳時間
- 若處理太慢，可考慮將大型模型拆成較小的列印工作

**設定：** 此功能**只能**透過韌體設定網頁介面設定，不支援手動設定。

## 強制自動熱床調平 {#force-auto-bed-leveling}

覆寫印表機的熱床網格校準偏好設定，使每次列印開始前都執行熱床網格校準。

- **強制完整網格**：每次列印前執行完整熱床網格校準（`extended/klipper/bed_leveling_force.cfg`）。
- **強制自適應網格**：只探測列印物件所覆蓋的區域（`extended/klipper/bed_leveling_adaptive_force.cfg`）。自適應網格需要在切片軟體中啟用**排除物件**，以便 Klipper 接收物件邊界資料；否則會改用完整網格。
- **停用**（預設）：遵循一般 Snapmaker 列印偏好設定。

在**設定 → 列印偏好設定 → 強制熱床網格校準**下設定。列印進行中無法變更。

## 強制縮時攝影 {#force-timelapse}

允許 `TIMELAPSE_START` 略過 Snapmaker 縮時攝影偏好設定，並在切片軟體呼叫縮時攝影巨集（`extended/klipper/timelapse_force.cfg`）時錄製縮時影片。

如果切片軟體提供兩種方式，傳統模式會在每次換層時拍照，平滑模式會先將列印頭移到停靠位置。強制錄影不會選擇拍攝方式，也不會補上缺少的巨集。

切片軟體的 G-code 必須呼叫 `TIMELAPSE_START`、`TIMELAPSE_TAKE_FRAME` 和 `TIMELAPSE_STOP`。

在**設定 → 列印偏好設定 → 強制縮時攝影**下設定（預設為 `disabled`）。列印進行中無法變更。

## 智慧流量校準 {#smart-flow-calibration}

對上次成功流量校準後，已載入線材未卸載、取出、編輯或重新指派的工具頭，略過列印前流量校準。

**功能：**
- 追蹤料道狀態和線材特徵（包括 `print_task_config` 上定義的 `filament_spool_id`，因此 SpoolLink 直接指派會使料道失效）
- 從 `_PRINT_START_SMART_FLOW` 及校準／預熱包裝程序內執行料道驗證，因此停用 Klipper 生命週期掛鉤時仍能運作
- 只有流量校準成功時才記錄料道有效（來自 `flow_calibrator.py` 的 `SUCCESS=1`），避免快取備援預設值
- 使用由 `klipper.d/20-smart-flow-vars.sh` 管理的獨立 `smart_flow_save_variables.cfg` 符號連結；若其他啟用中的設定（例如 `multiACE`）已定義 `[save_variables]`，則不再加入
- 提供 `SMART_FLOW_RESET` 和 `SMART_FLOW_MARK_VALID` 巨集，各自接受選用的 `EXTRUDER=0..3` 參數

**設定：** 在韌體設定網頁介面的**設定 → 列印偏好設定 → 智慧流量校準**下設定（預設為 `disabled`）。列印進行中無法變更。

## 快速噴嘴冷卻 {#fast-nozzle-cooldown}

在精確 Z 軸歸位前的最後噴嘴冷卻階段，使用實驗性的模型冷卻風扇輔助。在**設定 → 列印偏好設定 → 快速噴嘴冷卻**下啟用。預設為停用，列印期間無法變更此設定。

在切片軟體的起始 G-code 中，找出 `FINELY_CLEAN_NOZZLE_STAGE_2` 之後、精確 `G28 Z` 之前，最後一個作用中噴嘴的 `M109`。只將該等待命令替換為 `FAST_NOZZLE_COOLDOWN S=<temperature>`，並保留切片軟體的目標溫度。例如，將 `M109 S130` 替換為 `FAST_NOZZLE_COOLDOWN S=130`。保留兩個噴嘴清潔階段、輔助風扇命令，以及所有歸位和探測步驟。

此命令會在相同溫度下執行原廠 `M109` 等待。啟用設定時，它也會在冷卻期間運轉模型冷卻風扇，並在高於目標約 5 °C 時還原先前轉速。`[fast_nozzle_cooldown]` 設定選項 `settle_margin` 以 °C 設定此差值。保留其他 `M109` 命令，包括換工具及流量校準的等待命令。

## 排氣風扇控制 {#exhaust-fan-controls}

在腔體保溫模式期間，為淨化器排氣風扇新增選用的手動覆寫鎖定及最低風量控制。

**功能：**
- **排氣風扇手動鎖定**：腔體模式啟用期間，透過 `exhaust_fan`（包括 `0%`）或 `control/purifier` 發出的手動轉速命令會持續生效，直到模式恢復閒置、列印停止或執行 `SET_PURIFIER EXHAUST_LOCK=0`。若腔體達到臨界溫度，風扇仍會升至全速，且臨界溫度警報會暫停列印
- **排氣風扇最低轉速**：手動鎖定未啟用時，在預熱和熱腔模式下將排氣風扇維持在 `10%`、`20%` 或 `30%`，而非 `0%`

**設定：** 在**設定 → 列印偏好設定 → 排氣風扇手動鎖定**及**排氣風扇最低轉速**下設定（預設分別為 `disabled` 和 `0%`）。列印進行中無法變更。

## 列印開始步驟 {#print-start-steps}

OrcaSlicer 的 U1 設定檔會在列印開始時呼叫原廠韌體的三個指令。這些指令作用於本次列印使用的工具頭。印表機從檔案中讀取使用了哪些工具頭，因此無論從 OrcaSlicer、Fluidd、Mainsail、Snapmaker Orca 或觸控螢幕開始列印，指令的效果都相同。

| 指令 | 作用 |
|---|---|
| `SM_PRINT_CHECK_SWITCH_EXTRUDER` | 依序拾取每個工具頭一次，每個約 5 秒 |
| `SM_PRINT_AUTO_FEED` | 將已在進料器中但未到達工具頭的線材進料 |
| `SM_PRINT_PREEXTRUDE_FILAMENT` | 在工具頭首次使用時沖洗 20 mm 線材，每個約 15 秒 |

OrcaSlicer 的混合 `0.4+0.6 nozzle` 設定檔沒有這些指令。如需使用，請從 0.4 mm 設定檔複製起始 G-code 和換料 G-code。

每個指令在**設定 → 列印偏好設定**下都有對應設定，預設開啟。列印進行中無法變更。

| 設定 | 關閉後 |
|---|---|
| 列印開始時檢查工具頭 | 無法拾取的工具頭會在列印中首次使用時才顯現 |
| 列印開始時進料 | 列印會在首次使用未進料的工具頭時暫停。斷料後繼續列印時仍會裝載新料盤 |
| 首次使用時沖洗 | 每個工具頭最初的幾條線可能偏細 |

關閉沖洗後，噴嘴在列印前也不會為此加熱到列印溫度再降溫，該過程約需一分鐘。在第一個 `G28 Z` 之前擠出的起始 G-code 不會變更。

## 主機板溫度感測器 {#mainboard-temperature-sensor}

使用 Klipper 的 `temperature_host` 感測器新增 `[temperature_sensor Mainboard]` 項目，在儀表板顯示主處理器溫度。

- 限制：`0` 至 `100` °C（超過 `100` °C 時 Klipper 會關閉）
- 在**設定 → 調整 → 主機板溫度感測器**下設定（預設為 `disabled`）。列印進行中無法變更。

## Z 軸加速度 {#z-acceleration}

將原廠 `[printer] max_z_accel` 從 `500` mm/s² 覆寫為 `300`、`200` 或 `100` mm/s²，降低 Z 軸抬升噪音。

- 在**設定 → 調整 → Z 軸加速度**下設定（預設為 `stock`）。列印進行中無法變更。

## 閒置逾時 {#idle-timeout}

將原廠 `[idle_timeout] timeout` 從 `5` 分鐘（`300` 秒）覆寫為 `10`、`20`、`30` 或 `60` 分鐘（`600`、`1200`、`1800` 或 `3600` 秒）。

- 在**設定 → 調整 → 閒置逾時**下設定（預設為 `stock`）。列印進行中無法變更。

## 圓弧解析度 {#arc-resolution}

將原廠 `[gcode_arcs] resolution` 從 `0.5` mm 覆寫為 `0.1` mm，讓圓弧分段更精細（密集圓弧移動會稍微增加主機 CPU 使用量）。

- 在**設定 → 調整 → 圓弧解析度**下設定（預設為 `stock`）。列印進行中無法變更。

## 輸入整形器圖表 {#input-shaper-graphs}

啟用 `[resonance_tester] debug: 1`，使 `SHAPER_CALIBRATE` 和 `TEST_RESONANCES` 寫入整形器 CSV 摘要；若 Python 已安裝 `matplotlib`，也會產生 PNG 圖表。

- 啟用開關時會在 `python3` 中探查 `matplotlib`，並回報是否可輸出 PNG
- 包含 Klipper 修補程式 `14_resonance_tester_debug_shapers.patch`，使 `debug: 1` 不再於 `TEST_RESONANCES` 期間觸發 `TypeError` 關閉
- 在**設定 → 調整 → 輸入整形器圖表**下設定（預設為 `disabled`）。列印進行中無法變更。

## 設定方式 {#how-to-configure}

1. 開啟印表機網頁介面（Fluidd 或 Mainsail）
2. 在選單中前往**韌體設定**
3. 前往**設定 → 調整**
4. 為每項調整選擇所需選項
5. 如果出現警告對話框，請確認
6. Klipper 會自動重新啟動以套用變更

Klipper 重新啟動後，變更立即生效（不需要重新開機）。

## 技術細節 {#technical-details}

這些調整透過新增、更新或移除 `/oem/printer_data/config/extended/` 中的設定檔運作：
- `klipper/01_print_hooks.cfg` - Klipper 生命週期掛鉤啟用／停用設定（`[print_hooks]`）
- `klipper/pbo_safe_pause.cfg` - 逐物件列印安全暫停覆寫符號連結（`[gcode_macro _PBO_SAFE_PAUSE_CONFIG]`，預設 2 mm 時不存在）
- `klipper/smart_flow_calibration.cfg` 和 `klipper/smart_flow_save_variables.cfg` - 智慧流量校準巨集及受保護的 `[save_variables]` 符號連結
- `klipper/fast_nozzle_cooldown.cfg` - 為 `FAST_NOZZLE_COOLDOWN` 啟用風扇輔助
- `klipper/purifier_exhaust_manual_lock.cfg` 和 `klipper/purifier_exhaust_min_*.cfg` - 排氣風扇鎖定及最低轉速覆寫設定
- `klipper/host_temperature_sensor.cfg`、`klipper/z_accel_*.cfg`、`klipper/idle_timeout_*.cfg`、`klipper/gcode_arcs_fine.cfg`、`klipper/shaper_graphs.cfg` - 選用的 Klipper 調整
- `klipper/tmc_autotune.cfg` - TMC AutoTune SpreadCycle 參數
- `klipper/tmc_current.cfg` - 降低電流設定
- `klipper/10_max_speed.cfg` - 最高速度移動限制和工具切換速度（兩個等級都安裝至此檔案）
- `klipper/r3men_bed.cfg` - R3men 石墨熱床加熱器及 Z 軸設定
- `moonraker/object_processing.cfg` - Moonraker 物件處理設定
- `klipper/print_start_no_toolhead_check.cfg`, `print_start_no_load.cfg`, `print_start_no_purge.cfg` - 已關閉的列印開始步驟

這些檔案若存在，會由主印表機設定自動包含。手動變更可能被韌體設定介面覆寫。

R3men 熱敏電阻定義由韌體另行提供，並包含在 Klipper 設定中。
