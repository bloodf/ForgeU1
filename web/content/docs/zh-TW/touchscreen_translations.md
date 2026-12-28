---
title: "觸控螢幕翻譯"
---

# 觸控螢幕翻譯 {#touchscreen-translations}

選擇內附翻譯，或上傳自己的觸控螢幕文字與錯誤訊息。印表機預設使用原廠語言。

| 選項 | 語言 |
|---|---|
| `stock` | 原廠韌體語言（預設） |
| `pl-PL` | Polski（波蘭語） |
| `it-IT` | Italiano（義大利語） |
| `pt-PT` | Português（葡萄牙語，葡萄牙） |

## 選擇語言 {#selecting-a-language}

1. 開啟 [U1 Studio](firmware_config.md)。
2. 在 Snapmaker Components 下，於 **Touchscreen Language** 選擇語言。
   觸控螢幕介面會重新啟動。
3. 在觸控螢幕上選擇 English，畫面即會顯示所選語言。

或透過 [SSH](ssh_access.md) 手動編輯 `extended/extended2.cfg`，然後重新啟動：

```ini
[components]
gui_language: pl-PL
```

## 上傳語言 {#uploading-a-language}

1. 從 `/home/lava/resource/locales/en-GB.json` 的原廠英文檔案
   與 `/home/lava/resource/text/exception_en-GB.json` 開始。複製檔案前請選擇 **Use stock languages**，以取得原始英文文字。
2. 將檔案命名為 `<code>.json` 和 `exception_<code>.json`，兩者使用相同的
   語言標籤。例如 `cs-CZ` 和 `sr-Latn-RS`。英文（`en-GB`）與內附翻譯無法覆寫。在觸控螢幕檔案中將 `language_name` 設為 U1 Studio 顯示的名稱。
3. 在 U1 Studio Settings 開啟 **Touchscreen language files**。選擇這兩個
   檔案，選擇 **Upload language files**，然後對已儲存的語言選擇 **Enable**。觸控螢幕會重新啟動。請在觸控螢幕上選擇 English。

使用 UTF-8 JSON，鍵必須唯一、值的類型須與原廠相同，且每個字串中的 `#` 和 `%` 佔位符數量須相同。每個檔案最大為 256 KiB，每個檔案都必須至少提供一半的原廠文字項目。缺少的項目會使用目前的原廠英文文字。最多可儲存 32 種上傳的語言。

取代使用中的上傳語言前，請先選擇其他語言或 **Use stock languages**。刪除使用中的上傳語言時，會先切回原廠語言。**Protect Active Prints** 設定會在列印或暫停期間阻止變更及刪除語言。

若無法開啟 U1 Studio，請使用[安裝指南](install.md)中的 USB `extended-recover.txt` 或 `full-recover.txt` 程序。復原會將語言選擇重設為原廠語言。上傳的檔案仍保留在磁碟上，之後可再次選擇。

## 限制 {#limits}

- 所選語言只會取代英文。其他原廠語言
  不受影響，因此請在觸控螢幕上選擇 English 以查看翻譯。
- 只有原廠 Snapmaker 介面會翻譯，
  [HelixScreen](helixscreen.md)、網頁介面和其他應用程式不會翻譯。選擇 HelixScreen 作為圖形介面時，不會進行任何變更。
- [推播通知](notifications.md)從同一份
  英文檔案讀取錯誤訊息，因此也會以所選語言傳送。
- 大多數上傳語言使用原廠 Roboto 字型。`ar-SA` 和 `ro-RO` 標籤使用
  內附的阿拉伯語及羅馬尼亞語字型。使用其他不支援字元的文字可能無法正確顯示。

## 新增語言 {#adding-a-language}

歡迎提交翻譯拉取請求。功能運作方式及新增或更新語言的步驟，請參閱 [overlay README](https://github.com/bloodf/ForgeU1/blob/develop/overlays/firmware-extended/43-feature-gui-i18n/README.md)。

## 致謝 {#credits}

此機制與波蘭語翻譯由 xtronets 提供（[#919](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/919)）。義大利語與葡萄牙語翻譯由 u1lab 提供（[#931](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/931)）。上傳功能與額外字型參考了上游 [#1032](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/1032)。
