---
title: "固件配置"
---

# 固件配置 {#firmware-configuration}


> 如果仍使用 `extended.cfg`，请将设置迁移到 `extended2.cfg` 或使用 Firmware Config。从 ForgeU1 1.0.5 升级时会保留现有的 `extended2.cfg`。

可以通过两种方式配置 ForgeU1。

1. **Firmware Config Web 界面** - 基于 Web 的工具，用于管理设置、固件升级和故障排查
2. **extended2.cfg** - 用于自定义固件行为的配置文件

## Firmware Config Web 界面 {#firmware-config-web-interface}

通过 `http://<printer-ip>/firmware-config/` 访问 Firmware Config 工具，或使用 Fluidd 和 Mainsail 顶栏中的 **Firmware Config** 按钮。按钮会在新标签页中打开。Fluidd 在所选 Moonraker 连接使用与此页面相同的主机名时显示该按钮，端口不影响；选择其他主机名时则隐藏。

界面分为五个视图（**概览**、**设置**、**操作**、**更新与备份**和**帮助与文档**），使用响应式导航栏（小屏幕上为底栏），并提供统一命令面板搜索（`/` 或 `Ctrl+K`/`⌘K`）、类别筛选、显示与默认值不同设置的**仅显示已修改项**开关、打印期间被阻止的控件上的 `Idle only` 标记、上下文侧滑帮助抽屉（行、对话框和页眉上的 `?`），以及 `Auto` / `Dark` / `Light` 主题选择器。两个选项的设置使用分段单选开关；三个或更多选项使用下拉菜单。所有资源和文档均在本地加载，不使用外部字体、CDN 或脚本。

