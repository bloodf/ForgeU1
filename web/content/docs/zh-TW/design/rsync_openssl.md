---
title: "rsync 與 OpenSSL"
---

# rsync 與 OpenSSL {#rsync-and-openssl}

ForgeU1 為何從原始碼建置 rsync 而非提供預建二進位檔，以及建置必須維持的條件。

## 檔案位置 {#where-it-lives}

- 安裝程式：`overlays/firmware-extended/01-system-utils/scripts/rsync_install.sh`
  （從上游原始碼 tarball 建置 rsync 3.2.9，將二進位檔安裝至 `/usr/local/bin/rsync`）。
- Overlay 說明：`overlays/firmware-extended/01-system-utils/README.md`。
- 測試：`overlays/firmware-extended/01-system-utils/test/test_rsync.sh`
  （針對原廠 rootfs 的連結檢查及 `qemu-aarch64` 執行，不需要印表機）。

## 錯誤（#632） {#the-bug-632}

韌體包含 OpenSSL 3.2.1。其 rootfs 只有 `libcrypto.so.3`，原廠 rootfs 任何位置都沒有 `libcrypto.so.1.1`（已使用 `scripts/extract_squashfs.sh` 解壓原廠韌體 `U1_2.1.2.159` 驗證）。

overlay 先前安裝的 rsync 二進位檔來自 `download.samba.org` 上預建的 CentOS 8 aarch64 tarball（`rsync-3.2.7.tar.gz`，SHA-256 `2b8f21d006aaf94648bcc608717997cd34f27ba7f4b549f45d1a1dae63b78daa`）。CentOS 8 包含 OpenSSL 1.1，因此該二進位檔針對 OpenSSL 1.1 編譯：

```
$ readelf -d rsync | grep NEEDED
  Shared library: [libcrypto.so.1.1]
  Shared library: [libc.so.6]
```

並記錄版本需求 `OPENSSL_1_1_0`。在印表機上的失敗情況與 #632 回報完全相同：

```
rsync: error while loading shared libraries: libcrypto.so.1.1:
  cannot open shared object file: No such file or directory
```

將 `libcrypto.so` 符號連結至 `libcrypto.so.1.1` 後：

```
rsync: /lib64/libcrypto.so.1.1: version `OPENSSL_1_1_0' not found
  (required by rsync)
```

符號連結無法解決：二進位檔需要的版本化符號不存在於 OpenSSL 3。`download.samba.org` 上沒有針對 OpenSSL 3 建置的預建 aarch64 rsync（該處較新的建置只有 x86_64/macOS/Cygwin），因此更換下載網址無法修正，必須自行建置二進位檔。

## 修正後的行為 {#behaviour-after-the-fix}

`rsync_install.sh` 下載上游**原始碼** tarball（`https://download.samba.org/pub/rsync/src/rsync-3.2.9.tar.gz`，SHA-256 `fd5572a74f80436b13e3265fc8aaf85bfe74be27895831abcb6db34717cd790e`，與上游專案為 `v3.2.9` 版原始碼封存檔公布的雜湊值一致），快取為 `rsync-src-3.2.9.tar.gz`（不同於舊預建 `rsync-3.2.7.tar.gz` 快取項目），並使用儲存庫的 aarch64 工具鏈，針對建置映像中的 arm64 OpenSSL 3 開發檔案（`libssl-dev:arm64`，已由 `.github/dev/Dockerfile` 安裝）進行交叉編譯。

三項不變條件（均由指令碼或測試強制執行）：

1. **二進位檔連結韌體提供的 OpenSSL。** 建置後的
   二進位檔記錄 `NEEDED libcrypto.so.3`（另外只有 `libc.so.6`）及版本需求 `OPENSSL_3.0.0`，由原廠 `libcrypto.so.3`（OpenSSL 3.2.1）提供。安裝程式拒絕安裝未連結 `libcrypto.so.3` 或仍連結 `libcrypto.so.1.1` 的二進位檔，因此未來環境變更會使建置失敗，而不會發布無法啟動的二進位檔。
2. **其他函式庫不能從建置主機混入。** 韌體未提供的每個
   選用函式庫（xxhash、zstd、lz4、ACL、xattr）都在設定時明確停用，並以 `--with-included-popt --with-included-zlib` 選擇內附 popt 和 zlib，使建置絕不連結主機的動態 `libpopt` 或 `libz`。舊預建二進位檔也沒有連結這些函式庫，因此功能集不變：`rsync --version` 回報 `openssl-crypto` 及校驗和清單 `md5 md4 sha1 none`，與先前相同。
3. **二進位檔保持精簡且僅供目標使用。** 使用交叉
   `strip` 移除符號（與 `60-app-camera` 的 `01-v4l2-mpp.sh` 慣例相同），而 `create_firmware.sh` 中最後的 rootfs 檢查會拒絕非 ARM 二進位檔。

有一項建置細節：Debian 的 `libcrypto.so.3` 本身在連結時需要 `libz` 和 `libzstd`，因此建置會傳入 `-Wl,-rpath-link,<multiarch-lib-dir>`。該旗標只在連結時使用，二進位檔不記錄 rpath；執行時會載入韌體自身的（Buildroot）`libcrypto.so.3`，它只需要 `libc.so.6`。

## 驗證 {#verification}

`test/test_rsync.sh <stock-rootfs-dir> <rsync-binary> [old-rsync-binary]` 無須印表機即可執行：檢查 `NEEDED` 項目、對照原廠 rootfs 函式庫檢查每個 `GLIBC_*` / `OPENSSL_*` 版本需求、以原廠 rootfs 為 sysroot 在 `qemu-aarch64` 下執行 `rsync --version`，並進行功能性 `rsync -a --checksum` 同步（內容、符號連結、乾淨重新執行）。若第三個引數提供舊二進位檔，還會執行陰性對照：舊二進位檔必須在相同測試環境中以 #632 的 `libcrypto.so.1.1` 錯誤失敗，以證明測試環境能捕捉此錯誤。
