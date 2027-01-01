---
title: "从源码构建"
---

# 从源码构建 {#building-from-source}

## 了解叠加层 {#understanding-overlays}

ForgeU1 通过叠加层修改 Snapmaker 原厂固件。每个叠加层可以执行以下一项或多项任务。

- 添加补丁以修改现有固件文件
- 将其他文件复制到固件根文件系统
- 运行构建时脚本以安装组件
- 在不修改基础固件源码的情况下启用功能

每个叠加层都是独立的，并通过编号控制应用顺序。这种模块化方式便于：
- 通过包含或排除叠加层来启用或禁用功能
- 添加自定义修改而不发生冲突

有关外部第三方组件，请参阅[第三方集成](design/third_party.md)。

有关外部 RFID API 和映射的详细信息，请参阅[外部 RFID 支持](design/filament_detect.md)。

有关依赖主板的功能，请参阅[打印机版本](design/printer_versions.md)。

## 前提条件 {#prerequisites}

- 支持子模块的 Git
- Docker，且其守护进程正在运行

`./dev.sh` 脚本构建并运行 Debian Trixie 容器，其中包含固件构建所用的原生构建工具和 ARM64 交叉编译器。它不会运行 ARM64 Debian 系统。

在 Windows 上，请使用集成 Docker Desktop 的 WSL2，并将仓库保存在 WSL Linux 文件系统中，例如 `~/src`。当 WSL 使用 Windows 挂载的文件系统（`drvfs` 或 `9p`）时，`./dev.sh` 启动器会检查仓库的文件系统类型，并在启动 Docker 前停止。请将仓库移至 WSL Linux 文件系统并重新运行命令。Git 会以 LF 行尾检出文本文件，包括无扩展名的脚本。创建 squashfs 镜像前，如果暂存脚本的 shebang 使用 CRLF，或无法完成文件系统扫描，构建程序会停止。

## 源码仓库 {#source-repository}

