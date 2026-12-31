---
title: "印表機主機名稱"
---

# 印表機主機名稱 {#printer-hostname}

印表機要求 IP 位址（DHCP）時，可向路由器傳送原廠主機名稱（`U1`）、設定的印表機名稱或自訂名稱。大多數家用路由器會將該主機名稱加入本機 DNS，讓您使用 `http://workshop-u1.home.lan` 之類的位址連線，不必使用 IP 位址。

ForgeU1 預設使用**原廠（U1）**，因此行為與原廠韌體相同，直到您在韌體設定中啟用自動或自訂主機名稱。

## 模式 {#modes}

在[韌體設定](firmware_config.md)的**設定 > 網路 > 主機名稱**下設定模式，或在 `extended/extended2.cfg` 的 `[network]` 下設定：

```ini
[network]
hostname_mode: stock   # stock (default), auto, or custom
# hostname: shop-printer
```

- **原廠（U1）**（`stock`，預設）— 系統主機名稱保持為 `U1`，不執行背景重新命名監視程序。從 `auto` 或 `custom` 切回時，會還原 `U1` 並更新 DHCP 租約。
- **自動（印表機名稱）**（`auto`）— 將觸控螢幕或 Fluidd 中設定的印表機名稱轉換為有效主機名稱，並監視重新命名。名稱變更後數秒內，主機名稱會更新，印表機也會更新 DHCP 租約。
- **自訂…**（`custom`）— 使用儲存在 `[network] hostname` 中的固定主機名稱（1–63 個英文字母、數字或連字號）。

## 重新命名印表機 {#renaming-the-printer}

選擇<strong>自動（印表機名稱）</strong>時，印表機名稱會轉換為 RFC 1123 主機名稱標籤：

- 英文字母轉為小寫
- 移除撇號
- 空格及其他字元轉為 `-`
- 合併重複的 `-` 字元，並移除開頭和結尾的 `-` 字元
- 結果截斷為 63 個字元

| 印表機名稱 | 主機名稱 |
|--------------|----------|
| `U1`（預設） | `u1` |
| `Kim's U1 #2` | `kims-u1-2` |
| `Workshop U1` | `workshop-u1` |
| `打印机` | `u1`（沒有剩餘可用字元） |

## 在韌體設定中設定 {#configuring-in-firmware-config}

1. 開啟[韌體設定](firmware_config.md)。
2. 前往**設定 > 網路 > 主機名稱**，並選擇**原廠（U1）**、<strong>自動（印表機名稱）</strong>或**自訂…**。
3. 選擇<strong>自訂…</strong>時，請輸入由 1–63 個英文字母、數字或連字號組成的主機名稱。

![韌體設定中的主機名稱設定](screenshots/hostname-setting.png)

![輸入自訂主機名稱](screenshots/hostname-custom.png)

若要變更現有自訂主機名稱，請先選擇<strong>原廠（U1）</strong>或**自動（印表機名稱）**，再重新選擇**自訂…**。

韌體設定頂端的**網路**區段會顯示目前主機名稱；若路由器提供 DNS 網域，也會附加顯示。例如：`workshop-u1.home.lan`。

![網路狀態區段中的目前主機名稱](screenshots/hostname-status.png)

若名稱無法解析，請檢查路由器設定。部分路由器不會在 DNS 中註冊 DHCP 主機名稱，或需要啟用「DHCP 主機名稱註冊」或「本機 DNS」。
