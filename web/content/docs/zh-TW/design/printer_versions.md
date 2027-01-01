---
title: "印表機版本"
---

# 印表機版本 {#printer-versions}

U1 有兩種主機板。`S60klipper` 讀取主 MCU 的晶片型號並選擇 Klipper 設定。`S99firmware-config` 讀取相同型號並建立旗標檔，讓功能區分主機板。

| 旗標 | 主 MCU | Klipper 設定 | X、Y 和 Z 驅動器 |
|---|---|---|---|
| `/var/run/printer-v1` | `stm32f103xe` | `printer.cfg` | TMC2240（X、Y）、TMC2209（Z） |
| `/var/run/printer-v2` | `gd32h757` | `printer_v2.cfg` | `mclib` |

晶片型號是 `/home/lava/bin/systemUpgrade.sh show-model mcu0` 輸出的型號，可能與韌體檔名不同：`printer-v1` 的原廠檔案是 `at32f403a.bin`，但回報 `stm32f103xe`。

## 其他型號 {#other-models}

其他型號都不會取得旗標，並會記錄包含型號的警告。`S60klipper` 仍會在其上使用 `printer.cfg` 啟動 Klipper。若要支援新主機板，請將型號加入 `S99firmware-config` 的 `detect_printer_version` 及上表。

## 旗標存在的時機 {#when-the-flags-exist}

- `S99firmware-config` 每次啟動時都會在網頁介面之前建立其中一個旗標。重新啟動後旗標會消失。
- 若無法讀取型號，例如 Klipper 停止且 MCU 關閉時，會重試約 5 秒。
  對於無法辨識的型號不會重試。
- 若無法判定主機板，會記錄警告並保留先前啟動時的旗標（若有）。
- 沒有旗標時，僅適用單一版本的功能會保持隱藏。
- Klipper 在旗標存在前啟動，因此請勿在 `klipper.d` 掛鉤中使用旗標。

## 標記功能 {#marking-a-feature}

在 `firmware-config` 函式中設定 `if`，使其只在一個版本上顯示：

```yaml
if: test -e /var/run/printer-v1
```

`gd32h757` 主機板的功能請使用 `printer-v2`。務必檢查必須存在的旗標，不要檢查另一個旗標是否不存在。若要與其他條件結合，請使用清單或 `any`/`all`（請參閱 [Firmware Config 函式](../development.md#firmware-config-functions)）。

`if` 只會隱藏設定，不會移除該設定已建立的檔案。

## 變更 Klipper 設定 {#changing-the-klipper-config}

`printer.cfg` 的補丁不會套用到 `printer_v2.cfg`。請修補兩個檔案，並使用各自原廠檔案的針腳。`extended/klipper/` 中的檔案會在兩者載入，因此除非建立區段的設定僅限一個版本，否則只能使用兩者都存在的區段。
