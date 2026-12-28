---
title: "第三方整合"
---

# 第三方整合 {#third-party-integrations}

此韌體的第三方整合透過含密碼學驗證的隨需下載系統處理。

## 設計原則 {#design-principles}

對印表機核心運作非必要且體積較大的外部元件不會隨韌體映像一同提供，而是：

1. 使用者啟用時才依需求擷取
2. 固定特定版本
3. 使用 SHA256 校驗和驗證

這可減少韌體映像大小、允許獨立更新元件，並維持核心與選用功能的區隔。

## 實作模式 {#implementation-pattern}

外部元件由所有整合共用的單一套件管理員 `extended-pkg` 安裝。擷取封存檔、驗證校驗和、解壓及重新指向 `latest` 都在其中執行；整合只需在定義檔中宣告要擷取*什麼*，由 `extended-pkg` 從 `/usr/local/share/extended-pkg/<name>` 載入。

`extended-pkg` 包含在 `01-system-utils` overlay 中；每個定義則隨擁有該應用程式的 overlay 提供。

### 範例 {#example}

VPN 整合（`extended-pkg tailscale`）示範此模式：

```bash
PKG_LABEL="Tailscale"
PKG_VERSION=1.92.5
PKG_URL="https://pkgs.tailscale.com/stable/tailscale_${PKG_VERSION}_arm64.tgz"
PKG_SHA256=13a59c3181337dfc9fdf9dea433b04c1fbf73f72ec059f64d87466b79a3a313c
PKG_BINARIES="tailscale tailscaled"
```

特性：
- 版本固定為 `1.92.5`
- 從上游套件儲存庫下載
- 硬編碼 SHA256 校驗和以供驗證
- 不包含於韌體映像
- 安裝至 `/oem/apps/tailscale/tailscale-${PKG_VERSION}`，由 `/oem/apps/tailscale/latest` 指向它

### 定義參考 {#definition-reference}

必須提供三個變數：

| 變數 | 意義 |
| --- | --- |
| `PKG_VERSION` | 固定版本。 |
| `PKG_URL` | 封存檔網址，可為 `.zip` 或 gzip 壓縮的 tarball。 |
| `PKG_SHA256` | 該封存檔的預期校驗和。 |

其餘變數均為選用，預設值由 `<name>` 衍生：

| 變數 | 預設值 | 意義 |
| --- | --- | --- |
| `PKG_LABEL` | `<name>` | 訊息中使用、方便人閱讀的名稱。 |
| `PKG_APP_DIR` | `/oem/apps/<name>` | 安裝根目錄。 |
| `PKG_PREFIX` | `<name>` | 含版本的目錄名稱，不含 `-$PKG_VERSION`。當封存檔解壓後不是 `<name>-<version>` 時請設定。 |
| `PKG_STRIP_COMPONENTS` | `1` | 解壓時移除的前導目錄數，為 `1` 或 `0`。當封存檔的檔案位於頂層而非單一目錄內時，請設定 `0`。 |
| `PKG_BINARIES` | *（無）* | 相對於安裝目錄的路徑，必須存在且可執行，套件才算已安裝。為空時，只要求目錄存在。 |
| `PKG_CLEAN_PATHS` | *（無）* | `clean` 移除的其他路徑，例如位於安裝根目錄外的狀態目錄。 |
| `PKG_LEGACY_DIR` | *（無）* | `latest` 之前的安裝目錄。使用至升級將其取代，並在取代後移除。 |

除下載外還需要其他步驟的定義可宣告：

```bash
pkg_post_install() {
    local staging=$1
    ...
}
```

它在解壓後、安裝移至定位前針對暫存目錄執行；回傳非零值會使安裝失敗。OctoEverywhere 使用它建置 virtualenv。

### 新增整合 {#adding-an-integration}

1. 在以下位置放置定義：
   `overlays/firmware-extended/<overlay>/root/usr/local/share/extended-pkg/<name>` 至少設定 `PKG_VERSION`、`PKG_URL` 和 `PKG_SHA256`。
2. 設定 `PKG_BINARIES`，讓 `check` 能區分完整與不完整的安裝。
3. 從 overlay 的 firmware-config 動作呼叫 `extended-pkg <name> download`，
   並在啟動應用程式的每個位置呼叫 `extended-pkg <name> exec <binary>`。
4. 依下列要求記錄元件。

不應需要變更 `extended-pkg` 本身；如果需要，應透過新的 `PKG_*` 選項實作，而非依應用程式名稱建立特例。

## 嚴格版本控管 {#strict-versioning}

每個外部元件都固定於特定版本：
- 版本號硬編碼於套件定義中
- 不會自動更新
- 升級需要含新版本與校驗和的韌體更新
- 相同韌體版本會擷取相同外部元件版本

下載內容使用 SHA256 校驗和驗證。若驗證失敗，安裝會中止。

## 套件管理員介面 {#package-manager-interface}

`extended-pkg <name> <command>` 提供：

- `check` - 驗證元件是否已安裝
- `needs_upgrade` - 回報已安裝版本是否不同於固定版本
- `download` - 下載、驗證並安裝元件
- `upgrade` - 重新下載並覆蓋現有安裝
- `clean` - 移除已安裝元件
- `exec <binary> [args...]` - 執行已安裝元件中的二進位檔

## 文件要求 {#documentation-requirements}

第三方元件必須記錄於相關類別檔案（例如 `docs/vpn.md`、`docs/cloud.md`），並包含：

1. **中立的技術說明** - 不使用宣傳用語，說明元件的功能
2. **安裝說明** - 如何啟用及下載元件
3. **設定** - 所需的設定或配置步驟
4. **使用方式** - 安裝後如何使用元件
5. **限制** - 已知限制或問題
6. **本文參考連結** - 連結至此設計文件以提供技術詳情

文件必須保持客觀中立，避免行銷內容或主觀主張。