Firmware Config 和耗材管理器默认跟随浏览器语言。使用语言选择器可覆盖该设置。两个页面在同一浏览器和同一源上共享该首选项（`u1-locale`）。希伯来语使用从右到左的布局。缺失的翻译和离线指南使用英语。在 [ForgeU1 网站](https://forgeu1.vercel.app)阅读翻译后的指南。

| Fluidd | Mainsail |
| --- | --- |
| ![Fluidd 顶栏中的 Firmware Config](screenshots/firmware-config-topbar.png) | ![Mainsail 顶栏中的 Firmware Config](screenshots/firmware-config-topbar-mainsail.png) |

**注意**：仅启用高级模式时才能使用 Firmware Config 界面。在打印机触摸屏上进入**设置 > 维护 > 高级模式**并启用，然后重启打印机。

![Firmware Config 概览](screenshots/firmware-config.png)

### 状态 {#status}

显示系统信息，包括：
- 基础固件版本
- 构建版本和配置
- 当前固件槽位（A/B）
- 设备名称

### 快速链接 {#quick-links}

根据当前设置动态显示的链接：
- **Web 界面** - 打开 Fluidd/Mainsail
- **内置摄像头** - 摄像头流（启用硬件加速 `v4l2-mpp` 服务时）
- **USB 摄像头** - USB 摄像头流（启用时）
- **远程屏幕** - 远程屏幕访问（启用时）
- **推送通知** - 通知设置（[推送通知](notifications.md)）

### 设置 {#settings}

保存后，对话框会等待更新后的设置。如果保存成功但页面无法重新加载设置，请关闭对话框并选择**刷新**，不要重复更改。刷新请求在 30 秒后超时。各列表加载后，相应操作及其确认提示随即可用。

直接从 Web 界面切换设置：

| 设置 | 选项 | 说明 |
|---------|---------|-------------|
| 前端 | Fluidd、Mainsail | 切换 Web 界面 |
| Web 主题 | Snapmaker U1 深色、Snapmaker U1 浅色、原厂 | 为 Fluidd 和 Mainsail 选择 Snapmaker U1 Studio 主题（`[web] theme`，默认 `u1-dark`）。切换后重新加载 Fluidd 或 Mainsail；**原厂**恢复应用原生偏好 |
| 需要登录（仅 Fluidd） | 已启用、已禁用 | 访问 Moonraker API 时要求登录 |
| USB 设备规则 | 已禁用、已启用 | 在启动时应用 [USB 串口权限或集线器电源设置](data_persistence.md#usb-device-rules)，无需启用触摸屏调试模式 |
| HTTPS 证书 | 已禁用、自签名、手动、ACME | 设置 [HTTPS 和可选客户端证书](https.md) |
| Syncthing | 已禁用、已启用 | 与配对设备[同步所选文件夹](syncthing.md) |
| 询问 AI | 已禁用、已启用 | 显示[只读浏览器助手](assistant.md) |
| 内置摄像头曝光 | 自动、手动 | 选择内置硬件加速摄像头的曝光控制 |
| 内置摄像头 | 硬件加速（v4l2-mpp）、Snapmaker、已禁用 | 选择摄像头服务（保留 `paxx12` INI 值以兼容） |
| 内置摄像头分辨率 | 1080p30、1080p25、1080p15、1080p5 | 内置摄像头帧率（仅限 `v4l2-mpp` 服务；为支持 AI 检测，分辨率固定为 1080p） |
| 摄像头 RTSP 流 | 已启用、已禁用 | 启用 RTSP 流 |
| USB 摄像头 | 已启用、已禁用 | 启用 USB 摄像头支持 |
| USB 摄像头分辨率 | 1080p30、1080p25、1080p5、720p30、720p25、720p5、360p30、360p25、360p5 | USB 摄像头的分辨率和帧率（仅限 `v4l2-mpp` 服务） |
| 远程屏幕 | 已启用、已禁用 | 启用远程屏幕访问 |
| 保护活动打印 | 已启用、已禁用 | 拒绝会停止活动打印的 Firmware Config 更改及 Fluidd/Mainsail 主机重启或关机请求（[详情](#protect-active-prints)） |
| 扩展配置恢复 | 已启用、已禁用 | 显示备份和恢复区域（[详情](#backup-and-restore)） |
| 从 Fluidd 重启和关闭主机 | 已启用、已禁用 | 通过允许列表中的 `sudo` 辅助程序启用 Fluidd 和 Mainsail 主机重启或关机按钮 |
| 保护摄像头流 | 已启用、已禁用 | 通过 `/webcam4/` 访问 `/webcam/` 时要求登录 Moonraker（仅限 Fluidd；RTSP `:8554`/`:8555` 绕过 nginx） |
| Klipper 指标导出器 | 已启用、已禁用 | 启用 Prometheus 指标 |
| VPN 提供商 | 无、Tailscale | 启用 VPN 远程访问（实验性），可选自定义控制服务器 URL（Headscale） |
| 云 | 无、OctoEverywhere | 启用基于云的远程访问（实验性）；可与 Web 身份验证同时使用 |
| 网络 | 主机名、mDNS 主机名别名 | 配置 DHCP/系统主机名（[主机名](hostname.md)）和 `<mdns_hostname>.local` 广播 |
| Snapmaker 组件 | 耗材检测、RFID 标签写入器、无标签时清除料盘、热床类型、耗材进料器、触摸屏 GUI（实验性）、触摸屏语言 | 选择内置 Snapmaker 硬件和界面组件（[翻译](touchscreen_translations.md)） |
| 集成 | 固件升级、跳过已是最新版本的 MCU 刷写、通过 Fluidd/Mainsail 使用 AFC Lite、Spoolman 集成、Spoolman 标签存储、Spoolman 卡片缓存清理、保留标签子类型、分配 Fluidd 中选择的料盘、PandaBreath / DragonBreath 腔室加热器（及冷却等待开关） | 可选配件和服务集成 |
| 打印首选项 | 强制热床网格校准、自适应网格对象处理、强制延时摄影、按对象打印安全暂停、智能流量校准、排风扇手动锁定、排风扇最低转速 | 打印行为首选项（[调整](tweaks.md)） |
| 调整 | 最高速度、TMC AutoTune、TMC 降低电流、RFID 读卡器功率（槽位 3 和 4）、主板温度传感器、Z 轴加速度、空闲超时、圆弧分辨率、输入整形器图表、Klipper 生命周期钩子、禁用 Wi-Fi 省电 | 实验性 Klipper 调整（[调整](tweaks.md)） |
| 故障排查 | 故障工具头旁路 | 临时旁路工具头热敏电阻，使其余工具头仍可使用（[faulty_toolhead](faulty_toolhead.md)） |

![Firmware Config 设置](screenshots/firmware-config-settings.png)

更改立即应用，相关服务将重启。

Firmware Config 一次运行一个更改。其他更改运行时启动的新更改会被拒绝并返回 `Another operation is already in progress`。已启动的更改即使关闭页面也会运行至结束。

### 保护活动打印 {#protect-active-prints}

打印正在进行或暂停时，Firmware Config 和 Moonraker 会拒绝：

- 从 URL 或文件升级固件
- 恢复扩展配置备份
- **重启 Klipper**和**重启系统**
- Fluidd 和 Mainsail 主机重启和关机请求（Moonraker 返回 HTTP `409`）
- **将扩展设置重置为默认值**、**重置扩展设置并切换到备份固件**和**切换到备份固件**
- YAML 文件中标有 `block_while_printing: true` 的其他设置和操作

没有该标记的设置仍会在打印期间重启服务。Firmware Config 向 Moonraker 查询打印状态。如果 Moonraker 在 2 秒内未响应，更改会被允许，以便您仍可修复配置损坏的打印机。

如仍要在打印期间进行这些更改，请将**保护活动打印**设为**已禁用**。

### RFID 读卡器功率（槽位 3 和 4） {#rfid-reader-power-slots-3-and-4}

如果所有标签均可正确读取，请保持**原厂**。槽位 3 和 4 共用一个读卡器，槽位 4 有带标签料盘时，槽位 3 可能无法读取或显示槽位 4 的耗材。这种情况下请选择**降低**，将槽位 3 和 4 的读卡器功率降低至约四分之一。两者会一起更改，因为仅降低槽位 3 曾导致一位用户的槽位 4 无法读取。槽位 1 和 2 不会更改。

如果之后某个槽位无法读取自己的标签，请恢复**原厂**并检查标签位置。

检查更改：

1. 在槽位 3 和槽位 4 均加载带标签的料盘。
2. 打开耗材页面并多次按**读取料盘标签**。更改设置会重启读卡器，因此必须重新读取标签。
3. 分别仅使用槽位 3 的料盘和仅使用槽位 4 的料盘重复操作。

每个槽位每次都应显示自己的耗材。详情：[RFID 读卡器功率](design/rfid.md#rfid-reader-power)。

### 故障排查 {#troubleshooting}

可用操作：
- **显示 MCU 版本** - 显示微控制器固件版本
- **收集系统日志** - 生成并下载系统日志以便调试
- **导出扩展配置备份** - 下载扩展配置（[详情](#backup-and-restore)）
- **重启 Klipper** - 重启 Klipper 服务
- **重启 Moonraker** - 重启 Moonraker 服务
- **重启系统** - 重启打印机
- **还原更改** - 移除配置更改并禁用数据持久化
- **恢复到备份固件** - 恢复之前的固件版本

### 键盘快捷键 {#keyboard-shortcuts}

当焦点不在文本输入框、选择框或输入法组合输入中时：

| 快捷键 | 操作 |
| --- | --- |
| `/` 或 `Ctrl+K` / `⌘K` | 打开跨设置、操作和文档的统一搜索 |
| `?` | 打开当前页面的上下文帮助抽屉 |
| `ArrowUp` / `ArrowDown` | 在命令面板搜索结果中移动 |
| `Home` / `End` | 跳至第一个或最后一个搜索结果 |
| `Enter` | 打开选中的搜索结果 |
| `Escape` | 关闭最上层的抽屉、模态框或命令面板 |

### 备份与恢复 {#backup-and-restore}

**导出**会下载 `extended-config-backup.tar.gz`，即包含 `extended2.cfg` 以及 `klipper/` 和 `moonraker/` 中文件的 `extended` 文件夹副本。它包含这些文件中存储的所有密码和令牌，因此请勿公开分享。指向固件中文件的调整项会作为副本保存。恢复后它们保持备份中的状态，固件升级不再更新它们。要重新链接此类调整项，请将其禁用并重新启用。备份不包含指向 `extended/` 或 `/usr/local/share/` 中文件以外内容的符号链接，也不包含指向其他用户所拥有文件的硬链接。

恢复备份：

1. 选择 `.tar.gz` 文件并按**恢复**
2. 当前 `extended` 文件夹重命名为 `extended.backup.N`，备份取而代之
3. 重启打印机

文件大小最多 10 MB，解压后最多 10 MB，最多包含 500 个条目，每个文件最多 2 MB。包含链接、设备文件或文件夹外路径的归档将被拒绝，当前配置保持不变。

将**扩展配置恢复**设为**已禁用**，可隐藏该区域并拒绝恢复文件上传。

### 固件升级 {#firmware-upgrade}

使用以下两种方法之一升级固件：

**从 URL 下载：**
1. 输入固件 URL
2. 点击“下载并升级”
3. 系统下载并安装固件

**上传文件：**
1. 选择或拖放固件文件
2. 点击“上传并升级”
3. 文件将被上传并安装

升级成功后系统自动重启。

## 配置文件（extended2.cfg） {#configuration-file-extended2cfg}

如需高级配置，可直接编辑配置文件。

### 文件位置 {#file-location}

```
/home/lava/printer_data/config/extended/extended2.cfg
```

### 编辑配置文件 {#editing-the-configuration-file}

`extended2.cfg` 文件由固件自动创建。

某些 Firmware Config 选项，例如调整项和故障排查辅助功能，会将文件安装到 `extended/klipper/` 或 `extended/moonraker/`，而不是写入 `extended2.cfg`。

#### 通过 Fluidd/Mainsail {#via-fluiddmainsail}

1. 在打印机上进入**设置 > 维护 > 高级模式**并启用
2. 在 Web 浏览器中打开 Fluidd 或 Mainsail（`http://<printer-ip>`）
3. 进入**配置**选项卡
4. 转到 `extended` 目录并打开 `extended2.cfg`
5. 添加或修改配置选项（见下文）
6. 保存文件
7. 重启打印机

#### 通过 SSH {#via-ssh}

```bash
ssh lava@<printer-ip>
vi /home/lava/printer_data/config/extended/extended2.cfg
```

保存后重启打印机。

### 配置选项 {#configuration-options}

#### [web] {#web}

**frontend** - Web 界面选择（只能启用一个）
- `fluidd`（默认）- Fluidd Web 界面
- `mainsail` - Mainsail Web 界面

**firmware_config** - 启用或禁用 Firmware Config Web 界面
- `true`（默认）- 启用高级模式时可通过 `/firmware-config/` 访问 Firmware Config
- `false` - 即使启用高级模式也禁用 Firmware Config

**remote_screen** - 启用 `http://<printer-ip>/screen/` 的远程屏幕访问
- `true` - 在 Web 浏览器中启用远程屏幕查看和触摸控制
- `false`（默认）- 禁用远程屏幕访问

注意：远程屏幕需要额外的 Moonraker 配置。完整设置请参阅[远程屏幕访问](remote_screen.md)。

**protect_active_print** - 拒绝会停止活动打印的 Firmware Config 更改
- `true`（默认）- 参见[保护活动打印](#protect-active-prints)
- `false` - 允许这些更改

**config_restore** - 在 Firmware Config 中恢复扩展配置备份
- `true`（默认）- 参见[备份与恢复](#backup-and-restore)
- `false` - 隐藏该区域并拒绝恢复文件上传

**host_power_actions** - 允许 Fluidd 和 Mainsail 主机重启和关机操作
- `true`（默认）- 创建 `/run/host-power-actions.enabled`，使 `/usr/bin/sudo` 允许列表中的 `reboot`、`poweroff` 和 `halt`
- `false` - 移除门控文件，使辅助程序拒绝主机电源命令

**protect_cameras** - 通过 `/webcam4/` 访问 `/webcam/` 时要求登录 Moonraker
- `true` - 对当前 nginx 站点的摄像头位置强制执行 `auth_request /webcam_auth_check;`（仅限 Fluidd；`:8554` 和 `:8555` 上的 RTSP 绕过 nginx）
- `false`（默认）- 保持摄像头 HTTP 端点无需登录即可访问

#### [camera] {#camera}

**internal** - 内置摄像头服务选择（只能启用一个）
- `paxx12`（默认）- 支持 WebRTC 和延时摄影的硬件加速 v4l2-mpp 摄像头服务
- `snapmaker` - 原生 Snapmaker 摄像头服务
- `none` - 禁用内置摄像头

**internal_resolution** - 内置摄像头帧率（仅限 `v4l2-mpp` 服务；为支持 AI 检测，分辨率固定为 1080p）
- `1080p30`、`1080p25`（默认）、`1080p15`、`1080p5`

**usb** - USB 摄像头服务选择
- `paxx12` - 在 `http://<printer-ip>/webcam2/` 启用使用硬件加速 `v4l2-mpp` 服务的 USB 摄像头
- `none`（默认）- USB 摄像头已禁用

**usb_resolution** - USB 摄像头分辨率和帧率（仅限 `v4l2-mpp` 服务）
- `1080p30`、`1080p25`（默认）、`1080p5`、`720p30`、`720p25`、`720p5`、`360p30`、`360p25`、`360p5`

**rtsp** - 启用 RTSP 流支持（仅限 `v4l2-mpp` 服务）
- `true` - 在 `rtsp://<printer-ip>:8554/stream`（内置）和 `rtsp://<printer-ip>:8555/stream`（USB）启用 RTSP 流
- `false`（默认）- RTSP 流已禁用

**logs** - 摄像头服务日志目标
- `syslog` - 启用记录到 `/var/log/messages`

#### [components] {#components}

**rfid** - 耗材标签检测系统
- `snapmaker`（默认）- Snapmaker 内置 RFID 读卡器
- `external` - 禁用内置读卡器（适用于外部读卡器）
- `openrfid` - 支持扩展料盘和标签的替代检测
- `openrfid-generic` - 与 openrfid 相同，将所有料盘厂商标记为通用

设置说明请参阅[替代耗材检测](design/rfid.md#enabling-openrfid)。

**rfid_tag_writer** - 启用 OpenSpool NTAG215/216 标签写入命令（`FILAMENT_TAG_PEEK`、`FILAMENT_TAG_WRITE`、`FILAMENT_TAG_CANCEL`）
- `true` - 在 Klipper 中加载 `filament_tag_writer`
- `false`（默认）- 保持标签写入器禁用

**rfid_clear_stale** - 加载时或 Klipper 启动时没有标签响应则清除存储的料盘信息
- `true` - 将加载/启动时的 `FM175XX_CARD_ACTIVATE_ERR` 视为清除（仍保留手动编辑）
- `false`（默认）- 保留之前存储的料盘信息

**skip_current_mcu_flash** - 在 `upgrade_all` 期间跳过刷写已运行目标固件版本的 MCU
- `true` - 当 `get_mcu_version` 与 `MCU_DESC` 匹配时跳过主 MCU 和工具头 MCU 刷写（参见[固件升级通道](firmware_upgrade.md)）
- `false`（默认）- 像原厂固件一样刷写所有 MCU

**gui_language** - 原厂触摸屏界面的语言
- `stock`（默认）- 原厂固件语言
- `pl-PL`、`it-IT`、`pt-PT` - 代替英语显示的随附翻译，参见[触摸屏翻译](touchscreen_translations.md)

也可以[上传自定义触摸屏语言](touchscreen_translations.md#uploading-a-language)。触摸屏语言与浏览器首选语言相互独立。

#### [backup_toolhead] {#backup_toolhead}

**mode** - 料盘卡住或用完时使用的[备用工具头](backup_toolhead.md)
- `none` - 原厂行为（默认）
- `auto` - 切换到耗材匹配的工具头
- `screen` - 还可以在触摸屏上选择备用工具头

#### [rfid_power] {#rfid_power}

**slot34** - 槽位 3 和 4 的 RFID 读卡器功率
- `stock`（默认）- 原厂配置的功率（某些电路板上槽位 3 为 `medium`，否则为全功率）
- `reduced` - 槽位 3 和 4 使用约 25% 的原厂功率

参见 [RFID 读卡器功率](design/rfid.md#rfid-reader-power)。

#### [remote_access] {#remote_access}

**ssh** - 通过 dropbear 启用 SSH 远程访问
- `true` - 启用 SSH 访问（密码和公钥登录）
- `pubkey_only` - 启用 SSH 访问，仅允许公钥登录（禁用密码登录）
- `false`（默认）- SSH 已禁用

授权密钥和主机密钥详情请参阅 [SSH 访问](ssh_access.md)。

**vpn** - 用于远程访问的 VPN 提供商（只能启用一个）
- `none`（默认）- VPN 已禁用
- `tailscale` - 通过 [Tailscale](https://tailscale.com) 连接到您的 Tailnet

**vpn_login_server** - 可选的自定义 Tailscale 控制服务器 URL（例如 Headscale），作为 `--login-server` 传给 `tailscale up`

设置说明请参阅 [VPN 远程访问](vpn.md)。

**cloud**
- `none`（默认）- 未启用云提供商。
- `octoeverywhere` - [OctoEverywhere.com](https://octoeverywhere.com) 远程访问（启用 Web 身份验证时通过 `moonraker.sock` 读取 Moonraker API 密钥）

设置说明请参阅 [3D 打印云](cloud.md)。

#### [network] {#network}

**wlan_powersave_disable** - 关闭 Wi-Fi 省电
- `true`（默认）- 禁用 Wi-Fi 省电
- `false` - 保持原厂 Wi-Fi 省电行为

**hostname_mode** - DHCP 和系统主机名模式（参见[打印机主机名](hostname.md)）
- `stock`（默认）- 保留原厂主机名 `U1` 且不运行重命名监视器
- `auto` - 从打印机名称同步主机名
- `custom` - 使用 `[network] hostname`

**hostname** - 当 `hostname_mode` 为 `custom` 时使用的自定义 RFC 1123 主机名（1–63 个字符）

**mdns_hostname_alias** - 除序列号 mDNS 记录外，还将 `<mdns_hostname>.local` 作为 `_http._tcp` mDNS 服务广播
- `true`（默认）- 别名有效且不同于序列号名称时广播该别名
- `false` - 仅广播原厂序列号记录

#### [runtime] {#runtime}

**service_supervisor** - ForgeU1 服务崩溃时重启
- `true`（默认）- 在 `fake-service` 下运行 Firmware Config 和其他受支持服务
- `false` - 直接启动它们

#### [monitoring] {#monitoring}

**klipper_exporter** - 启用 Klipper 的 Prometheus 指标导出器
- `:9101` - 在 `http://<printer-ip>:9101/metrics` 启用指标
- 自定义格式：`[host]:port`（例如 `127.0.0.1:9101`、`:8080`）
- 未设置（默认）- Klipper 导出器已禁用

与 Grafana、Home Assistant 或 DataDog 集成的说明请参阅[监控](monitoring.md)。

#### [spoolman] {#spoolman}

在 Firmware Config 的**设置 → 集成**中管理。可选键包括 `duplicate_uid_guard`、`extended_colors`、`log_spool_drops`、`cache_reconcile`、`keep_tag_subtype` 和 `fluidd_assign`。详情参见 [Spoolman 集成](spoolman.md)。

### 配置示例 {#example-configuration}

```ini
[web]
# Web interface frontend: fluidd, mainsail
frontend: fluidd
# Enable access at http://<printer-ip>/firmware-config/: true, false
firmware_config: true
# Enable access at http://<printer-ip>/screen/: true, false
remote_screen: false
# Refuse Firmware Config changes that would stop a print while one is active: true, false
# protect_active_print: true
# Allow restoring an extended config backup in Firmware Config: true, false
# config_restore: true

[camera]
# Internal (Case) camera options: paxx12, snapmaker, none
internal: paxx12
# Internal (Case) camera resolution/framerate preset, resolution is always 1080p: 1080p30, 1080p25, 1080p15, 1080p5
# internal_resolution: 1080p25
# External (USB) camera options: paxx12, none
usb: none
# External (USB) camera resolution/framerate preset: 1080p30, 1080p25, 1080p5, 720p30, 720p25, 720p5, 360p30, 360p25, 360p5
# usb_resolution: 1080p25
# Enable RTSP streaming server: true, false
rtsp: false

[components]
# Filament tag detection system: external, snapmaker, openrfid, openrfid-generic
rfid: snapmaker

[remote_access]
# Enable SSH access: true, pubkey_only, false
ssh: false
# VPN provider for remote access: none, tailscale
# Must SSH and run "tailscale up" to complete login flow
vpn: none
# Cloud: none, octoeverywhere
# - none - No cloud services enabled.
# - octoeverywhere - OctoEverywhere.com remote access
cloud: none

[monitoring]
# Enable Klipper Prometheus exporter on specified address
# klipper_exporter: :9101
```

### 识别自定义设置 {#identifying-customized-settings}

修改配置文件时，系统会自动在其旁边创建包含原始默认值的 `.default` 文件。例如，自定义 `extended2.cfg` 后，可在同一目录中找到 `extended2.cfg.default`。

这样可以方便地：
- 查看哪些文件已自定义
- 将您的更改与默认值比较
- 必要时恢复默认值

每次启动时都会更新 `.default` 文件，以反映当前固件默认值。

## 重要说明 {#important-notes}

- 更改 `extended2.cfg` 后，请重启打印机以使更改生效
- 文件使用 INI 风格格式，包含 `[camera]` 和 `[web]` 等段
- 以 `#` 开头的行是注释，会被忽略
- 如果 `extended2.cfg` 中有无法解析的行，服务将使用默认设置，直到问题得到修复
- 内置摄像头一次只能启用一个摄像头服务
- 一次只能启用一个 Web 界面
- 许多 Firmware Config 设置会更新 `extended2.cfg`，但某些选项还会
  管理 `extended/klipper/` 或 `extended/moonraker/` 中的文件

## 恢复与重置 {#recovery--reset}

### 重置为默认配置 {#reset-to-default-configuration}

要恢复默认扩展配置，请在 Fluidd/Mainsail 的配置选项卡中移除或重命名 `extended` 文件夹，然后重启。

### 密码恢复 {#password-recovery}

如果启用“需要登录/密码”（仅限 Fluidd）后忘记 Moonraker 管理员密码：

1. 在 USB 驱动器上创建名为 `extended-recover.txt` 的空文件
2. 将 USB 驱动器插入打印机
3. 重启打印机
4. 扩展配置（包括身份验证设置）将被备份并重置
5. 移除 USB 驱动器
6. 在 Firmware Config 中重新启用“需要登录/密码”（仅限 Fluidd），以生成新的管理员密码

**重要：**`extended-recover.txt` 方法会重置所有扩展配置，而不只是身份验证。其他设置（摄像头、VPN 等）也会重置为默认值。

### 配置问题恢复 {#recovery-from-configuration-issues}

如果无效配置导致 Moonraker 损坏（打印机无法连接 WiFi）：

1. 在 USB 驱动器上创建名为 `extended-recover.txt` 的空文件
2. 将 USB 驱动器插入打印机
3. 重启打印机
4. 扩展配置将备份到 `extended.backup.N` 并重置为默认值
5. 移除 USB 驱动器（恢复文件将自动删除）

在启用了“隐藏已知文件类型的扩展名”的 Windows 上，文件可能保存为 `extended-recover.txt.txt`。两个名称均可识别。

打印机必须能够删除 `extended-recover.txt` 和 `full-recover.txt`。如果 USB 驱动器有写保护，将跳过恢复，因为否则每次启动都会重复执行。

**重要：**`extended-recover.txt` 和 `full-recover.txt` 均会将 `[remote_access]` `ssh` 重置为 `false`。如果无法完成初始设置，SSH 将被锁定，除非您还在 USB 驱动器上放置 `enable-ssh.txt`（参见[通过 USB 重新启用 SSH](#re-enabling-ssh-via-usb)）。

### 完全恢复 {#full-recovery}

如果上述扩展重置不够，例如持久化更改或 `/oem/.debug` 标志使故障状态在重启后仍然存在，请使用完全恢复。除了重置扩展配置，它还会移除 `/oem/.printer_data` 和 `/oem/.debug`，然后重启，使覆盖层（`S01aoverlayfs`）和打印机数据（`S48setup-lava-env`）在下次启动时从默认值重建。

1. 在 USB 驱动器上创建名为 `full-recover.txt` 的空文件
   （也可识别 `full-recover.txt.txt`）
2. 将 USB 驱动器插入打印机
3. 重启打印机
4. 打印机会移除恢复文件，清除持久化和调试标志，
   标记扩展配置以便重置，然后重启
5. 移除 USB 驱动器

**重要**：完全恢复会重置所有扩展配置（包括将 `[remote_access]` `ssh` 恢复为 `false`），并清除持久化更改和打印机数据。仅在普通 `extended-recover.txt` 重置无法解决问题时使用。

### 通过 USB 重新启用 SSH {#re-enabling-ssh-via-usb}

`extended-recover.txt` 和 `full-recover.txt` 均会将 `extended2.cfg` 中的 `[remote_access]` `ssh` 重置为 `false`，如果无法完成初始设置便会锁定 SSH。要在没有触摸屏或 Web 界面的情况下在启动时启用 SSH：

1. 在 FAT32 USB 驱动器上创建名为 `enable-ssh.txt` 的空文件
   （在隐藏文件扩展名的 Windows 上也可识别 `enable-ssh.txt.txt`）
2. 将 USB 驱动器插入打印机
3. 重启打印机
4. 启动期间，`S49extended-config` 将 `[remote_access]` `ssh` 设为 `true`，位置为
   `extended2.cfg`，并将结果和当前 IPv4 地址写入 `/mnt/udisk/enable-ssh-log.txt`。仅在更新成功且回读的 `[remote_access]` `ssh` 为 `true` 时删除触发文件；否则 `enable-ssh.txt` 保留在 USB 驱动器上，日志会记录错误并建议 `extended-recover.txt`。
5. 打印机在后台等待 Dropbear 响应和 IPv4 地址分配，最长等待 90 秒。日志中的 `dropbear` 表示服务是否响应，`ssh_enable` 表示设置是否生效。请等待整整 2 分钟后再移除 USB 驱动器。

可以在同一 USB 驱动器上将 `enable-ssh.txt` 与 `extended-recover.txt`（或 `full-recover.txt`）一同放置，以便重置配置并在恢复后保持 SSH 启用。

### 通过 SSH 安装的自定义扩展 {#custom-extensions-installed-via-ssh}

上述恢复方法仅重置通过受支持的扩展配置进行的更改。通过 SSH 安装第三方扩展或修改（例如 [helixscreen](https://github.com/prestonbrown/helixscreen)）会在该机制之外写入文件，因此 `extended-recover.txt` 和 `full-recover.txt` 均不能保证撤销这些更改。此类更改可能破坏系统，有时会使恢复变得非常困难。

仅在了解风险并知道如何恢复打印机时才通过 SSH 安装自定义扩展。如果出现故障，请按以下顺序尝试恢复：

1. `extended-recover.txt` — 仅重置扩展配置
2. `full-recover.txt` — 还会清除持久化更改、打印机数据和调试
   标志，然后重启
3. 重新刷入原厂固件或 ForgeU1（参见[安装指南](install.md)），如果
   两种恢复方法均无法解决问题

## 相关文档 {#related-documentation}

- [摄像头支持](camera_support.md) - 摄像头功能和 WebRTC 流
- [Klipper 和 Moonraker 自定义包含文件](klipper_includes.md) - 添加自定义配置文件
- [Klipper 打印钩子](klipper_hooks.md) - 通过钩子宏响应打印生命周期事件
- [数据持久化](data_persistence.md) - 了解持久化存储
- [VPN 远程访问](vpn.md) - 通过 Tailscale 安全远程访问
- [Panda Breath 腔室加热器](panda_breath.md) - BIQU Panda Breath 与 Klipper 的集成
