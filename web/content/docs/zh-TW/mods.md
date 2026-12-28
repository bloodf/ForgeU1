---
title: "模組"
---

# 模組 {#mods}

`overlays/mods/<name>/` 是存放個人實驗性 overlay 的空間，這些 overlay 不屬於受維護的 `firmware-extended` 建置。維護自己分支或功能集的人可以將工作記錄為單一可組合的 overlay 目錄，無須維護整個獨立分支。

## 命名 {#naming}

個人模組的目錄請以您的 GitHub 使用者名稱命名，而非新增功能的名稱：

```text
overlays/mods/<username>/
```

這可避免個人模組名稱衝突，並明確標示擁有者。專案發布特定設定檔的受維護模組可使用功能名稱。目前包括 `devel`、`qemu`、`afc` 和 `multiace`。

## 新增模組 {#adding-a-mod}

1. 建立 `overlays/mods/<username>/`，放入您自己的編號 overlay
   （`patches/`、`root/`、`scripts/`、`pre-scripts/`），採用與其他 overlay 類別相同的結構，請參閱 [Overlay 結構](development.md#overlay-structure)。
2. 使用它建置自己的韌體：
   ```bash
   ./dev.sh make build PROFILE=extended-<username>
   ```
3. 模組可組合並依指定順序套用，因此可以串接
   彼此或受維護的模組，例如 `extended-<username>-devel`。

### 目錄配置 {#directory-layout}

模組是使用者名稱下包含編號 overlay 的目錄，與其他 overlay 類別相同。例如，名為 `alice` 的模組新增自訂 MOTD 並停用原廠服務，其結構可能如下：

```text
overlays/mods/alice/
└── 01-custom-motd/
    ├── patches/
    │   └── etc/init.d/S50motd.patch
    ├── root/
    │   └── etc/motd
    └── scripts/
        └── 01-install-motd.sh
```

每個編號目錄（`01-custom-motd/`）依以下順序套用：先 `pre-scripts/`，再 `patches/`，接著複製 `root/`，最後執行 `scripts/`。同一模組中有多個編號目錄時，整個順序會依編號重複執行。

### 補丁 {#patches}

`patches/` 下的檔案是統一 diff（`diff -u` / `git diff` 格式），從韌體根目錄使用 `patch -p1` 套用。`patches/` 中的路徑對應韌體中的路徑，因此 `patches/etc/init.d/S50motd.patch` 會修補 `$ROOTFS_DIR/etc/init.d/S50motd`：

```diff
--- a/etc/init.d/S50motd
+++ b/etc/init.d/S50motd
@@ -1,4 +1,4 @@
 #!/bin/sh
-echo "Welcome to Snapmaker U1"
+echo "Welcome to Snapmaker U1 (alice's build)"
 exit 0
```

針對原廠檔案產生補丁（例如來自 `./dev.sh make extract`，請參閱[解壓韌體](development.md#extract-firmware)），再縮減至所需的區塊。

### 根目錄檔案 {#root-files}

`root/` 下的檔案會原樣複製到韌體根檔案系統，保留路徑及權限，例如 `root/etc/motd` 會變成 `$ROOTFS_DIR/etc/motd`。新檔案使用此方式；修改原廠韌體中已存在的檔案則使用 `patches/`。複製前，請確保模組的 `root/` 目錄樹中所有 init 指令碼或二進位檔已設為 `chmod 755`（並以該權限提交），複製程序不會修正權限。

### 指令碼 {#scripts}

`scripts/` 下的檔案（以及在套用 `patches/` 和 `root/` 前執行的 `pre-scripts/`）是可執行的 shell 指令碼，在匯出 `$ROOTFS_DIR` 的 `create_firmware.sh` 環境中執行：

```bash
#!/usr/bin/env bash
set -euo pipefail

if [[ -z "$CREATE_FIRMWARE" ]]; then
  echo "Error: This script should be run within the create_firmware.sh environment."
  exit 1
fi

echo "Custom build by alice: $(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  > "$ROOTFS_DIR/etc/alice-build-info"
```

凡是一般檔案複製或補丁無法表達的工作，例如只有建置時才知道的值、將相依項下載並編譯至 rootfs，或套件安裝步驟，都可使用 `scripts/`；靜態檔案則應放在 `root/`。

## 規則 {#rules}

- 個人模組不由此專案維護。確保它們與最新韌體
  相容是模組作者的責任。
- 不保證模組能一起運作。如果組合兩個模組造成
  問題，應由相關模組處理，而非此儲存庫。
- 預設情況下，模組不包含在穩定發行版中。受維護的
  `afc` 和 `multiace` 設定檔以獨立實驗性韌體映像的形式包含在穩定發行版與滾動建置中。
- 模組達到足夠成熟度後，可透過一般拉取請求提升至
  `overlays/firmware-extended/`。
