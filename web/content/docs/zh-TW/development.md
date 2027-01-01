---
title: "從原始碼建置"
---

# 從原始碼建置 {#building-from-source}

## 認識 Overlay {#understanding-overlays}

ForgeU1 透過 overlay 修改 Snapmaker 原廠韌體。每個 overlay 可執行以下一項或多項工作。

- 新增補丁以修改現有韌體檔案
- 將額外檔案複製到韌體根檔案系統
- 執行建置階段指令碼以安裝元件
- 不修改基礎韌體原始碼即可啟用功能

每個 overlay 都是獨立單元，並以編號控制套用順序。這種模組化方式方便：
- 透過納入或排除 overlay 啟用或停用功能
- 新增自訂修改而不產生衝突

外部第三方元件請參閱[第三方整合](design/third_party.md)。

外接 RFID API 與對應詳情請參閱[外接 RFID 支援](design/filament_detect.md)。

依賴主機板的功能請參閱[印表機版本](design/printer_versions.md)。

## 事前準備 {#prerequisites}

- 支援子模組的 Git
- 已執行背景服務的 Docker

`./dev.sh` 指令碼會建置並執行 Debian Trixie 容器，其中包含韌體建置使用的原生建置工具及 ARM64 交叉編譯器。它不會執行 ARM64 Debian 系統。

在 Windows 上，請使用整合 Docker Desktop 的 WSL2，並將簽出目錄保存在 WSL Linux 檔案系統，例如 `~/src`。`./dev.sh` 啟動程式會檢查簽出目錄的檔案系統類型；如果 WSL 使用 Windows 掛載的檔案系統（`drvfs` 或 `9p`），會在啟動 Docker 前停止。請將儲存庫移入 WSL Linux 檔案系統並重新執行指令。Git 會以 LF 換行簽出文字檔，包括無副檔名的指令碼。建立 squashfs 映像前，如果暫存的指令碼含有 CRLF shebang，或無法完成檔案系統掃描，建置程序會停止。

## 原始碼儲存庫 {#source-repository}

