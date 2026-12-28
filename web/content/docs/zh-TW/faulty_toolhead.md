---
title: "故障工具頭略過"
---

# 故障工具頭略過 {#faulty-toolhead-bypass}

此韌體為工具頭損壞的 Snapmaker U1 印表機新增兩個韌體設定復原選項：

- **旁路熱敏電阻**：適用於錯誤 `0003-0523-0000-0002`，當工具頭的
  MCU 仍運作並透過 USB 通訊，但熱敏電阻故障時。依據 Snapmaker 官方指南：https://wiki.snapmaker.com/en/snapmaker_u1/troubleshooting/bypass_a_faulty_toolhead
- **旁路 MCU（已斷線）**：適用於工具頭 MCU 本身故障或
  USB 線完全斷開，導致 Klipper 完全無法與其通訊。原廠 Klipper 會將此視為整台印表機的致命錯誤；若沒有此旁路，一塊故障的工具頭控制板會使四個工具頭全部無法使用。它將該工具頭的 `[mcu]` 指向軟體模擬器（參閱[工具頭 MCU 模擬器](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md)）而非實體控制板，讓 Klipper 仍可啟動。

## 警告 {#warning}

兩種旁路僅用於讓印表機啟動並繼續使用其餘工具頭，直到損壞的零件更換或重新連接為止。

- **旁路熱敏電阻**：啟用旁路時，請勿使用故障工具頭
  加熱或列印。
- **旁路 MCU（已斷線）**：啟用此旁路時，工具頭的步進馬達和加熱器
  完全停用，無法移動、擠出或加熱，並非僅「不要用它加熱」。**啟用前，請將工具頭放入停靠座或從印表機移除。啟用此旁路後，Klipper 始終將其讀取為已停靠。**
- 修復完成後請再次停用旁路。

## 設定 {#configure}

1. 在印表機螢幕上啟用進階模式。
2. 開啟 `http://<printer-ip>/firmware-config/`。
3. 前往**設定 -> 疑難排解**。
4. 使用每個受影響工具頭的設定列：
   `Faulty Toolhead 1`、`Faulty Toolhead 2`、`Faulty Toolhead 3` 或 `Faulty Toolhead 4`。
5. 將該列從**正常**改為**旁路熱敏電阻**（MCU 正常、
   熱敏電阻故障）或**旁路 MCU（已斷線）**（MCU 故障或線材拔除）。
6. 韌體設定會自動重新啟動工具頭模擬器（若適用）和
   Klipper。

更換故障零件後，將每個受影響工具頭的設定列改回**正常**，即可撤銷旁路。

## 旁路熱敏電阻的變更內容 {#what-bypass-thermistor-changes}

對選定工具頭，覆寫設定會：

- 將擠出機溫度 `sensor_pin` 重新對應至 `PC5`
- 將擠出機 `max_temp` 提高至 `999`
- 將擠出機 `max_power` 設為 `0.000001`，因為 Klipper 拒絕 `0`
- 將對應的噴嘴冷卻風扇 `heater_temp` 設為 `999`
- 將對應的噴嘴冷卻風扇 `fan_speed` 設為 `0`
- 將最後一個 `stepped_temp_table` 項目從 `260, 0.9` 改為 `260, 0`

工具頭對應：

- 工具頭 1 -> `[extruder]` 和 `[heater_fan e0_nozzle_fan]`
- 工具頭 2 -> `[extruder1]` 和 `[heater_fan e1_nozzle_fan]`
- 工具頭 3 -> `[extruder2]` 和 `[heater_fan e2_nozzle_fan]`
- 工具頭 4 -> `[extruder3]` 和 `[heater_fan e3_nozzle_fan]`

## 旁路 MCU（已斷線）的變更內容 {#what-bypass-mcu-disconnected-changes}

對選定工具頭，覆寫設定會：

- 將 `[mcu eN]` 的 `serial` 改為指向虛擬 MCU 模擬器程序，
  而非（缺失的）實體 USB 序列裝置
- 將 `[park_detector extruderN]` 的停靠感測器 `pin` 改為指向模擬器，
  因此即使工具頭已從印表機實際移除，讀取結果仍為已停靠（避免「Toolhead Swapping Anomaly ... detached」錯誤）
- 將擠出機 `max_temp` 提高至 `999`
- 將擠出機 `max_power` 設為 `0.000001`，因為 Klipper 拒絕 `0`
- 將對應的噴嘴冷卻風扇 `heater_temp` 設為 `999`
- 將對應的噴嘴冷卻風扇 `fan_speed` 設為 `0`
- 將最後一個 `stepped_temp_table` 項目從 `260, 0.9` 改為 `260, 0`

工具頭對應：

- 工具頭 1 -> `[mcu e0]`、`[extruder]`、`[heater_fan e0_nozzle_fan]`
- 工具頭 2 -> `[mcu e1]`、`[extruder1]`、`[heater_fan e1_nozzle_fan]`
- 工具頭 3 -> `[mcu e2]`、`[extruder2]`、`[heater_fan e2_nozzle_fan]`
- 工具頭 4 -> `[mcu e3]`、`[extruder3]`、`[heater_fan e3_nozzle_fan]`

模擬器本身的運作方式請參閱[工具頭 MCU 模擬器](../overlays/firmware-extended/41-feature-toolhead-mcu-simulator/README.md)。

## 實作說明 {#implementation-note}

根據官方指南及原廠 U1 `printer.cfg` 推論：

- 官方指南指出應將溫度感測器接腳後綴改為 `PC5`。
- 原廠 U1 設定使用各工具頭的 MCU 接腳名稱（`e0:PA2`、`e1:PA2`、
  `e2:PA2`, `e3:PA2`).
- 因此此韌體針對選定工具頭將重新對應實作為 `e0:PC5`、`e1:PC5`、
  `e2:PC5` 或 `e3:PC5`。

使用中的覆寫設定安裝於：

```text
/oem/printer_data/config/extended/klipper/
```

檔名模式：

- `faulty_toolhead1.cfg` / `faulty_toolhead1_mcu.cfg`
- `faulty_toolhead2.cfg` / `faulty_toolhead2_mcu.cfg`
- `faulty_toolhead3.cfg` / `faulty_toolhead3_mcu.cfg`
- `faulty_toolhead4.cfg` / `faulty_toolhead4_mcu.cfg`

每個工具頭一次只能有一個使用中的覆寫設定；在**旁路熱敏電阻**和<strong>旁路 MCU（已斷線）</strong>之間切換時，會移除另一個覆寫設定的標記檔。不同工具頭可同時啟用不同的旁路。