从 [ForgeU1 仓库](https://github.com/bloodf/ForgeU1)构建。用于 Vercel 的 Next.js 站点使用 `web/`，并部署到 [forgeu1.vercel.app](https://forgeu1.vercel.app)。打印机的离线 **帮助与文档**包由 `scripts/build_docs_bundle.py` 从 `docs/` 生成。

### 使用 Codeberg 镜像 {#using-codeberg-mirror}

要从 [Codeberg](https://codeberg.org/paxx12-snapmaker-u1)获取第三方 `paxx12` 摄像头和屏幕依赖项，请配置 Git 重写 `paxx12` URL 前缀。

```bash
git config --global url."https://codeberg.org/paxx12-snapmaker-u1/".insteadOf "https://github.com/paxx12/"
```

此全局设置会影响所有使用指定前缀的仓库。

## 快速开始 {#quick-start}

构建工具并下载固件：

```bash
./dev.sh make tools
./dev.sh make firmware
```

构建过程使用固定的 SHA256 值验证下载文件。仅在替代文件通过验证后才会替换缓存的下载文件。

构建 ForgeU1 `extended` 配置。

```bash
./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin
```

发布工作流将 `FIRMWARE_SOURCE_URL` 设为运行工作流的仓库 URL，镜像将其存储在 `/etc/FIRMWARE_SOURCE_URL` 中。其他构建没有此文件。

在开发环境中打开 shell：

```bash
./dev.sh bash
```

## 测试 {#tests}

不下载原厂固件，运行下载和缓存测试：

```bash
./dev.sh make test-downloads
```

运行完整测试套件：

```bash
./dev.sh make test
```

完整目标运行下载、缓存和构建保护回归测试，构建固件工具，并验证固定版本的原厂镜像在解包和重新打包后逐字节保持不变。如果尚未缓存原厂镜像，则会下载它。构建保护测试涵盖 WSL 文件系统拒绝和暂存脚本 CRLF shebang 检测。

拉取请求 CI 在构建当前滚动配置前运行此套件。同一拉取请求的新运行会取消被其取代的运行；不同拉取请求各自独立运行。

## 模组 {#mods}

`PROFILE` 参数按 `<firmware>[-<mod>]*` 解析：一个必需的固件名称，后跟零个或多个可选模组名称，各部分以 `-` 连接。固件名称选择 `overlays/firmware-<firmware>/` 中的叠加层，每个模组名称添加 `overlays/mods/<mod>/` 中的叠加层。模组可自由组合，例如 `extended-devel`、`extended-qemu` 或 `extended-devel-qemu`。

运行 `make mods` 列出当前可用的固件和模组。

命名约定及贡献自定义模组的规则请参阅[模组](mods.md)。

## 叠加层 {#overlays}

叠加层按作用范围和构建模组分类。每个叠加层都有编号，表示其在所属类别中的应用顺序。

### 叠加层类别 {#overlay-categories}

- **common/** - 应用于所有固件构建的核心修改
- **firmware-\<name\>/** - 特定固件的修改，例如 `firmware-extended/`
- **mods/\<name\>/** - 可选、可组合的叠加层，通过将 `-<name>` 添加到 `PROFILE` 启用，例如 `mods/devel/`

## 构建选项 {#build-options}

- `extended-devel` - 从 `overlays/mods/devel/` 添加 `devel` 模组叠加层
  - 例如 `./dev.sh make build PROFILE=extended-devel`
- `extended-qemu` - 从 `overlays/mods/qemu/` 添加 `qemu` 模组叠加层（用于 QEMU 开发环境的 eth0 热插拔和 virtio-touch hwdb 映射）
  - 例如 `./dev.sh make build PROFILE=extended-qemu`
  - QEMU 配置的 SquashFS 使用 gzip，因为固定版本的模拟器内核无法挂载 Zstandard 镜像。打印机配置仍使用 Zstandard。
  - QEMU 保留虚拟时钟提供的主机时间，以便浏览器接受新的登录会话。
- `extended-afc` - **实验性；包含在 ForgeU1 发布版本中。** 从 `overlays/mods/afc/` 添加 `afc` 模组叠加层，通过 CAN 总线集成适用于实体 AFC 硬件（集线器、缓冲器、料道控制）的完整 [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On)。请参阅下方的[实验性 AFC 模组](#experimental-afc-mod)。
  - 例如 `./dev.sh make build PROFILE=extended-afc`
- `extended-multiace` - **实验性；包含在 ForgeU1 发布版本中。** 从 `overlays/mods/multiace/` 添加维护中的 `multiace` 模组，以支持 Anycubic ACE。这是与 `extended-afc` 不同的配置。
  - 例如 `./dev.sh make build PROFILE=extended-multiace`

### Devel 模组功能 {#devel-mod-features}

运行使用 `devel` 模组构建的固件时，可以使用其他开发工具：

**Entware 包管理器**

> Entware 被视为高度不可信的组件，
> 将来可能随时被移除，恕不另行通知。

devel 模组包含 Entware 支持，可用于安装其他软件包。启动 devel 固件后，初始化 Entware：

```bash
entware-ctrl init
```

这将在 `/userdata/extended/entware` 中设置 Entware 环境并安装引导软件包。

其他 entware-ctrl 命令：

- `entware-ctrl start` - 激活 Entware（挂载 /opt）
- `entware-ctrl stop` - 停用 Entware（卸载 /opt）
- `entware-ctrl nuke` - 完全删除 Entware 安装

初始化后，使用 `opkg` 从 Entware 仓库安装软件包。

### 实验性 AFC 模组 {#experimental-afc-mod}

> **实验性**：`afc` 模组不由 ForgeU1 维护（参见
> [模组](mods.md#rules)），可能随时损坏或被移除，恕不
> 另行通知。它作为可选配置随 ForgeU1 发布，
> 并在固件配置中保持禁用，直到明确启用。

与常规 `extended` 构建中包含的仅报告状态的兼容层 [AFC-Lite Stub](afc-lite.md) 不同，`afc` 模组为通过 CAN 总线连接了实体 AFC 硬件（集线器、缓冲器、料道控制）的用户添加**真正的** [AFC-Klipper-Add-On](https://github.com/AFCProject/AFC-Klipper-Add-On)。它会：

- 构建时从上游克隆 `AFC-Klipper-Add-On` 到
  `/home/lava/AFC-Klipper-Add-On`.
- 添加 udev 规则，以 1 Mbps 启动板载 CAN 总线芯片，使外部
  AFC MCU 可被访问——接线和 MCU 刷写说明请参阅 [`overlays/mods/afc/docs/canbus.md`](https://github.com/bloodf/ForgeU1/blob/develop/overlays/mods/afc/docs/canbus.md)。
- 修补 Moonraker 的 gcode 元数据解析器和 Klipper 的挤出机处理，
  以兼容 AFC 的虚拟料道挤出机。
- 在 Fluidd/Mainsail 固件配置的
  **集成**下提供 **Enable AFC-Klipper-Add-On Plugin** 开关，运行 AFC-Klipper-Add-On 自带的安装程序，将其接入 Klipper。即使在 `extended-afc` 构建中，此开关默认也处于禁用状态。AFC Lite 和完整插件互斥：启用完整插件会删除 AFC Lite 的配置，而完整插件处于活动状态时无法启用 AFC Lite——请先禁用完整插件。

### 目录结构 {#directory-structure}

```text
├── common/                          Core overlays applied to all builds
├── firmware-${firmware}/            Firmware-specific overlays
└── mods/${mod}/                     Optional overlays enabled by `-${mod}` in PROFILE
```

### 叠加层结构 {#overlay-structure}

每个叠加层目录可以包含：

- `patches/` - 应用于提取固件的补丁文件
- `root/` - 复制到固件根文件系统的文件
- `scripts/` - 固件构建期间执行的脚本
- `pre-scripts/` - 主构建过程之前执行的脚本

### 应用顺序 {#application-order}

叠加层按以下顺序应用：

1. `common/` 中的所有叠加层（按数字顺序）
1. `firmware-${firmware}/` 中的固件专属叠加层（按数字顺序）
1. 对 `PROFILE` 中按给定顺序排列的每个 `-${mod}`，应用 `mods/${mod}/` 中的模组专属叠加层（按数字顺序）

### Firmware Config 函数 {#firmware-config-functions}

叠加层通过 `/usr/local/share/firmware-config/functions/` 中的 YAML 文件向 Firmware Config 页面添加条目。每次加载页面都会计算每个条目的 `get_cmd` 和 `if`，而 Firmware Config 在 96 MB 内存限制内运行，因此应优先使用不启动进程的写法：

- 当 `get_cmd` 恰好是 `[/usr/local/bin/extended-config.py, get, <file>, <section>, <key>, <default>]` 时，会在进程内读取（解析器和默认值与该脚本相同）。
- 使用 `config` 的 `if` 直接比较 `extended2.cfg` 中的值，不运行命令。

状态区段、设置、操作、快捷操作和链接仅在可选的 `if` 通过时显示。条件可以是以下任意一种：

```yaml
# Shell 命令，退出码为 0 时为真
if: test -e /var/run/printer-v1

# 配置值。未设置该键时使用 `default`（省略则为空），
# `file` 读取 extended2.cfg 以外的配置文件，必须是绝对路径
if: {config: [components, upgrade], default: none, is: stable}

# `is` 匹配列表中的任意值，`not` 表示不匹配其中任何一个
if: {config: [components, upgrade], default: none, not: [none, beta]}

# AND：列表中的每个条件都通过。`all:` 与普通列表作用相同
if:
  - test -e /etc/FIRMWARE_UPGRADE_URL
  - {config: [components, upgrade], default: none, is: [stable, beta]}

# OR：至少一个通过。`any` 和 `all` 可以嵌套
if:
  any:
    - all:
        - test -e /var/run/printer-v1
        - {config: [camera, usb], default: none, is: paxx12}
    - {config: [camera, internal], default: paxx12, is: paxx12}
```

`any` 和 `all` 在遇到第一个能决定结果的条件时停止，因此应把配置检查放在命令之前。普通列表只能用在顶层；在 `any` 或 `all` 内部请使用 `all:`。

值按文本比较。YAML 布尔值会变成 `true` 和 `false`，因此当配置文件中包含 `yes`、`no`、`on` 和 `off` 这些词时，请给它们加引号。

当条件无效或无法计算时，条目会被隐藏并记录原因，例如键未知、列表为空、命令耗时超过 5 秒或配置文件无法解析。带有 `if` 的状态区段在其所有项目都没有值时也会隐藏。

运行设置或操作之前会再次检查条件，因此打开着的页面无法运行已不可用的条目。`if` 取代了 `if_cmd`、`if_config` 和链接的 `condition`。仍带有这些键之一的条目会被隐藏并记录日志。

### 集成上游 Klipper 补丁 {#integrating-upstream-klipper-patches}

`firmware-extended/` 中的 `11-patch-klipper` 叠加层反向移植上游 Klipper 提交。添加新补丁：

1. **从 GitHub 将提交下载为补丁：**
   ```bash
   wget https://github.com/Klipper3d/klipper/commit/16fc46fe5.patch -O 01_16fc46fe5.patch
   ```
   在提交 URL 后附加 `.patch`，GitHub 即可将任何提交作为补丁提供。

2. **使用顺序前缀和提交哈希命名：**
   ```text
   01_16fc46fe5.patch
   02_6d1256ddc.patch
   03_16b4b6b30.patch
   ```

3. **放入叠加层中的目标路径：**
   ```text
   overlays/firmware-extended/11-patch-klipper/patches/home/lava/klipper/
   ```
   `patches/` 目录映射到固件根目录，因此 `patches/home/lava/klipper/` 将补丁应用到 Klipper 安装目录 `/home/lava/klipper/`。

4. **编辑补丁以删除无关的修改块：**
   上游提交通常包含不适用的 `docs/` 和配置更改。删除这些修改块，只保留 `klippy/` 中的 Python 代码更改。

5. **在叠加层 README 中记录：**
   更新 `11-patch-klipper/README.md`，添加上游提交的链接。

## 项目结构 {#project-structure}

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

## 配置 {#configuration}

编辑 `vars.mk` 以配置基础固件和内核。

## 提取固件 {#extract-firmware}

提取并检查基础固件：

```bash
./dev.sh make extract
```

输出：`tmp/extracted-<version>/`（来自 `vars.mk` 的 `FIRMWARE_VERSION`）

## 升级固件 {#upgrade-firmware}

构建固件并直接部署到已连接的打印机：

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@<printer-ip> <profile>
```

示例：

```bash
./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

默认情况下，脚本使用 `snapmaker` 作为 SSH 密码。要使用其他密码：

```bash
PASSWORD=mypassword ./dev.sh ./scripts/dev/upgrade-firmware.sh root@192.168.1.100 extended
```

## 发布流程 {#release-process}

项目使用 GitHub Actions 和语义化版本（`vMAJOR.MINOR.PATCH`）发布：

1. 在 [CHANGELOG.md](../CHANGELOG.md) 中添加发布章节（或让 `scripts/generate_changelog.py` 对上一个 SemVer 标签之后的提交分类）
2. 在 `main` 上推送版本标签，例如 `v1.0.0`（或手动触发 `.github/workflows/release.yaml`）
3. 构建 ForgeU1 配置（`extended`、`extended-afc`、`extended-multiace`）、模块化层和应用清单
4. 生成分类发布说明和校验和，并发布到 GitHub Releases

## 工具 {#tools}

### rk2918_tools {#rk2918_tools}

- `afptool` - Android 固件打包工具
- `img_maker` - 创建 Rockchip 镜像
- `img_unpack` - 解包 Rockchip 镜像
- `mkkrnlimg` - 创建内核镜像

### upfile {#upfile}

用于 Snapmaker 更新文件的固件解包工具。