從 [ForgeU1 儲存庫](https://github.com/bloodf/ForgeU1)建置。Vercel 使用的 Next.js 網站使用 `web/`，並部署到 [forgeu1.vercel.app](https://forgeu1.vercel.app)。印表機離線 **Help & Docs** 套件由 `docs/` 透過 `scripts/build_docs_bundle.py` 產生。

### 使用 Codeberg 鏡像 {#using-codeberg-mirror}

若要從 [Codeberg](https://codeberg.org/paxx12-snapmaker-u1) 擷取第三方 `paxx12` 相機及螢幕相依項，請設定 Git 改寫 `paxx12` 網址前綴。

```bash
git config --global url."https://codeberg.org/paxx12-snapmaker-u1/".insteadOf "https://github.com/paxx12/"
```

此全域設定會影響所有使用指定前綴的儲存庫。

## 快速入門 {#quick-start}

建置工具並下載韌體：

```bash
./dev.sh make tools
./dev.sh make firmware
```

建置程序會依據固定的 SHA256 值驗證下載內容。只有替代檔案通過驗證後，才會取代快取下載檔。

建置 ForgeU1 的 `extended` 設定檔。

```bash
./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin
```

發行工作流程會將 `FIRMWARE_SOURCE_URL` 設為執行工作流程的儲存庫網址，映像檔會將它儲存在 `/etc/FIRMWARE_SOURCE_URL`。其他建置不會有此檔案。

在開發環境中開啟 shell：

```bash
./dev.sh bash
```

## 測試 {#tests}

執行下載與快取測試，不下載原廠韌體：

```bash
./dev.sh make test-downloads
```

執行完整測試套件：

```bash
./dev.sh make test
```

完整目標會執行下載、快取及建置防護迴歸測試，建置韌體工具，並逐位元組驗證固定版本的原廠映像在解包與重新封裝後保持一致。若尚未快取原廠映像，則會下載。建置防護測試涵蓋拒絕 WSL 檔案系統及偵測暫存的 CRLF shebang。

拉取請求 CI 會在建置目前的滾動版本設定檔之前執行此測試套件。同一拉取請求的較新執行會取消被取代的執行；不同拉取請求各自獨立執行。

## 模組 {#mods}

`PROFILE` 引數會解析為 `<firmware>[-<mod>]*`：一個必要的韌體名稱，後接零個或多個選用模組名稱，每個名稱以 `-` 連接。韌體名稱從 `overlays/firmware-<firmware>/` 選取 overlay，每個模組名稱則從 `overlays/mods/<mod>/` 新增 overlay。模組可自由組合，例如 `extended-devel`、`extended-qemu` 或 `extended-devel-qemu`。

執行 `make mods` 可列出目前可用的韌體與模組。

命名慣例及貢獻自訂模組的規則請參閱[模組](mods.md)。

## Overlay {#overlays}

Overlay 依照範圍與建置模組分為不同類別。每個 overlay 都有編號，表示其在類別內的套用順序。

### Overlay 類別 {#overlay-categories}

- **common/** - 套用至所有韌體建置的核心修改
- **firmware-\<name\>/** - 特定韌體的修改，例如 `firmware-extended/`
- **mods/\<name\>/** - 將 `-<name>` 加入 `PROFILE` 即可啟用的選用、可組合 overlay，例如 `mods/devel/`

## 建置選項 {#build-options}

- `extended-devel` - 從 `overlays/mods/devel/` 新增 `devel` 模組 overlay
  - 例如 `./dev.sh make build PROFILE=extended-devel`
- `extended-qemu` - 從 `overlays/mods/qemu/` 新增 `qemu` 模組 overlay（QEMU 開發環境的 eth0 熱插拔及 virtio-touch hwdb 對應）
  - 例如 `./dev.sh make build PROFILE=extended-qemu`
  - QEMU 設定檔的 SquashFS 使用 gzip，因為固定版本的模擬器核心無法掛載 Zstandard 映像。印表機設定檔仍使用 Zstandard。
  - QEMU 保留虛擬時鐘提供的主機時間，讓瀏覽器接受新的登入工作階段。
- `extended-afc` - **實驗性功能；包含在 ForgeU1 發行版中。** 從 `overlays/mods/afc/` 新增 `afc` 模組 overlay，透過 CAN 匯流排整合完整的 [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On)，供實體 AFC 硬體（集線器、緩衝器、線道控制）使用。請參閱下方的[實驗性 AFC 模組](#experimental-afc-mod)。
  - 例如 `./dev.sh make build PROFILE=extended-afc`
- `extended-multiace` - **實驗性功能；包含在 ForgeU1 發行版中。** 從 `overlays/mods/multiace/` 新增受維護的 `multiace` 模組，以支援 Anycubic ACE。這是獨立於 `extended-afc` 的設定檔。
  - 例如 `./dev.sh make build PROFILE=extended-multiace`

### Devel 模組功能 {#devel-mod-features}

執行使用 `devel` 模組建置的韌體時，可使用額外的開發工具：

**Entware 套件管理員**

> Entware 被視為高度不可信任的元件，
> 未來可能隨時移除，恕不另行通知。

devel 模組包含 Entware 支援，可用來安裝額外套件。啟動 devel 韌體後，初始化 Entware：

```bash
entware-ctrl init
```

這會在 `/userdata/extended/entware` 設定 Entware 環境，並安裝啟動套件。

其他 entware-ctrl 指令：

- `entware-ctrl start` - 啟用 Entware（掛載 /opt）
- `entware-ctrl stop` - 停用 Entware（卸載 /opt）
- `entware-ctrl nuke` - 完全移除 Entware 安裝

初始化後，使用 `opkg` 從 Entware 儲存庫安裝套件。

### 實驗性 AFC 模組 {#experimental-afc-mod}

> **實驗性功能**：`afc` 模組不由 ForgeU1 維護（請參閱
> [模組](mods.md#rules)），可能隨時故障或移除，恕不另行
> 通知。它以選用設定檔形式包含在 ForgeU1 發行版中，
> 並在 Firmware Config 保持停用，直到明確啟用為止。

[AFC-Lite Stub](afc-lite.md) 是一般 `extended` 建置中只回報狀態的相容層；`afc` 模組則為透過 CAN 匯流排連接實際 AFC 硬體（集線器、緩衝器、線道控制）的使用者新增**真正的** [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On)。它會：

- 建置時從上游複製 `AFC-Klipper-Add-On` 至
  `/home/lava/AFC-Klipper-Add-On`.
- 新增 udev 規則，以 1 Mbps 啟動內建 CAN 匯流排晶片，讓外部
  AFC MCU 可連線；接線及 MCU 燒錄說明請參閱 [`overlays/mods/afc/docs/canbus.md`](https://github.com/bloodf/ForgeU1/blob/develop/overlays/mods/afc/docs/canbus.md)。
- 修補 Moonraker 的 G-code 中繼資料剖析器及 Klipper 的擠出機處理，
  以相容 AFC 的虛擬線道擠出機。
- 在 Fluidd/Mainsail 韌體設定的
  **Integrations** 下提供 **Enable AFC-Klipper-Add-On Plugin** 切換開關，執行 AFC-Klipper-Add-On 自帶的安裝程式，將其整合至 Klipper。即使在 `extended-afc` 建置中也預設停用。AFC Lite 與完整附加元件互斥：啟用完整附加元件會移除 AFC Lite 設定；完整附加元件啟用時無法啟用 AFC Lite，請先停用完整附加元件。

### 目錄結構 {#directory-structure}

```text
├── common/                          Core overlays applied to all builds
├── firmware-${firmware}/            Firmware-specific overlays
└── mods/${mod}/                     Optional overlays enabled by `-${mod}` in PROFILE
```

### Overlay 結構 {#overlay-structure}

每個 overlay 目錄可包含：

- `patches/` - 套用至解壓韌體的補丁檔
- `root/` - 複製到韌體根檔案系統的檔案
- `scripts/` - 建置韌體期間執行的建置指令碼
- `pre-scripts/` - 主要建置程序前執行的指令碼

### 套用順序 {#application-order}

Overlay 依下列順序套用：

1. `common/` 的所有 overlay（依數字順序）
1. `firmware-${firmware}/` 中韌體專用的 overlay（依數字順序）
1. `mods/${mod}/` 中模組專用的 overlay（依數字順序），依 `PROFILE` 中各個 `-${mod}` 的指定順序處理

### Firmware Config 函式 {#firmware-config-functions}

Overlay 透過 `/usr/local/share/firmware-config/functions/` 中的 YAML 檔案，在 Firmware Config 頁面新增項目。每次載入頁面都會評估每個項目的 `get_cmd` 與 `if`，而 Firmware Config 在 96 MB 記憶體限制內執行，因此請優先使用不啟動行程的寫法：

- 當 `get_cmd` 正好是 `[/usr/local/bin/extended-config.py, get, <file>, <section>, <key>, <default>]` 時，會在行程內讀取（剖析器與預設值和該指令碼相同）。
- 使用 `config` 的 `if` 直接比較 `extended2.cfg` 中的值，不執行指令。

狀態區段、設定、動作、快速動作與連結僅在選用的 `if` 通過時顯示。條件可以是下列其中一種：

```yaml
# Shell 指令，結束代碼為 0 時為真
if: test -e /var/run/printer-v1

# 設定值。未設定該鍵時使用 `default`（省略則為空），
# `file` 讀取 extended2.cfg 以外的設定檔，必須是絕對路徑
if: {config: [components, upgrade], default: none, is: stable}

# `is` 符合清單中的任一值，`not` 表示不符合其中任何一個
if: {config: [components, upgrade], default: none, not: [none, beta]}

# AND：清單中的每個條件都通過。`all:` 與一般清單作用相同
if:
  - test -e /etc/FIRMWARE_UPGRADE_URL
  - {config: [components, upgrade], default: none, is: [stable, beta]}

# OR：至少一個通過。`any` 與 `all` 可以巢狀使用
if:
  any:
    - all:
        - test -e /var/run/printer-v1
        - {config: [camera, usb], default: none, is: paxx12}
    - {config: [camera, internal], default: paxx12, is: paxx12}
```

`any` 與 `all` 在遇到第一個可決定結果的條件時停止，因此請將設定檢查放在指令之前。一般清單只能用在最上層；在 `any` 或 `all` 內請使用 `all:`。

值以文字方式比較。YAML 布林值會變成 `true` 與 `false`，因此當設定檔中包含 `yes`、`no`、`on`、`off` 這些字詞時，請加上引號。

當條件無效或無法評估時，項目會隱藏並記錄原因，例如未知的鍵、空清單、耗時超過 5 秒的指令，或無法剖析的設定檔。帶有 `if` 的狀態區段在所有項目都沒有值時也會隱藏。

執行設定或動作前會再次檢查條件，因此開啟中的頁面無法執行已無法使用的項目。`if` 取代 `if_cmd`、`if_config` 與連結的 `condition`。仍含有這些鍵之一的項目會被隱藏並記錄。

### 整合上游 Klipper 補丁 {#integrating-upstream-klipper-patches}

`firmware-extended/` 中的 `11-patch-klipper` overlay 會回植上游 Klipper 提交。新增補丁的步驟：

1. **從 GitHub 下載提交作為補丁：**
   ```bash
   wget https://github.com/Klipper3d/klipper/commit/16fc46fe5.patch -O 01_16fc46fe5.patch
   ```
   在提交網址後加上 `.patch`，GitHub 即會提供該提交的補丁。

2. **以順序前綴與提交雜湊命名：**
   ```text
   01_16fc46fe5.patch
   02_6d1256ddc.patch
   03_16b4b6b30.patch
   ```

3. **放入 overlay 中的目標路徑：**
   ```text
   overlays/firmware-extended/11-patch-klipper/patches/home/lava/klipper/
   ```
   `patches/` 目錄對應韌體根目錄，因此 `patches/home/lava/klipper/` 會將補丁套用到安裝 Klipper 的 `/home/lava/klipper/`。

4. **編輯補丁以移除不相關的區塊：**
   上游提交通常包含不適用的 `docs/` 和設定變更。請移除這些區塊，只保留 `klippy/` 中的 Python 程式碼變更。

5. **記錄於 overlay README：**
   更新 `11-patch-klipper/README.md`，加入上游提交的連結。

## 專案結構 {#project-structure}

```text
.
├── .github/                     Automated release builds
├── overlays/                    Overlay directories
│   ├── common/                  Core overlays for all builds
│   ├── firmware-${firmware}/    Firmware-specific overlays
│   └── mods/${mod}/             Optional overlays enabled by `-${mod}` in PROFILE
├── firmware/                    Downloaded and generated firmware files
├── scripts/                     Build and modification scripts
├── tmp/                         Temporary build artifacts
├── tools/                       Firmware manipulation tools
│   ├── rk2918_tools/            Rockchip image tools
│   └── upfile/                  Firmware unpacking tool
├── Makefile                     Build configuration
└── vars.mk                      Firmware version and kernel configuration
```

## 設定 {#configuration}

編輯 `vars.mk` 以設定基礎韌體及核心。

## 解壓韌體 {#extract-firmware}

解壓並檢查基礎韌體：

```bash
./dev.sh make extract
```

輸出：`tmp/extracted-<version>/`（來自 `vars.mk` 的 `FIRMWARE_VERSION`）

## 升級韌體 {#upgrade-firmware}

建置韌體並直接部署至已連線的印表機：

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@<printer-ip> <profile>
```

範例：

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

指令碼預設使用 `snapmaker` 作為 SSH 密碼。若要使用其他密碼：

```bash
PASSWORD=mypassword ./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

## 發行流程 {#release-process}

專案使用 GitHub Actions 與語意化版本（`vMAJOR.MINOR.PATCH`）進行發行：

1. 在 [CHANGELOG.md](../CHANGELOG.md) 新增版本章節（或讓 `scripts/generate_changelog.py` 分類上一個 SemVer 標籤以來的提交）
2. 在 `main` 推送版本標籤，例如 `v1.0.0`（或手動觸發 `.github/workflows/release.yaml`）
3. 建置 ForgeU1 設定檔（`extended`、`extended-afc`、`extended-multiace`）、模組層及應用程式資訊清單
4. 分類後的發行說明與校驗和會產生並發布至 GitHub Releases

## 工具 {#tools}

### rk2918_tools {#rk2918_tools}

- `afptool` - Android 韌體封裝工具
- `img_maker` - 建立 Rockchip 映像
- `img_unpack` - 解封裝 Rockchip 映像
- `mkkrnlimg` - 建立核心映像

### upfile {#upfile}

Snapmaker 更新檔的韌體解封裝工具。
