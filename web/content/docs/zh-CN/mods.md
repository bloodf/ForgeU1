---
title: "模组"
---

# 模组 {#mods}

`overlays/mods/<name>/` 是存放个人实验性叠加层的空间，这些叠加层不属于受维护的 `firmware-extended` 构建。它让维护自己分支或功能集的人可以将工作放在一个可组合的叠加层目录中，而无需维护完整的独立分支。

## 命名 {#naming}

对于个人模组，请以 GitHub 用户名而不是新增功能命名目录：

```text
overlays/mods/<username>/
```

这样可以避免个人模组名称冲突，并明确所有权。对于项目发布了特定配置的受维护模组，可以使用功能名称。目前包括 `devel`、`qemu`、`afc` 和 `multiace`。

## 添加模组 {#adding-a-mod}

1. 创建包含自己编号叠加层的 `overlays/mods/<username>/`
   （`patches/`、`root/`、`scripts/`、`pre-scripts/`），遵循与其他叠加层类别相同的结构，参见[叠加层结构](development.md#overlay-structure)。
2. 使用它构建自己的固件：
   ```bash
   ./dev.sh make build PROFILE=extended-<username>
   ```
3. 模组可组合，按给定顺序应用，因此可以
   与其他模组及受维护模组串联，例如 `extended-<username>-devel`。

### 目录布局 {#directory-layout}

模组只是用户名下包含编号叠加层的目录，与其他叠加层类别相同。例如，名为 `alice` 的模组添加自定义 MOTD 并禁用原厂服务，其结构可能如下：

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

每个编号目录（`01-custom-motd/`）按以下顺序应用：先执行 `pre-scripts/`，然后应用 `patches/`，再复制 `root/`，最后运行 `scripts/`。同一模组有多个编号目录时，整个流程按数字顺序重复。

### 补丁 {#patches}

`patches/` 下的文件是统一差异文件（`diff -u` / `git diff` 格式），从固件根目录使用 `patch -p1` 应用。`patches/` 内的路径对应固件中的路径，因此 `patches/etc/init.d/S50motd.patch` 修补 `$ROOTFS_DIR/etc/init.d/S50motd`：

```diff
--- a/etc/init.d/S50motd
+++ b/etc/init.d/S50motd
@@ -1,4 +1,4 @@
 #!/bin/sh
-echo "Welcome to Snapmaker U1"
+echo "Welcome to Snapmaker U1 (alice's build)"
 exit 0
```

基于原厂文件生成补丁（例如来自 `./dev.sh make extract`，参见[提取固件](development.md#extract-firmware)），然后只保留需要的修改块。

### 根文件 {#root-files}

`root/` 下的文件原样复制到固件根文件系统，保留路径和权限模式，例如 `root/etc/motd` 变为 `$ROOTFS_DIR/etc/motd`。新文件使用此方式；修改原厂固件中已有的文件请使用 `patches/`。复制前，确保模组的 `root/` 目录树中任何初始化脚本或二进制文件已设为 `chmod 755`（并以该状态提交），复制操作不会替你修复权限。

### 脚本 {#scripts}

`scripts/` 下的文件（以及在应用 `patches/` 和 `root/` 之前运行的 `pre-scripts/`）是可执行 shell 脚本，在导出 `$ROOTFS_DIR` 的 `create_firmware.sh` 环境中运行：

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

对普通文件复制或补丁无法表达的操作使用 `scripts/`，例如仅在构建时才知道的值、下载并编译依赖项到 rootfs，或软件包安装步骤。静态文件应放在 `root/` 中。

## 规则 {#rules}

- 本项目不维护个人模组。模组作者负责
  使其与最新固件保持兼容。
- 不保证模组可以一起工作。如果组合两个模组导致
  问题，应由相关模组解决，而不是由本仓库解决。
- 默认情况下，稳定版本不包含模组。受维护的
  `afc` 和 `multiace` 配置作为独立的实验性固件镜像随稳定版本和滚动构建发布。
- 达到一定成熟度的模组可通过普通 PR
  纳入 `overlays/firmware-extended/`。
