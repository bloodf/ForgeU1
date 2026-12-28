---
title: "服務掛鉤"
---

# 服務掛鉤 {#service-hooks}

這是韌體 overlay 的擴充合約。它以各自維護的掛鉤檔案取代對原廠服務 init 指令碼的功能補丁。

Klipper、Moonraker 和 LMD init 指令碼在處理服務動作前，會載入選用的 shell 掛鉤。掛鉤為韌體功能與本機 overlay 提供穩定的擴充點，無須再修補原廠 init 指令碼。

| 服務 | 掛鉤目錄 |
| --- | --- |
| Klipper | `/etc/hooks/klipper.d/` |
| Moonraker | `/etc/hooks/moonraker.d/` |
| LMD | `/etc/hooks/lmd.d/` |

每個可讀取的 `*.sh` 檔案都會依字典順序載入執行。掛鉤透過 `$1` 接收服務動作：`start`、`stop` 或 `restart`。掛鉤與 init 指令碼共用 shell 環境，因此可在服務啟動前調整匯出的環境變數或服務變數。

順序重要時，請使用數字檔名前綴。例如 `20-camera-selection.sh` 在 `10-firmware-imposter.sh` 之後執行。

## 範例 {#example}

建立 `/etc/hooks/moonraker.d/10-example.sh`：

```sh
if [ "$1" = start ]; then
    export EXAMPLE_OPTION=enabled
fi
```

必須刻意阻止動作的掛鉤可使用 `exit 0`；這會成功結束呼叫它的 init 指令碼。請勿在一般設定中使用 `exit`，因為這會阻止後續掛鉤及原廠服務動作執行。
