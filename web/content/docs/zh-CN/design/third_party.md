---
title: "第三方集成"
---

# 第三方集成 {#third-party-integrations}

此固件中的第三方集成通过带密码学校验的按需下载系统处理。

## 设计原则 {#design-principles}

对打印机核心操作非必需且体积较大的外部组件不包含在固件镜像中。它们会：

1. 在用户启用时按需获取
2. 固定到特定版本
3. 使用 SHA256 校验和验证

这减少了固件镜像大小，允许独立更新组件，并保持核心功能与可选功能分离。

## 实现模式 {#implementation-pattern}

外部组件由所有集成共享的单一包管理器 `extended-pkg` 安装。获取归档、验证校验和、解包并重新指向 `latest` 均在其中完成；集成只需在定义文件中声明*获取什么*，`extended-pkg` 从 `/usr/local/share/extended-pkg/<name>` 加载该文件。

`extended-pkg` 随 `01-system-utils` 叠加层提供；每个定义随拥有该应用的叠加层提供。

### 示例 {#example}

VPN 集成（`extended-pkg tailscale`）展示了这种模式：

```bash
PKG_LABEL="Tailscale"
PKG_VERSION=1.92.5
PKG_URL="https://pkgs.tailscale.com/stable/tailscale_${PKG_VERSION}_arm64.tgz"
PKG_SHA256=13a59c3181337dfc9fdf9dea433b04c1fbf73f72ec059f64d87466b79a3a313c
PKG_BINARIES="tailscale tailscaled"
```

特点：
- 版本固定为 `1.92.5`
- 从上游软件包仓库下载
- 硬编码 SHA256 校验和以供验证
- 不包含在固件镜像中
- 安装到 `/oem/apps/tailscale/tailscale-${PKG_VERSION}`，`/oem/apps/tailscale/latest` 指向该位置

### 定义参考 {#definition-reference}

必须提供三个变量：

| 变量 | 含义 |
| --- | --- |
| `PKG_VERSION` | 固定版本。 |
| `PKG_URL` | 归档 URL，可以是 `.zip` 或 gzip 压缩的 tar 包。 |
| `PKG_SHA256` | 该归档的预期校验和。 |

其余变量可选，默认值从 `<name>` 派生：

| 变量 | 默认值 | 含义 |
| --- | --- | --- |
| `PKG_LABEL` | `<name>` | 消息中使用的可读名称。 |
| `PKG_APP_DIR` | `/oem/apps/<name>` | 安装根目录。 |
| `PKG_PREFIX` | `<name>` | 不含 `-$PKG_VERSION` 的版本化目录名。归档未解包到 `<name>-<version>` 时设置。 |
| `PKG_STRIP_COMPONENTS` | `1` | 解包时丢弃的前导目录数，`1` 或 `0`。归档文件位于顶层而不是单个目录中时设置 `0`。 |
| `PKG_BINARIES` | *（无）* | 相对于安装目录的路径；这些路径必须存在且可执行，软件包才算已安装。为空时只要求目录存在。 |
| `PKG_CLEAN_PATHS` | *（无）* | `clean` 删除的其他路径，例如安装根目录之外的状态目录。 |
| `PKG_LEGACY_DIR` | *（无）* | `latest` 之前的安装目录。在升级替换之前使用，并在替换后删除。 |

除下载外还需执行其他操作的定义可以定义：

```bash
pkg_post_install() {
    local staging=$1
    ...
}
```

它在提取后、安装移入目标位置之前针对暂存目录运行；返回非零值会使安装失败。OctoEverywhere 使用它构建虚拟环境。

### 添加集成 {#adding-an-integration}

1. 在以下位置放置定义：
   `overlays/firmware-extended/<overlay>/root/usr/local/share/extended-pkg/<name>`，至少设置 `PKG_VERSION`、`PKG_URL` 和 `PKG_SHA256`。
2. 设置 `PKG_BINARIES`，使 `check` 能区分完整安装和部分安装。
3. 从叠加层的固件配置操作中调用 `extended-pkg <name> download`，
   并在启动应用的各处调用 `extended-pkg <name> exec <binary>`。
4. 按以下要求记录组件。

不应需要更改 `extended-pkg` 本身；如确需更改，应通过新的 `PKG_*` 选项实现，而不是根据应用名称添加特例。

## 严格版本控制 {#strict-versioning}

每个外部组件固定到特定版本：
- 版本号硬编码在软件包定义中
- 不自动更新
- 升级需要包含新版本和校验和的固件更新
- 相同固件版本获取相同外部组件版本

下载使用 SHA256 校验和验证。验证失败时，安装中止。

## 包管理器接口 {#package-manager-interface}

`extended-pkg <name> <command>` 提供：

- `check` - 验证组件是否已安装
- `needs_upgrade` - 报告已安装版本是否与固定版本不同
- `download` - 下载、验证并安装组件
- `upgrade` - 重新下载并覆盖现有安装
- `clean` - 删除已安装的组件
- `exec <binary> [args...]` - 运行已安装组件中的二进制文件

## 文档要求 {#documentation-requirements}

第三方组件必须记录在相关类别文件中（例如 `docs/vpn.md`、`docs/cloud.md`），包括：

1. **中立的技术描述** - 不使用宣传语言，说明组件的作用
2. **安装说明** - 如何启用和下载组件
3. **配置** - 所需的设置或配置步骤
4. **使用** - 安装后如何使用组件
5. **限制** - 已知约束或问题
6. **本文档引用** - 链接到此设计文档以获取技术细节

文档必须保持客观中立，避免营销材料或主观表述。
