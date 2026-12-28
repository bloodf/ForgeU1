---
title: "通过 multiACE 使用 Anycubic ACE"
---

# 通过 multiACE 使用 Anycubic ACE {#anycubic-ace-via-multiace}

此实验性集成包含在 `extended-multiace` ForgeU1 配置中（ForgeU1 发布版和 `rolling` 构建均包含）。仅在 Firmware Config 中选择 multiACE 提供程序包时才会下载；该包不包含在固件镜像中。

此集成打包了 [multiACE](https://github.com/decay71/multiACE)，即由 [Decay (@decay71)](https://github.com/decay71) 创建并与贡献者共同开发的上游 Anycubic ACE 实现。最初的 U1 打包由 `@paxx12` 创建；上游 ACE 实现由 multiACE 作者完成。

此集成固定一个已发布的 multiACE 版本，用于在 `extended-multiace` 镜像上进行硬件验证。初步打印机测试确认，修复串行设备权限问题后 ACE 2 Pro 可进入就绪状态；耗材操作和重新连接行为仍在测试。尽管提供程序版本为正式发布版，此集成仍属实验性功能。

multiACE 遵循 ForgeU1 中其他可选第三方应用的一般模式：在固件源代码中固定提供程序版本，按需下载，并使用 SHA256 校验和验证。

## 启用 {#enable-it}

1. 从 [ForgeU1 Releases](https://github.com/bloodf/ForgeU1/releases) 安装 `extended-multiace` 镜像。
2. 打开 **Firmware Config**，然后打开**集成**。
3. 将 **multiACE 集成**设为**启用**。
4. 确认操作并允许打印机重启。

`stable` 和 `rolling` ForgeU1 通道均包含匹配的 `extended-multiace` 镜像。

启用此选项前，请删除任何单独安装或手动启动的 multiACE 副本。不得同时运行两个副本：它们可能同时尝试提供相同的 Klipper 模块或网页端口。

对于使用 ACE 2 Pro 测试的适配器（USB ID `1a86:7523`），请在 `/home/lava/printer_data/config/extended/ace.cfg` 中现有的 `[ace]` 部分下添加 `v2_extra_usb_ids: 1a86:7523`。默认设置有意不将所有通用串行适配器识别为 ACE。ForgeU1 为此确切 USB ID 安装持久 udev 规则，使 `lava` 账户在启动和 USB 重新连接后可以打开串行设备。同一规则也涵盖用于菊花链的四端口 CH9104 适配器（USB ID `1a86:55d5`）。刷入此更改后请验证该行为；测试打印机此前需要一次手动修正权限，ACE 才能进入就绪状态。

启用 multiACE 时，ForgeU1 会检查已安装的包是否与固件审查后固定的版本不同，并在需要时升级。如果已启用 multiACE，**升级固定的 multiACE 包**快捷操作会执行相同升级并随后重启。

首次安装还会将提供程序受约束的网页依赖安装到带版本号的 MultiACE 包中。这可能比后续启动耗时更长，且要求打印机能够下载包和依赖。因此，这些依赖在重启后仍然保留，无需固件的调试持久化模式。

## ForgeU1 管理的内容 {#what-forgeu1-manages}

固件负责集成边界，提供程序负责其 ACE 行为：

- 确切的提供程序发布 URL 和 SHA256 校验和固定在
  固件包定义中。
- 发布包安装在 `/oem/apps/multiace/` 下，带有 `latest` 链接。
- 提供程序 Klipper 模块仅以只读方式挂载到原厂路径上，
  条件是选择了 `components ace: multiace`。
- 原厂文件不会被覆盖。禁用组件会移除
  挂载，并在下一次 Klipper 启动时恢复原厂路径。
- 持久配置保存在
  `/home/lava/printer_data/config/extended/multiace/`.
- 仅当受管理集成启用时，提供程序配置才会链接到
  常规扩展 Klipper 包含目录。
- 网页界面通过经过身份验证的 Fluidd 或 Mainsail 源
  `/multiace/` 提供；其后端仅监听 localhost。
- 受管理的提供程序包禁用独立安装、卸载、
  自更新和文件复制模式切换。multiACE 到工具头的运行时模式切换仍然可用。ForgeU1 通过审查后的版本和校验和固定值管理包升级。
- ForgeU1 保留对旧测试归档创建的持久配置中
  过时更新包装宏的幂等清理；它不传递旧版禁用更新环境标志。受管理的提供程序包不包含这些包装宏，并自行强制执行受管理模式。

此集成在其持久状态目录中使用平台无关的 `.multiace-managed` 标记。Decay 的受管理包 PR 定义了此提供程序约定：

- `MULTIACE_MANAGED=1`
- `MULTIACE_MANAGED_MARKER`
- `MULTIACE_APP_DIR`
- `MULTIACE_CONFIG_DIR`（包含 `printer.cfg` 的目录，
  U1 上为 `/home/lava/printer_data/config`）
- `MULTIACE_PRINTER_DATA`

标记和路径使 multiACE 能区分平台管理的安装与独立安装，而无需将提供程序代码与固件专属路径或名称耦合。ForgeU1 将五变量约定传给受管理的网页服务，并保留提供程序针对 Klipper 的默认 U1 路径。

## 禁用或移除 {#disable-or-remove-it}

在 Firmware Config 中将 **multiACE 集成**设为**禁用**并确认重启。ForgeU1 服务会停止网页界面、移除提供程序挂载并删除下载的包。持久 ACE 配置会有意保留，以便检查或在重新启用集成时复用。

如果包存在但无法激活，激活钩子会采取故障关闭策略：卸载所有部分完成的提供程序挂载，并保留可用的原厂 Klipper 路径。冲突文件或已被占用的提供程序网页端口会作为错误处理，不会静默替换其他安装。

## 当前固定版本和范围 {#current-pin-and-scope}

ForgeU1 固定来自 [`v2.01.1` 预发布版](https://github.com/decay71/multiACE/releases/tag/v2.01.1)的 multiACE 版本 `2.01.1`（来自 `release1.99` 的热修复），由源代码提交 [`ce7017c`](https://github.com/decay71/multiACE/commit/ce7017c39d386ab10eaf2862741d4ef58f736cf5) 构建。确切的受管理归档 URL 和 SHA256 固定在包定义中；安装程序不会跟随变动的 `latest` 发布版或未经验证的分支。该发布版包含 Gen 1 通道、网页预检助手和拆分的 Klipper 模块（`ace_drivers.py`、`ace_unit.py`、`ace_swap.py` 等），作为受管理包的必需文件。ForgeU1 将它们逐个绑定挂载到 Klipper `extras` 树中。

启用 multiACE 时，`filament_feed_ace.py` 和 `extruder_ace.py` 会替换 `filament_feed.py` 和 `extruder.py`，因此以下 ForgeU1 补丁不生效：

- `09_park_detector_settle`
- `12_per_extruder_pa_lockout`
- `09_fan_gcode_sync`（仅 `extruder.py` 补丁段）
- `18_filament_feed_phase3_duty_ramp`
- `39-feature-filament-feeders` 提供的更高 `preload_length` 上限

`v2.01.1` 受管理归档包含 `tools/merge_ace_cfg.py`，因此 ForgeU1 在刷新包时调用提供程序助手，将新模板选项合并到现有用户 `ace.cfg` 中。

这是用于硬件测试的集成草案。包结构、校验和验证、shell 语法及提供程序侧受管理边界测试已检查；ACE 装载、卸载、换工具、恢复和长时间打印行为仍需在连接的打印机上测试。

请在 multiACE 问题跟踪器 https://github.com/decay71/multiACE/issues. 报告 ACE 协议、设备检测和 multiACE 界面行为问题。在 ForgeU1 问题跟踪器 https://github.com/bloodf/ForgeU1/issues. 报告固件打包、组件选择、设备权限和激活问题。

`extended-multiace` 镜像与 AFC 配置分开；没有同时包含两者的镜像。
