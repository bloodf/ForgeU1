---
title: "rsync 和 OpenSSL"
---

# rsync 和 OpenSSL {#rsync-and-openssl}

ForgeU1 从源码构建 rsync 而不是提供预构建二进制文件的原因，以及构建必须保持的条件。

## 所在位置 {#where-it-lives}

- 安装程序：`overlays/firmware-extended/01-system-utils/scripts/rsync_install.sh`
  （从上游源码 tar 包构建 rsync 3.2.9，将二进制文件安装到 `/usr/local/bin/rsync`）。
- 叠加层说明：`overlays/firmware-extended/01-system-utils/README.md`。
- 测试：`overlays/firmware-extended/01-system-utils/test/test_rsync.sh`
  （针对原厂 rootfs 的链接检查及 `qemu-aarch64` 运行，无需打印机）。

## 错误（#632） {#the-bug-632}

固件提供 OpenSSL 3.2.1。其 rootfs 中只有 `libcrypto.so.3`，原厂 rootfs 中任何位置都没有 `libcrypto.so.1.1`（已使用 `scripts/extract_squashfs.sh` 提取原厂固件 `U1_2.1.2.159` 验证）。

叠加层之前安装的 rsync 二进制文件来自 `download.samba.org` 上预构建的 CentOS 8 aarch64 tar 包（`rsync-3.2.7.tar.gz`，SHA-256 `2b8f21d006aaf94648bcc608717997cd34f27ba7f4b549f45d1a1dae63b78daa`）。CentOS 8 提供 OpenSSL 1.1，因此该二进制文件针对 OpenSSL 1.1 编译：

```
$ readelf -d rsync | grep NEEDED
  Shared library: [libcrypto.so.1.1]
  Shared library: [libc.so.6]
```

并记录版本要求 `OPENSSL_1_1_0`。它在打印机上的失败与 #632 报告完全一致：

```
rsync: error while loading shared libraries: libcrypto.so.1.1:
  cannot open shared object file: No such file or directory
```

将 `libcrypto.so` 符号链接到 `libcrypto.so.1.1` 后：

```
rsync: /lib64/libcrypto.so.1.1: version `OPENSSL_1_1_0' not found
  (required by rsync)
```

符号链接无法解决：二进制文件需要的版本化符号在 OpenSSL 3 中不存在。`download.samba.org` 上没有针对 OpenSSL 3 构建的预构建 aarch64 rsync（那里唯一较新的构建适用于 x86_64/macOS/Cygwin），因此更换下载 URL 无法解决，必须构建二进制文件。

## 修复后的行为 {#behaviour-after-the-fix}

`rsync_install.sh` 下载上游**源码** tar 包（`https://download.samba.org/pub/rsync/src/rsync-3.2.9.tar.gz`，SHA-256 `fd5572a74f80436b13e3265fc8aaf85bfe74be27895831abcb6db34717cd790e`，与上游项目为 `v3.2.9` 版本源码包公布的哈希值一致），将其缓存为 `rsync-src-3.2.9.tar.gz`（不同于旧的预构建 `rsync-3.2.7.tar.gz` 缓存项），并使用仓库的 aarch64 工具链针对构建镜像中的 arm64 OpenSSL 3 开发文件交叉编译（`libssl-dev:arm64`，已由 `.github/dev/Dockerfile` 安装）。

三个不变量（均由脚本或测试强制执行）：

1. **二进制文件链接固件提供的 OpenSSL。** 构建后的
   二进制文件记录 `NEEDED libcrypto.so.3`（以及仅有的 `libc.so.6`）和版本要求 `OPENSSL_3.0.0`，原厂 `libcrypto.so.3`（OpenSSL 3.2.1）提供该版本。安装程序拒绝安装未链接 `libcrypto.so.3` 或仍链接 `libcrypto.so.1.1` 的二进制文件，因此未来环境变化会导致构建失败，而不是发布无法启动的二进制文件。
2. **其他库不能从构建主机混入。** 固件未提供的每个
   可选库（xxhash、zstd、lz4、ACL、xattrs）均在配置时明确禁用，并通过 `--with-included-popt --with-included-zlib` 选择内置 popt 和 zlib，因此构建绝不会链接主机动态库 `libpopt` 或 `libz`。旧的预构建二进制文件也未链接这些库，因此功能集不变：`rsync --version` 报告 `openssl-crypto`，校验和列表为 `md5 md4 sha1 none`，与之前相同。
3. **二进制文件保持精简且仅针对目标平台。** 它使用交叉
   `strip` 剥离（与 `60-app-camera` 的 `01-v4l2-mpp.sh` 约定相同），`create_firmware.sh` 中最终 rootfs 检查会拒绝非 ARM 二进制文件。

一个构建细节：Debian 的 `libcrypto.so.3` 本身在链接时需要 `libz` 和 `libzstd`，因此构建传递 `-Wl,-rpath-link,<multiarch-lib-dir>`。该标志仅用于链接时，二进制文件不记录 rpath；运行时加载固件自己的（Buildroot）`libcrypto.so.3`，它只需要 `libc.so.6`。

## 验证 {#verification}

`test/test_rsync.sh <stock-rootfs-dir> <rsync-binary> [old-rsync-binary]` 无需打印机即可运行：它检查 `NEEDED` 条目，针对原厂 rootfs 库检查每个 `GLIBC_*` / `OPENSSL_*` 版本要求，以原厂 rootfs 为 sysroot 在 `qemu-aarch64` 下运行 `rsync --version`，并执行功能性的 `rsync -a --checksum` 同步（内容、符号链接、干净重运行）。以旧二进制文件作为第三个参数时，它还运行阴性对照：旧二进制文件必须在同一测试环境中以 #632 `libcrypto.so.1.1` 错误失败，证明测试环境能发现该错误。
