---
title: "備用工具頭"
---

# 備用工具頭 {#backup-toolhead}

料捲卡住或用完時，使用另一個工具頭繼續列印。

原廠韌體只在料捲用完時自行切換，且只切換到相符的線材。料捲纏繞時，它會暫停並等待。本功能也能處理料捲纏繞，並讓您選擇其他顏色或品牌的備用線材。

此功能預設停用。

## 設定 {#setup}

1. 在觸控螢幕上開啟 **Auto-Refill** 與 **Air Printing Detection**
2. 裝入備用料捲，並在觸控螢幕上設定其線材
3. 在 Firmware Config 中開啟 **Snapmaker Components → Backup Toolhead** 並選擇模式

![Firmware Config 設定中的 Backup Toolhead](images/backup_toolhead_setting.png)

| 模式 | 作用 |
|---|---|
| Disabled | 原廠行為 |
| Automatic | 切換到品牌、類型與子類型相同的工具頭。優先使用相同顏色。僅在原廠自動續料設定允許時才使用其他顏色 |
| Touchscreen | 同上，並在沒有相同料捲時於觸控螢幕上詢問備用工具頭 |

## 在觸控螢幕上選擇 {#choosing-on-the-touchscreen}

圓圈中的數字是工具頭編號，顏色是其中裝載的線材顏色。文字使用觸控螢幕上所選的語言。

![兩個工具頭正在列印，並各自選定了備用工具頭](images/backup_toolhead_start.png)

- **開始列印時**，每一列顯示一個參與列印的工具頭，以及可以接替它的工具頭。如果某個已被標記，則不需點按即由它接替：原廠自動續料會選擇它。點按可確認或選擇其他工具頭。列印不會等待回答，問題會在一分鐘後關閉。如果某工具頭已裝有相同料捲作為備用，則不會詢問
- **暫停列印時**，其他工具頭會在 20 秒內供您選擇。點按其中一個即用它繼續列印，或等待以保持暫停。新工具頭也會沿用您在開始時選擇的備用工具頭

  ![列印已暫停，選取了工具頭 2 中的白色線材](images/backup_toolhead_pause.png)

- **料捲停止且沒有已知備用時**，列印會暫停，問題保持開啟 10 分鐘
- **切換過程中**，螢幕會顯示由哪個工具頭接替。點按可關閉

  ![工具頭 2 已停止，正在切換到工具頭 4](images/backup_toolhead_switch.png)

備用工具頭需要相同的線材類型（例如 PLA 對 PLA）與相同的噴嘴。此選擇僅適用於目前的列印。

顯示問題時，原廠觸控螢幕介面會停止，之後繼續執行。其檔案不會被修改。使用 [HelixScreen](helixscreen.md) 時無法顯示該問題；此時功能按自動模式運作。

## 注意事項 {#good-to-know}

> 暫停後工具頭會自行開始移動。請勿將手伸入印表機。

- 纏繞的料捲可能在列印件上留下痕跡。印表機在約 6 mm 線材後才能發現，因此切換前的最後幾條線可能偏細或出現缺口
- 已停止的工具頭在同一次列印中不會再次用作備用
- 列印繼續時，纏繞訊息可能仍留在觸控螢幕上

## 搭配 `SWITCH_PRINT_EXTRUDER` {#with-switch_print_extruder}

[`SWITCH_PRINT_EXTRUDER`](switch_print_extruder.md) 可從主控台將列印轉移到另一個工具頭。兩者可以一起使用：

- 該指令造成的暫停不會在觸控螢幕上彈出問題
- 如果在問題開啟時送出該指令，指令開始後點按不再切換工具頭
- 開始時選擇的備用工具頭仍屬於舊工具頭。如果新工具頭停止，則使用相符的工具頭，或在 Touchscreen 模式下詢問您
- Backup Toolhead 只提供相同類型的線材。若要改用其他類型繼續列印，請使用加上 `FORCE=1` 的指令

## 檢查是否正常運作 {#checking-that-it-works}

記錄檔位於 `/var/run/backup-toolhead.log`。透過 SSH 執行下列指令，可在不碰料捲的情況下將正在列印的工具頭視為纏繞：

```bash
/etc/init.d/S99backup-toolhead test
```

印表機會暫停、切換到備用工具頭並繼續列印。
