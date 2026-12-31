---
title: "分支更改"
---

<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# 分支更改 {#fork-changes}

[ForgeU1](https://github.com/bloodf/ForgeU1) 是 [`paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware) 的 `GPL-3.0-or-later` 分支。它将 Snapmaker U1 原厂固件 `2.2.0.262` 与社区补丁以及来自 `Snapmaker/u1-klipper` 和 `Snapmaker/u1-moonraker` 的反向移植组合在一起。ForgeU1 与 Snapmaker 无关联。

## 分支标识和构建配置 {#fork-identity-and-build-configuration}

- **仓库**：`bloodf/ForgeU1`（由 `bloodf/SnapmakerU1-Extended-Firmware` 更名；通知见 [README.md](../README.md)、[RELEASE.md](../RELEASE.md) 和 [RELEASE.dev.md](../RELEASE.dev.md)）。
- **原厂基线**：`2.2.0.262`（`U1_2.2.0.262_20261207151246_upgrade.bin`，在 [vars.mk](../vars.mk) 中配置）。
- **版本方案**：发布通过 [`scripts/next_version.sh`](../scripts/next_version.sh) 和 [`scripts/generate_changelog.py`](../scripts/generate_changelog.py) 遵循语义化版本（`vMAJOR.MINOR.PATCH`，从 `v1.0.0` 开始，[vars.mk](../vars.mk) 中 `FORGEU1_VERSION` 的默认值），忽略旧版上游 `*-paxx12-*` 标签。手动滚动预览使用 `v<next>-develop-<sha>`，拉取请求使用 `v<next>-pr<num>`。`GET /firmware-config/api/capabilities` 保留 `"fork": "bloodf"` 和 `"codename": "bloodf"`，以兼容 `u1control`。
- **OTA 更新**：每个构建都将 `https://github.com/bloodf/ForgeU1`（[vars.mk](../vars.mk) 中的 `FORK_SOURCE_URL`）嵌入 `/etc/FIRMWARE_SOURCE_URL`，并在构建和启动时拒绝上游 `paxx12` 升级镜像。已刷入 `bloodf/SnapmakerU1-Extended-Firmware` 的现有打印机仍可下载 `bloodf/ForgeU1` 发布资源。固件配置中的 **Firmware Upgrade Channel** 默认为 `auto`（发布构建为 `stable`，滚动构建为 `rolling`），支持 `testing` 和 `none`，刷写前验证仓库前缀、构建配置、大小和 SHA-256 校验和，并使用仅允许 HTTPS 重定向的 `/usr/local/bin/curl`。[安装指南](install.md)中的 USB 本地更新仍可用。
- **Cloudflare Pages 保护**：[`.github/workflows/cloudflare_pages.yaml`](../.github/workflows/cloudflare_pages.yaml) 限定为 `paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware`，因此分支推送不会运行上游文档部署。
- **上游同步模型**：通过 `git merge upstream/develop` 集成上游更改，在上游提交之上保留分支标识文件和移植的 PR 分支。

## ForgeU1 develop {#forgeu1-develop}

- 在 `64-app-openrfid` 中，OpenRFID 将 Creality 材料代码 `01004` 识别为 Hyper Stardust PLA。由于该配置文件未指定烘干数据，它将烘干温度和烘干时间都报告为 `0`。
- HelixScreen 从 `1.1.6` 更新到 `1.1.7`。新版本包含针对 U1 输入整形和热床螺丝界面的上游修复，并阻止在打印过程中从运动界面移动打印头。如果已安装 HelixScreen，请在更新固件后于 Firmware Config 中执行**升级 HelixScreen**。尚未在 U1 真机上测试。
- Pushraker `0.4.10` 取代 `0.4.9`，限制通知模板的内存占用，并为打印时间、重量或文件名异常的 G-code 文件照常发送通知。

## ForgeU1 1.3.0 {#forgeu1-130}

请安装与当前配置匹配的完整 Base `.bin` 文件，以更新 `extended-module` 的清单读取功能。此版本尚未在 U1 真机上测试。

- 实验性的 `extended-multiace` 配置现使用 multiACE `2.02`。Firmware Config 和安装程序会忽略指定 `2.01.1` 等旧版本的本地设置。请在打印机空闲时单独更新该软件包。打印机将重新启动。
- 在 `64-app-openrfid` 中，OpenRFID 现在可多识别 72 个 TigerTag 品牌 ID（共 210 个），`vendor` 模板会显示对应的名称。这 72 个此前未知的品牌的 `unique_id` 会改变，使用自定义导出器时需要注意。
- TigerTag 材料 ID 10222（MABS）现在可被识别，并报告为 `ABS`。其他材料映射保持不变。温度仍取自标签。MABS 和 ABS 现在使用不同的 `unique_id` 值。
- 在 `64-app-openrfid` 中，`openrfid_user.cfg` 里 `[webhook_exporter]` 的 `headers` 现在接受名称和值均为文本的 JSON 对象，例如 `headers = {"X-Source": "OpenRFID"}`。不需要请求头时，请省略该选项或使用 `{}`。空选项、`null` 或其他无效值只会阻止该 webhook 发送，服务保持运行。发送错误的日志不包含 URL。
- 在 `64-app-openrfid` 中，OpenRFID 现在会保留 Snapmaker M1 标签的颜色模式（`MULTI_MODE`），因此渐变色不会显示为分段颜色。
- 在 `64-app-openrfid` 中，对于子类型代码为 0 的 Snapmaker M1 标签，OpenRFID 现在会像原厂固件一样报告空的子类型，而不是 `Reserved`。`unique_id` 保持不变。
- 在 Firmware Config 中，设置重新加载后会立即确认保存成功，无需等待较慢的状态或更新检查。

## ForgeU1 1.2.0 {#forgeu1-120}

要更新 SSH、启动脚本、摄像头二进制文件、Prometheus 导出器、HTTPS 工具和 `rsync`，请安装与配置匹配的完整 Base 镜像（`.bin`）。此版本尚未在 U1 实机上测试。

- `64-app-openrfid` 引入了 `OpenRFID#40`（OpenTag3D 2.004 布局，2.004 标签不再记录版本过新的警告）和 `OpenRFID#31`（TigerTag 数据库更新，新增 17 种材料和 20 个品牌）。
- 以 root 运行的服务钩子（`38-feature-spoollink`, `46-feature-u1-apis`, `60-app-camera`）和 Wi-Fi 持久化（`49-feature-wifi-persistence`）在仅 root 可访问的 `/oem/.hook-tmp` (`0700`) 中准备临时文件，该目录位于 `lava` 拥有的目录之外。摄像头钩子在复制 `.bak` 备份之前，先用硬链接固定现有配置。
- `S49extended-config` 和 `S49modular-layer` 使用 `sync-extended-config` 同步默认文件，跳过 `printer_data`, `config`, `extended` 或子文件夹为符号链接的路径；恢复流程会跳过任何已存在的 `extended.backup.N` 条目，包括符号链接。`firmware-config.py` 中的配置还原在仅 root 可访问的 `/oem/.firmware-config-restore` (`0700`) 中准备文件，使用 `lchown`，并拒绝准备位置或替换目标处的符号链接。以 root 运行时，`extended-config.py` 拒绝作为符号链接的配置文件，且只对自己独占创建的锁文件调用 `fchown`。读取或加锁时，它还会拒绝 FIFO 等非常规文件。拉取请求 CI 会运行 `test_extended_config_sync.py`。
- `67-app-monitoring` 将 `prometheus-klipper-exporter` 更新至 `v0.19.0`（上游已包含 U1 采集器），并保留 ForgeU1 的耗材颜色十六进制校验。即使 `temperature` 缺失或为 `null`，也会导出挤出机的其他读数；缺失字段会省略，上报的零值会保留。
- `60-app-camera` 在编码前丢弃多余的 V4L2 帧，使内置摄像头的视频流保持请求的帧率。
- 远程屏幕、OpenRFID、云服务、VPN 和 Prometheus 导出器的 init 脚本在守护进程无法启动时报告 `FAIL`；`extended-pkg` 在无法删除软件包时报告失败。
- `30-feature-ssh` 将 `authorized_keys_root` 和 `dropbear_ed25519_host_key` 存储在仅 root 可访问的 `/oem/dropbear/`（`0700`），位于 `lava` 所有的 `/oem/printer_data/` 之外。现有文件只迁移一次，旧的 `/root/.ssh/authorized_keys` 符号链接会改为指向新路径。`authorized_keys_lava` 仍在 `/oem/printer_data/dropbear/`。非普通文件的密钥存储（如 FIFO 或目录）会被拒绝，避免 `S50dropbear` 在启动时卡住。[SSH 访问](ssh_access.md)说明了如何重新生成已迁移的主机密钥。
- 以 root 运行的服务钩子（`60-app-camera`、`38-feature-spoollink`、`46-feature-u1-apis` 和 `69-app-helixscreen`）会检查 `printer_data` 路径上的符号链接，并通过临时文件以原子方式写入配置文件，避免经由符号链接覆盖文件以及递归 `chown` 越界。
- 旧版 `18_firmware_upgrade.yaml` 将待处理的升级状态存储在仅 root 可访问的 `/run/firmware-upgrade`（`0700`），而非 `/tmp`。`export-extended-config` 使用 Python `tarfile` 生成备份，忽略跨所有者的硬链接，以及指向 `extended/` 和 `/usr/local/share/` 之外的符号链接。
- 拉取请求的 CI 会运行 `test_init_launch.py`、`test_dropbear_keys.py`（包括针对原厂 `S50dropbear` 的测试）、`test_camera_hooks.py`、`test_fps_pacer.py`、`test_moonraker_hook.py`、`test_config_backup.py`，以及 `#941` 的 Moonraker 子目录缩略图测试套件（`test_metadata_thumbnails_941.py` 和 `test_metadata_thumbnails_941_slic3rpe.py`）。
- `64-app-openrfid` 纳入了 `OpenRFID#28`、`OpenRFID#32` 的热床温度修复以及 `OpenRFID#37` 的多色处理改进。未设置 `bed_temp` 时，OpenTag3D 使用 `min_bed_temp` 或 `max_bed_temp`。TigerTag 返回标签中记录的热床温度，而非 `0`。OpenSpool 忽略非列表类型的 `additional_color_hexes` 值，并将所有解码的颜色纳入 `unique_id` 的哈希计算。
- 拉取请求的 CI 会运行 `spool_history_test.py`、`test_openrfid_wrapper.py`、`test_helixscreen_wifi_hook.py` 和 `test_multiace_config_sanitizer.sh`。测试已安装的 OpenRFID 软件包时，循环会跳过独立的封装脚本测试。
- `48-feature-https` 将 `acme.sh` 更新至 `3.1.8`，将 `dnspython` 更新至 `2.9.2`。`forgeu1-https` 请求 `ec-384` 密钥，并在 `--issue` 时使用 `acme.sh` 的分阶段密钥轮换，使定时续期无需 `--force` 即可迁移现有的 `ec-256` 证书。
- `01-system-utils` 基于 OpenSSL 3 从源码构建 `rsync` `3.2.9`（3.2 LTS），在保持协议 31 的同时包含 `3.2.8` 和 `3.2.9` 的安全与数据保护修复。

- `octoeverywhered` 在守护进程内读取 Moonraker API 密钥。密钥不会出现在启动时的 JSON 参数、环境变量、启动日志或 `syslog` 中。若 `octoeverywhere.conf` 不存在，服务会以 `0600` 权限创建该文件。服务拒绝符号链接，写入配套服务配置失败时会中止启动。如果此前使用 OctoEverywhere 时启用了 Moonraker 身份验证，请在更新后更换 Moonraker API 密钥。
- `15_settings_security.yaml` 通过标准输入（`--data-binary @-`）将 Moonraker 的 `admin` 账户新密码传给 `curl`，不再使用命令行参数。`extended-config.py` 使用 `O_NOFOLLOW` 打开锁文件，出错时关闭文件描述符。`S49extended-config` 在复制默认配置前移除失效的符号链接，确保在通过 USB 恢复 SSH 访问之前还原 `extended2.cfg`。
- `30-helixscreen.sh` 在访问 `/oem/printer_data/gui/wpa_supplicant.conf` 之前，会检查该文件及其各级父目录是否为符号链接。脚本将已保存的 Wi-Fi 配置文件权限设为 `0600`。如果 `chmod` 或 `chown` 失败，脚本不会重启 `wpa_supplicant`。
- `S99openrfid` 将路径 `/var/run/openrfid.cfg` 传给 `openrfid.py`。该脚本使用 `O_NOFOLLOW` 写入合并后的配置，并将文件权限设为 `0600`。脚本使用 `O_DIRECTORY | O_NOFOLLOW` 打开日志目录，用 `fstat` 检查 `openrfid.log`，在午夜轮转日志和清理备份时跳过符号链接。如果文件日志写入被拒绝，脚本仍会向 `syslog` 和 `stderr` 输出日志。
- `OpenRFID#47` 当 UID 为空时，OpenRFID 会在原有次数限制内重试。扫描期间收到的新请求保留全部尝试次数。
- `#725` SpoolLink 会在 Moonraker 作业历史中按料盘记录耗材用量（`spool_usage`），单位为毫米。Moonraker 使用 `basic` 策略跟踪此历史字段。
- `#1031` 通过 USB 进行 SSH 诊断时，系统会在后台等待 Dropbear 的标识消息和 `eth0` 或 `wlan0` 上作用域为全局的 IPv4 地址（DHCP 分配或静态配置），最长等待 90 秒。
- `#1023` `#981` Firmware Config 在自身进程中判断 `if_config` 条件，最多使用两个线程执行读取操作。
- `stream-webrtc` 在会话提议中加入 `"iceServers": []`，让 Fluidd `v1.39.0` 能转发稍后收到的 ICE 候选项。
- `#553` `#1029` 指南介绍了包括 Syncthing `v2.2.0` 在内的全部五个独立软件包，还说明了 U1 如何用内置摄像头录制延时视频，以及如何用 `fix_timelapse` 恢复已有的视频帧。
- 所有更新客户端都保留每个 `## Notice` 章节。旧版 OTA 客户端会在下载前核对固件来源 URL。
- OctoEverywhere 独立软件包从 `5.4.1` 升级到 `5.5.2`。
- `OpenRFID#36` OpenRFID 可读取 TigerTag 标签上的第二种和第三种颜色。
- `OpenRFID#42` OpenRFID 可识别 Snapmaker 原厂的全部 18 种材料主类型，包括 `PEBA` 和 `TPE`。
- `#1034` SpoolLink 测试严格查找组件，并验证在没有 Moonraker 的 `spoolman` 组件时，重新扫描卡片仍能重新加载料盘。

## ForgeU1 1.1.0 {#forgeu1-110}

- ForgeU1 已同步 `upstream/develop` 至 `cf0fc0d8`。保留 HelixScreen `1.1.6`，并使用自有助手代替 `#1026`。
- Base `1.1.0` 支持为每个客户端单独恢复 RTSP 流，并为四个热端、当前工具和供料器通道添加了 Prometheus 指标。
- 固件配置和耗材管理器共享浏览器语言设置。网页面板和网站支持 15 种语言，包括希伯来语。[离线指南](firmware_config.md)仍为英文。[自定义触摸屏翻译](touchscreen_translations.md)遵循上游 `#1032`。
- SpoolLink 和耗材管理器可分页读取超过 1,000 个线轴的 Spoolman 结果。OpenRFID 以正确的字节序读取双色 Bambu 标签的第二种颜色（`OpenRFID#50`）。
- 换工具失败会清除计时器。[智能换工具预挤出](u1_apis.md#smart-toolchange-prime)（`u1-klipper#21`）、驱动风扇增强（`#932`）和喷嘴快速冷却（`#903`）均需主动启用。使用前请检查主板支持情况和打印行为。
- [USB 设备规则](data_persistence.md#usb-device-rules)需要单独启用，并使用受限的规则格式（`#1046`、`#1047`）。保存的 Wi-Fi 网络在重启后保留（`#592`）。诊断信息会遮盖 `psk` 值。内置摄像头曝光默认为自动（`#862`）。
- 为 [HTTPS](https.md)（`#848`）、[Syncthing](syncthing.md)（`#1042`）和 Pushraker `0.4.9`（`#1048`）安装新的 Base 镜像。HTTPS 和 Syncthing 默认关闭。Pushraker 在读取大型打印文件时限制内存使用。
- 相机手动曝光、重启后保留 Wi-Fi 网络以及 Ask AI 也需要 `1.1.0` 基础镜像。使用旧版基础镜像时，请在 Firmware Config 中收集诊断信息。命令行仍使用旧版过滤器。
- [Ask AI](assistant.md) 是独立的只读实现。它使用本地指南和可选的浏览器模型。它不在打印机上运行模型，也不包含来自 `paxx12/ai-assistant` 的代码。
- 主机资源打包工具可处理高位整数和短文件名。拉取请求检查还会构建 `extended-paxx12`。

## 已集成的上游拉取请求 {#integrated-upstream-pull-requests}

这些上游拉取请求已集成到分支 `develop` 中。所有 Klipper、`fluidd.cfg` 和 Moonraker 补丁均已针对原厂 `2.2.0` 源码进行试运行验证。日常使用前仍需在打印机上测试。

| PR | 标题 | 备注 |
|---|---|---|
| `#853` | `fix: do not copy stray Python caches into the image` | 位于 [`scripts/create_firmware.sh`](../scripts/create_firmware.sh)。 |
| `#1025` | `OpenRFID: carry PR #49 (Moonraker subscription retry) until merged` | OpenRFID 在启动时重试 Moonraker 订阅。 |
| `#827` | `Remote screen: proxy /screen/stream` | 参见[远程屏幕访问](remote_screen.md)。 |
| `#1027` | `Match the Firmware Config button by hostname and open it in a new tab` | 在 `topbar.js` 中比较不含端口的主机名。 |
| `#993` | `Run Firmware Config read commands in a small thread pool` | 包含单元测试。 |
| `#950` | `Wait for Firmware Config settings to refresh after saving` | 刷新期间保留操作确认，并对停滞的读取设置超时。 |
| `#963` | `41-feature-generic-purifier: drop the exhaust fan M106 mapping (#706)` | 扩展至 `printer_v2.cfg`（`gd32h757`），包含单元测试。 |
| `#930` | `fix(klipper): allow PCTG on a 0.2 mm nozzle` | `09_pctg_allowed_on_02_nozzle.patch` |
| `#869` | `Patch Klipper: Resume after a skipped object (u1-klipper#22)` | `10_exclude_object_manual_move.patch` |
| `#1013` | `Expire SpoolLink card cache entries after 14 days` | 参见 [Spoolman 集成](spoolman.md)。 |
| `#748` | `feat(spoollink): implement resilience and recovery guardrails` | 改进 HTTP 错误处理，并在 Spoolman 重新连接时恢复通道。 |
| `#987` | `feat(spoollink): mirror loaded spools to Spoolman location` | 加载时替换位置；卸载时只清除 `<printer> T<n>`。 |
| `#999` | `SpoolLink/RFID: combined stacked changes for bulk review (#952 #954 #955 #957 #965 #967)` | 仅拣选提交：OpenRFID 子类型代码 9–18 和未知子类型回退，以及 `2.2.0` `Gradient`（`19`）。 |
| `#999`（`6d5ae7e5`） | `openrfid: derive SKU from card UID` | 稳定的非零 `SKU`，使 `print_task_config` 不会丢失 OpenSpool 换料。 |
| `#942` | `Add configurable RFID holder mapping` | 料架映射、换料预览锁定和重启失败报告。 |
| `#938` | `Wait for the park detector to settle before post-park/pre-pick checks` | `09_park_detector_settle.patch` |
| `#787` | `Synchronize part cooling fan (M106/M107) with the motion queue` | `09_fan_gcode_sync.patch`；换工具时保留未缩放的速度。 |
| `#929` | `fix(klipper): check mixed nozzle diameters per file tool, not per head` | `09_nozzle_diameter_per_tool.patch` |
| `#989` | `Fix false Top Cover disconnect warning after Klipper restart` | 作为 `11_purifier_startup_detection.patch` 移至 `11-patch-klipper`；原厂 `2.2.0` 仍有此错误。 |
| `#750` | `fix(moonraker): strip unescaped quotes in slicer metadata` | 仅 Moonraker 补丁，不含 Klipper `toolchange_guard.cfg` 更改。 |
| `#960` | `12-patch-moonraker: fix .thumbs paths for G-code in subdirectories (#941)` | 同时刷新 `extended-afc` 缩略图补丁。 |
| `#971` | `12-patch-moonraker: fix .thumbs paths for UFP thumbnails in subdirectories (sibling of #941)` | `03-metadata-thumbnail-subdir-path-cura.patch` |
| `#937` | `Add pubkey_only SSH mode and persistent SSH keys` | `root` 的密钥和主机密钥存储在 `/oem/dropbear/`（从 `/oem/printer_data/dropbear/` 迁移）；`lava` 的密钥仍在 `/oem/printer_data/dropbear/`。参见 [SSH 访问](ssh_access.md)。 |
| `#891` | `Start lmd with the stock camera on an unknown [camera] internal value` | 变基到 `libv4l2-imposter.so` 上下文。 |
| `#896` | `fix(gui): redirect DRM connector status blanking to backlight bl_power` | `14-patch-gui-screen`（`libgui-screen-fix.so`），同时禁用 DRM 连接器轮询。 |
| `#933` | `Add Fluidd camera mods: zoom and status overlay` | 参见[摄像头支持](camera_support.md)。 |
| `#962` | `AFC Lite + full AFC add-on: refuse the combination that halts Klipper (#709)` | 参见[从源码构建](development.md)。 |
| `#1010` | `Update multiACE to v2.01` | 参见 [multiACE](multiace.md)。 |
| `#763` | `Park safely when pausing a print-by-object job` | 重新移植到原厂 `2.2.0` `fluidd.cfg`：`INNER_PAUSE` 避开较高的已完成物体，`INNER_RESUME` 先移动 `XY`。 |
| `#1043` | `Add a skew correction guide for extended/klipper/` | 参见[歪斜校正](skew_correction.md)。 |
| `#1052` | `Print start: make the start steps work from any slicer` | `02-extruders-used-from-file.patch`。这三项设置在打印过程中不可更改。参见[打印开始步骤](tweaks.md#print-start-steps)。 |
| `#1054` | `feat: add SWITCH_PRINT_EXTRUDER to move a running print to another toolhead` | 新增覆盖层 `43-feature-switch-print-extruder`。未包含该 PR 中固定 Pushraker 版本的提交（本分支已提供 `0.4.10`）。参见[打印中切换工具头](switch_print_extruder.md)。 |
| `#1056` | `Add a backup toolhead for stuck and empty spools` | 新增覆盖层 `44-feature-backup-toolhead`，默认禁用。本分支会忽略 `SWITCH_PRINT_EXTRUDER` 引起的暂停，并安全处理恢复文件。参见[备用工具头](backup_toolhead.md)。 |
| `OpenRFID#43` | `Runtime: don't drop a read request that arrives during export` | `07-runtime-keep-read-request-during-export.patch` |
| `OpenRFID#38` | `OpenSpool: read alpha as decimal number or hex string` | `08-openspool-numeric-alpha.patch`，变基到渐变补丁 `05`。 |

## 面向上游的修复（`wave-3`） {#upstream-targeted-fixes-wave-3}

这些分支直接基于 `upstream/develop`（`7a94b56a`），并已集成到分支 `develop`：

| 问题 / 分支 | 摘要 | 集成说明 |
|---|---|---|
| `chore/helixscreen-1.1.4` | 将内置 HelixScreen 从 `1.1.3` 更新到 `1.1.4` | 已验证 `69-app-helixscreen` `extended-pkg/helixscreen` 中的归档 SHA-256 和布局（与 `#1012`/`#1021` 相关）。 |
| `#977`（`fix/octoeverywhere-oom-supervision-977`） | 将 OctoEverywhere cgroup 限制提高到 `128M`，并使用 `fake-service --retry 5` 监管 | 保护日志轮转，删除 `S99cloud` 中失效的 `-u lava` 匹配过滤器，并修复 `octoeverywhered` 中的 `$DIR`/`$STATE_DIR` 处理。 |
| `#1028`（`fix/usb-enable-ssh-1028`） | 在 `S49extended-config` 中支持 `enable-ssh.txt` 和 `enable-ssh.txt.txt` USB 触发 | 在 `S50dropbear` 启动前重新启用 `[remote_access] ssh = true`，并在[固件配置](firmware_config.md)和 [SSH 访问](ssh_access.md)中记录恢复行为。 |
| `#986`（`fix/spoollink-direct-assign-986`） | 添加 `POST /server/spoollink/assign`（`server.spoollink.assign`）和 Klipper `status: "clear"` | 绕过耗材管理器的 G-code 队列（仅在 `-32601` 时回退到 `SET_SPOOL_ID`）。清除时不运行 `FLOW_RESET_K`。 |

已在 `wave-4` 中解决：SpoolLink 现在支持 Spoolman 的 `variant` 字段中的哨兵值 `-` 和 `none`，表示明确的空子类型，同时在表单将 `variant` 留空或设为 `'""'` 时保留 Snapmaker `Basic` 回退。

## 第 4 阶段加固、修复和固件配置开关 {#wave-4-hardening-fixes-and-firmware-config-toggles}

- **固件配置**：`extended-config.py` 使用宽容解析器、文件锁和原子写入。Web 后端增加同源 CSRF 检查、一次只执行一个操作（`409`）、活动打印保护、可选输入，以及以 `.tar.gz` 形式备份和恢复配置。操作在各自的 cgroup 中运行，客户端断开后继续执行。`S49extended-config` 不再因只读 USB 驱动器循环重启，v1 调整文件在 `gd32h757` 时被删除。
- **运行时和诊断**：`fake-service` 使用指数退避重启服务，稳定 60 秒后重置。它监管 VPN、云、远程屏幕和 Prometheus 导出器服务。新增脱敏的 `extended-diag` tar 包以及内存和 cgroup 状态面板，使 `extended-pkg` 具备原子性和下载超时，并拒绝符号链接的 SSH 密钥存储。
- **Moonraker、OTA 和摄像头**：修复 `notify_klippy_ready` / `_klippy_started` 竞争和子目录中的缩略图查找（也适用于 `extended-afc`），添加 `fork-firmware-upgrade.py`（带 SHA-256 验证的 GitHub Releases），并添加内置摄像头串流模式和摄像头控制链接。
- **SpoolLink 和 RFID**：将颜色数量限制为 5，传递标签 `SKU`，按通道串行处理位置镜像并在重连时重放，不再阻塞 Moonraker 启动。新增重复 UID 保护（`#694`）、渐变和透明度颜色（`#818`）、线轴 ID 丢弃诊断（`#1003`）、`variant` 哨兵值（`#897`）及 `CARD_UID` 保留（`#847`）。包含 OpenRFID PR `#45` 的 Unix socket 导出器。耗材管理器会清理 G-code 参数，并在标签页隐藏时暂停轮询。
- **Klipper 安全性**：使逐对象打印安全暂停可配置，添加错误隔离的生命周期钩子（`print_hooks.py`），在 `TURN_OFF_HEATERS` 之后运行 `_CANCEL_PRINT_`，并从 `tmc_autotune.cfg` 中移除未使用的 TMC 驱动设置。
- **CI 和构建**：修复更新日志标签匹配、滚动发布说明和缓存键，通过提交 SHA 解决 PR 评论，在拉取请求上运行更多单元测试，固定 `AFC-Klipper-Add-On`，并添加 `scripts/check_patches.sh` 和 `upstream_sync_check.yaml`。

### 新的固件配置页面和开关 {#new-firmware-config-pages-and-toggles}

| 章节 | 键 / ID | 控件 | 默认值 |
|---|---|---|---|
| Web | `protect_active_print` | 保护活动打印（`true` / `false`） | `true` |
| Web | `config_restore` | 扩展配置恢复（`true` / `false`） | `true` |
| 恢复（操作） | `export-extended-config` | 导出扩展配置备份（`tarfile`） | — |
| 摄像头 | `camera-internal-stream-mode` | 内置摄像头串流模式（`webrtc` / `h264` / `mjpeg`） | `webrtc` |
| 摄像头（链接） | `internal-camera-controls`、`usb-camera-controls` | `/webcam/control`、`/webcam2/control` | — |
| 服务（操作） | `restart-cameras` | 重启摄像头串流 | — |
| 集成 | `fork-firmware-upgrade` | 分支固件更新（GitHub）（`none` / `stable` / `rolling`） | `none` |
| 升级（操作） | `fork-firmware-upgrade-check`、`fork-firmware-upgrade-install` | 检查并安装 GitHub 发布更新 | — |
| 集成 | `spoolman_mirror_location` | 镜像 Spoolman 位置（现在可见，可选 `PRINTER_NAME`） | `disabled` |
| 集成 | `spoolman_duplicate_uid_guard` | 重复 UID 保护（`#694`） | `true` |
| 集成 | `spoolman_extended_colors` | 扩展颜色元数据（`#818`） | `true` |
| 集成 | `spoolman_drop_logging` | 线轴 ID 丢弃诊断（`#1003`） | `false` |
| Snapmaker 组件 | `openrfid_transport` | OpenRFID Moonraker 传输（`socket` / `http`） | `socket` |
| 打印偏好 | `pbo_safe_pause` | 逐对象打印安全暂停（`enabled_2mm` / `enabled_5mm` / `disabled`） | `enabled_2mm` |
| 调整 | `klipper_hooks` | Klipper 生命周期钩子（`enabled` / `disabled`） | `enabled` |
| 调整 | `wlan_powersave_disable` | 禁用 Wi-Fi 省电（`true` / `false`） | `true` |
| 监控与调试 | `service_supervisor` | 服务自动重启监管器（`true` / `false`） | `true` |
| 监控与调试 | `memory_status` | 扩展内存状态面板（`true` / `false`） | `true` |
| 状态 | `memory` | 内存和 Cgroups 面板（`ext/*`、`oom_kill`、`memory.peak`） | — |
| 故障排查（操作） | `collect-extended-diag` | 收集扩展诊断信息（脱敏 tar 包） | — |

## 第 7 阶段 `u1control` 契约、AI 屏幕独立性和模块化 API {#wave-7-u1control-contracts-ai-screen-independence-and-modular-apis}

请求和响应模式及 Klipper 状态对象请参阅 [ForgeU1 API 和契约](u1_apis.md)。所有第 7 阶段新增内容都位于 `04-modular-updates` 路径（`U1_layer_*.tar.gz`）内。

- **契约**：使用 `X-Api-Key`、JWT、cookie 或一次性令牌的 nginx `auth_request`；所有重启 Klipper 或重启系统的设置和操作上的 `block_while_printing: true`；净化器排风状态；SpoolLink 状态；以及 `GET /firmware-config/api/capabilities`。
- **API**：带 NTAG213 只读查看功能的 RFID、打印调度器、校准摘要和产物、健康遥测、摄像头控制和打印预检。
- **Klipper 对象和调整**：`CHAMBER_SOAK`、`u1_pause_at_layer`、`U1_QUIET_MODE`、`u1_toolchange_stats`，以及需主动启用的 `phase_stepping_unlocked` 和 `adaptive_pa_coil`。
- **AI 缺陷检测**：适用于任一屏幕（`25-ai-detection-guard.sh`、`17_defect_detection_webhooks_reply.patch`）。

## 从 Snapmaker `u1-klipper` 和 `u1-moonraker` 反向移植的修复 {#backported-fixes-from-snapmaker-u1-klipper-and-u1-moonraker}

| 上游 PR | 补丁 | 摘要 |
| --- | --- | --- |
| `Snapmaker/u1-klipper#39` | `18_filament_feed_phase3_duty_ramp.patch` | 将 `max(1.0, duty + 0.05)` 改为 `min(1.0, duty + 0.05)`，使第 3 阶段进料重试时 `0.85` 逐渐升至 `1.0`，而不是跳到 `1.0`–`1.20`。 |
| `Snapmaker/u1-klipper#37` | `19_flow_calibrator_keep_file_temp.patch` | 即使另一个速度字段被拒绝，也在 `FLOW_CALIBRATE` 中保留 G-code 文件经验证的喷嘴温度。 |
| `Snapmaker/u1-klipper#36` | `20_toolhead_max_z_status.patch` | 在 `self.kin` 上定义时，在 `toolhead` 状态中报告 `max_z_velocity` 和 `max_z_accel`。 |
| `Snapmaker/u1-klipper#28` | `21_exclude_object_lift_before_travel.patch` | 离开跳过的对象后，在首次 XY 移动前抬升 Z 轴（叠加在 `#24` 上）。 |
| `Snapmaker/u1-klipper#27` | `22_print_task_config_keep_flow_on_runout.patch` | 断料暂停期间重新送入相同耗材时保留测得的流量系数。 |
| `Snapmaker/u1-moonraker#14` | `09-job-state-copy-initial-print-stats.patch` | 使用 `dict(...)` 复制 `result.get("print_stats", {})`，使未连接 WebSocket 客户端时也能触发暂停或取消事件。 |
| `Snapmaker/u1-moonraker#13` | `10-metadata-base-slicer-u1-parsers.patch` | 添加五个缺失的 `BaseSlicer` U1 解析器桩，使非 Orca 切片软件（如 Cura）不会产生 `AttributeError`。 |
| `Snapmaker/u1-moonraker#8` | `11-cors-allow-x-request-id.patch` | 在 Moonraker CORS 响应中将 `X-Request-Id` 添加到 `Access-Control-Allow-Headers`。 |

跳过的 Snapmaker 上游内容：`u1-fluidd`（`1.36.2`，早于 ForgeU1 的 `v1.39.0`）、`u1-moonraker#12`（与 `extended-afc` 冲突；`01_fix_unescaped_quotes.patch` 已移除引号）、`u1-moonraker#11`（已在原厂 `2.2.0` 中）、`u1-klipper#19` 和 `u1-moonraker#16`（标记为仅供审查）、`u1-klipper#26`（涉及 198 个文件的大型 PR）以及 `u1-klipper#16`（未经测试的停靠重试，含 XY 重新归零）。

耗材管理器的静态页面没有 nginx `auth_request`，因为页面加载不发送 Bearer 令牌，使用 `force_logins` 时会返回 `401`。其数据仍使用经过身份验证的 Moonraker WebSocket。

## 第 5 阶段应用更新和发布准备 {#wave-5-application-updates-and-release-readiness}

| 组件 | 之前 | 更新后 | 备注 |
|---|---|---|---|
| Fluidd（`62-app-fluidd`） | `v1.38.2` | `v1.39.0` | `01-sw-extended-pages.sh` 接受新的仅根路径导航 `allowlist`。 |
| `multiACE`（`mods/multiace`） | `v2.01` | `v2.01.1` | 来自提交 `ce7017c` 的热修复预发布版本。 |
| `prometheus-klipper-exporter`（`67-app-monitoring`） | `9eacec28` | `7c0c8206` | 设置 `GOTOOLCHAIN=auto`，因为 `go.mod` 需要 `go 1.25`。 |
| `pandabreath-klipper`（`37-feature-chamber-heater`） | `2fc8c03b` | `28541550` | 兼容 `v1.0.3` 和 `v1.0.4`。 |
| `AFC-Klipper-Add-On`（`mods/afc`） | `9d18ca2b` | `790e74d4` | 仅文档 PR `#992`。 |

- [`.github/workflows/release.yaml`](../.github/workflows/release.yaml) 在语义化版本标签或手动触发时运行。它构建 `extended`、`extended-afc` 和 `extended-multiace`，附带模块化层和应用清单，并从 [CHANGELOG.md](../CHANGELOG.md) 生成带校验和的发布说明。
- `extended-config.py` 将锁文件保存为点文件，在 Fluidd 中隐藏。
- `extended-diag` 还会遮盖 URL 中的 `auth` 键和凭据。
- 如果 OctoEverywhere cgroup 未在 10 秒内退出，`S99cloud` 会将其终止。
- `01-check-ssh-config.patch` 拒绝符号链接的 `.ssh` 目录。

还处理了：`#981`（固件配置内存不足：读取池、`64M` cgroup 限制和 `fake-service`）、`#883`（`02-subscription-cache-exclusions.patch`）、`#835`（`#999` 子类型代码）和 `#792`（**RFID Reader Power (Slots 3 and 4)** 开关）。

## 第 6 阶段上游移植、修复和固件配置开关 {#wave-6-upstream-grabs-fixes-and-firmware-config-toggles}

- **构建和文档**：针对 OpenSSL 3 从源码构建 `rsync 3.2.7`（`#970`、`#632`），添加 shebang、行尾和构建环境检查以及原子下载缓存（`#801`），并记录 AllMyPrinters（`#1011`）、恢复文件（`#926`）和 Wi-Fi 兼容性（`#877`）。
- **Klipper**：按挤出机锁定压力提前（`#745`）、流量校准和打印任务中的百分比线宽（`#824`）、净化器启动超时（`#989`）、排风扇手动锁定和最低速度（`#851`、`#895`）、可选的 Panda Breath 冷却等待（`#708`、`#552`），以及来自 `#842`、`#766`、`#735` 和 `#913` 的调整。`14_resonance_tester_debug_shapers.patch` 修复 `TEST_RESONANCES` `TypeError`。智能流量校准（`#906`、`#556`）经过重做，并与 `multiACE` 共享 `[save_variables]`。
- **Moonraker、身份验证和摄像头**：支持 `#824` 元数据、mDNS 主机名别名（`#975`），以及通过 Desterly 的 `sudo` 兼容层（`#783`）从 Fluidd 重启和关闭主机，打印期间以 `409` 拒绝。OctoEverywhere 支持 Web 身份验证（`#752`）。摄像头串流可要求登录（`#653`）；`:8554` 和 `:8555` 上的 RTSP 仍保持开放。
- **SpoolLink 和 RFID**：修复 `extended-afc` 上的 `SET_SPOOL_ID` 冲突并去除材料和厂商名称的首尾空格（`#617`），从 Spoolman 刷新缓存卡片（`#902`），保留标签子类型（`#366`），可分配 Fluidd 中选定的线轴（`#617`），并记录 `SPOOLMAN_CORS_ORIGIN`（`#703`）。OpenRFID 增加 OpenSpool 渐变颜色（`#818`）、Bambu 支撑材料（`#762`）和无标签时可选清除线轴（`#999`）。可选写入器支持 OpenSpool NTAG215 和 NTAG216 标签（`#1030`）。
- **系统**：设备主机名（`#979`）、跳过已是最新版本的 MCU 刷写（`#1024`）、自定义 Tailscale 控制服务器（如 Headscale）（`#517`）以及 USB 上的 SSH 诊断日志（`#1031`）。
- **触摸屏语言**：波兰语、意大利语和欧洲葡萄牙语（`#1007`、`#917`），原厂 `gui` 二进制文件不变。

### 第 6 阶段新的固件配置设置 {#new-wave-6-firmware-config-settings}

| 章节 | 键 / ID | 控件 | 默认值 |
|---|---|---|---|
| Web | `host_power_actions` | 从 Fluidd 重启和关闭主机（`true` / `false`） | `true` |
| 远程访问 | `protect_cameras` | 保护摄像头串流（`true` / `false`） | `false` |
| 远程访问 | `vpn_login_server` | 可选 Tailscale 控制服务器 URL（`LOGIN_SERVER`） | — |
| 网络 | `hostname_mode` / `hostname` | 主机名（`stock` / `auto` / `override`） | `stock` |
| 网络 | `mdns_hostname_alias` | mDNS 主机名别名（`true` / `false`） | `true` |
| 耗材检测 | `rfid_tag_writer` | RFID 标签写入器（`true` / `false`） | `false` |
| 耗材检测 | `rfid_clear_stale` | 无标签时清除线轴（`true` / `false`） | `false` |
| Snapmaker 组件 | `gui_language` | 触摸屏语言（`stock` / `pl-PL` / `it-IT` / `pt-PT`） | `stock` |
| 集成 | `skip_current_mcu_flash` | 跳过已是最新版本的 MCU 刷写（`true` / `false`） | `false` |
| 集成 | `spoolman_cache_reconcile` | Spoolman 卡片缓存清理（`true` / `false`） | `true` |
| 集成 | `spoolman_keep_tag_subtype` | 保留标签子类型（`true` / `false`） | `true` |
| 集成 | `spoolman_fluidd_assign` | 分配 Fluidd 中选定的线轴（`true` / `false`） | `false` |
| 集成 | `panda_wait_cooldown` | Panda Breath 冷却等待（`enabled` / `disabled`） | `enabled` |
| 打印偏好 | `smart_flow_calibration` | 智能流量校准（`disabled` / `enabled`） | `disabled` |
| 打印偏好 | `exhaust_manual_lock` | 排风扇手动锁定（`disabled` / `enabled`） | `disabled` |
| 打印偏好 | `exhaust_min_speed` | 排风扇最低速度（`0` / `10` / `20` / `30`） | `0` |
| 调整 | `host_temperature_sensor` | 主板温度传感器（`disabled` / `enabled`） | `disabled` |
| 调整 | `z_accel` | Z 轴加速度（`stock` / `300` / `200` / `100`） | `stock` |
| 调整 | `idle_timeout` | 空闲超时（`stock` / `600` / `1200` / `1800` / `3600`） | `stock` |
| 调整 | `gcode_arcs` | 圆弧分辨率（`stock` / `fine`） | `stock` |
| 调整 | `shaper_graphs` | 输入整形图表（`disabled` / `enabled`） | `disabled` |

### 第 6.1 阶段完善和原厂 `2.2.0.262` 验证 {#wave-61-polish-and-stock-220262-verification}

- **电源保护（`08-guard-power-during-print.patch`）**：在 `systemUpgrade.sh` 或 `rk_ota` 运行时，`/machine/reboot` 和 `/machine/shutdown` 返回 `409`，即使 Klipper 不可达或 `protect_active_print` 关闭也是如此。
- **mDNS 别名（`07-mdns-hostname-alias.patch`）**：在 `stock` 主机名模式下不注册 `U1.local`，避免多台打印机发生冲突。在其他模式下，原厂 `U1` 解析为系统主机名。自定义 `mdns_hostname` 值始终注册。
- **智能流量校准（`15_flow_calibrator_end_result.patch`）**：仅当目标挤出机具有 `current_k` 时跳过校准，并记录应用的值。
- **NDEF 解析（`12-add-ntag-raw-tag-access.patch`）**：仅在 `[components] rfid_tag_writer` 开启时严格解析，因此关闭时仍可读取旧版和克隆标签。
- **已针对原厂 `2.2.0.262` rootfs 验证（Docker，无打印机）**：主机名文件、`matplotlib 3.8.2`、`systemUpgrade.sh`、保护所有四个摄像头位置的 `nginx -t`、原厂加载器下的 `rsync 3.2.7` 构建，以及 `printer.cfg` 和 `printer_v2.cfg` 上的 `41-feature-generic-purifier` 补丁。

## 上游同步（`5f58921a`）和内置应用更新 {#upstream-sync-5f58921a-and-bundled-app-updates}

- **已合并 `upstream/develop`（`5f58921a`）**：包含 `Update HelixScreen to v1.1.4 (#1035)`。
- **HelixScreen `1.1.6`**（`1.1.5` 之后）：新增 U1 断料、主屏幕工具切换器、长热床网格和重连重试修复。
- **`prometheus-klipper-exporter` `v0.18.0`**（`61658f12`）：添加用于顶盖指标的可选 `snapmaker_purifier` 模块。
- **Mainsail `v2.20.0`（`#1039`）**：拣选提交 `1f26f66b`。
- **DragonBreath `v1.1.22`**：恢复原厂 NTC 温度曲线（修复约 2 °C 的偏差），并使用 3 样本中值过滤孤立的 PTC ADC 尖峰。
- **RFID 标签写入器报告（`#1030`）**：拣选提交 `01f49801`。`FILAMENT_TAG_PEEK` 在控制台报告标签缺失和读取失败，而不是作为异常显示在 U1 屏幕上；`FILAMENT_TAG_WRITE` 最多等待 `30 s` 以检查标签。
- **NTAG213 读取支持（`#1033`）**：除非标签报告为 NTAG215 或 NTAG216，否则 `13-read-ntag213.patch` 在第 45 页停止。参见 [RFID 支持](design/rfid.md)。
- **SpoolLink 标签缺失时清除（`#1034`）**：**Clear Spool When Tag Missing**（`[spoolman] clear_missing_card`，默认 `true`）。
- **刷写恢复文档（`#1037`）**：将 `37437566` 拣选到[安装指南](install.md)。
- **SSH 主机密钥（`30-feature-ssh`）**：拒绝符号链接的 Ed25519 主机密钥，并强制执行 `root:root` 和 `0600`。
- **仅分支固件更新**：构建和启动钩子拒绝上游镜像，`fork_upgrade` 默认为 `auto`。参见[固件升级](firmware_upgrade.md)。
- **拆分模块化固件更新（`04-modular-updates`）**：在精确匹配的 `BASE_VERSION` 上只读挂载层、仅数据的应用覆盖、两次未确认启动后回滚，以及 USB 恢复清理。参见[拆分模块化固件更新](modular_updates.md)。

## Snapmaker U1 Studio 界面、离线帮助文档和 Fluidd/Mainsail 主题 {#snapmaker-u1-studio-ui-offline-help-docs-and-fluiddmainsail-themes}

- 重新设计的[固件配置](firmware_config.md)采用 U1 Studio 深色和浅色调色板、响应式导航栏、命令面板（`/` 或 `Ctrl+K`/`⌘K`）、遥测卡片（系统、网络、eMMC 磨损、内存）、仅显示已修改项和类别筛选、`T0–T3` RFID 料架交换图，以及带计时器和实时日志的执行抽屉。
- 新增离线文档，由 `scripts/build_docs_bundle.py` 打包到 `docs-bundle.json`（操作员文档和完整索引）及 `docs-reference.json`（按需加载的开发者和设计文档）。防 XSS 的纯 DOM Markdown 渲染器在**帮助与文档**视图和上下文帮助抽屉中显示文档。
- 为 Fluidd 和 Mainsail 添加 U1 Studio 主题（`[web] theme`：`u1-dark`、`u1-light` 或 `stock`，默认为 `u1-dark`）。急停保持高对比度深红色，用户的 `.theme/` 和 `.fluidd-theme/` 覆盖仍然生效，两个应用都获得四工具头 `u1.svg` 标志。

## 已知 `2.2.0` 上游问题 {#known-220-upstream-issues}

- **HelixScreen 连接中断（`#1012`、`#1021`）**：未解决的上游问题报告称，HelixScreen 在 `2.2.0` 滚动构建上断开连接（`disconnected`）或无法连接和更新（`v2.2.0-paxx12-develop-f312e3a`、`v2.2.0-paxx12-develop-12cdc9c`）。第 4 阶段在 `12-patch-moonraker` 中添加 `03-fix-klippy-ready-state.patch`，修复就绪通知期间暴露 `startup` 的 `notify_klippy_ready` / `_klippy_started` 竞争；启用 `gui: helixscreen` 前请在打印机上验证 HelixScreen。
- **间歇性网络中断（`#973` 报告）**：多位用户报告 `2.2.0.262` 构建每 2–3 分钟出现 Wi-Fi 或网络断连，ping 峰值超过 `3000 ms`，而其他用户报告连接正常。长时间打印前请验证目标打印机的连接稳定性。
- **TMC 调整与电机振动补偿（未经测试）**：`32-feature-klipper-tweaks`（`tmc_autotune.cfg` 和 `tmc_current.cfg`）会覆盖配备 TMC 的主板上的 TMC2240/TMC2209 驱动参数（在 `gd32h757` 主板上隐藏；参见 [Klipper 调整](tweaks.md)和[打印机版本](design/printer_versions.md)）。这些覆盖与 `2.2.0` 电机振动补偿之间的交互尚未在硬件上验证。
- **使用 `[camera] internal: paxx12` 检测结团（未经测试）**：当 `[camera] internal` 为 `paxx12` 时，`60-app-camera` 使用 `libv4l2-imposter.so` 启动 `lmd`（通过 `/tmp/capture-mipi-raw.sock` 和 `/dev/video11` 提供的 `1920x1080` NV12）。原厂 `2.2.0` 结团检测尚未在 `paxx12` 摄像头替代服务下验证。

## 打印机安全验证清单 {#printer-safety-verification-checklist}

将分支构建用于日常打印前，请在测试打印机上完成这些检查。

### 待完成的 1.2.0 检查 {#pending-120-checks}

- 检查 SSH 密钥迁移和重启后的登录情况。由于 `1.1.0` 会在旧位置查找密钥，回退前请准备其他登录方式。
- 测量内置摄像头的帧率。保存 Wi-Fi 设置后，确认只有 `root` 能访问 `/oem/.hook-tmp`，并确认重启后 Wi-Fi 能重新连接。

### 待完成的 1.1.0 检查 {#pending-110-checks}

这些检查需要操作员批准和实体打印机。本地测试和模拟无法确认这些事项。

- 在 Moonraker 运行和停止时检查 Fluidd 登录、受保护的摄像头、远程屏幕和固件配置。确认 HTTPS 恢复和客户端身份验证。
- 在较旧的 Base 上安装模块化更新。检查确认、启动失败回滚、USB 恢复、Wi-Fi 重连和 USB 设备权限。
- 比较切换失败后的换工具耗时。检查预挤出、精确 Z 轴归零温度、擦拭、排料、智能流量校准以及完成和取消后的风扇恢复。
- 检查受支持主板上的驱动冷却、手动摄像头曝光、喷嘴结团检测、触摸屏语言和 HelixScreen 重连。
- 记录 Syncthing 传输期间空闲和打印时的内存峰值。比较 Ask AI 开启和关闭时的打印机内存。单独测量浏览器内存。

### MCU 刷写 {#mcu-flashing}

- 确认目标配置构建干净，没有补丁模糊匹配或拒绝（`./dev.sh make build PROFILE=extended OUTPUT_FILE=firmware/U1_extended.bin`，以及任何模组配置）。
- 在 FAT32 USB 驱动器上保留已知可用的原厂或之前的 `.bin` 镜像以供恢复。
- USB 本地更新后，验证 `mcu0` 和所有已连接的工具头 MCU（`head0`–`head3`）报告预期版本，并且 Klipper 达到 `ready`，启动时没有 `check-restore` 失败。

### 运动 {#motion}

- 验证 `G28` 归零和全部四个工具头的停靠、脱离过程，检查是否出现错误的停靠检测器故障（`#938`）。
- 执行跳过对象暂停和恢复测试（`#869`），以及已有高物体打印完成时的逐对象打印暂停和恢复避让测试（`#763`）。
- 在 TMC 主板上，如果启用 `tmc_autotune.cfg` 或 `tmc_current.cfg`，请通过短打印测试丢步、层移以及异常电机噪音或发热，并与 `2.2.0` 振动补偿对照。确认 `gd32h757` 主板不加载 TMC 配置。

### 温度和风扇 {#thermal-and-fans}

- 验证热床和热端在环境温度和设定温度下的读数准确，并确认 `Heated Bed Type`（`Stock` 与 `R3men Graphite Bed`）与安装的硬件匹配。
- 验证换工具过程中模型冷却风扇的速度变化和 `M106`/`M107` 时序（`#787`）。
- 验证 `[fan_generic exhaust_fan]` 和 `[fan_generic circulation_fan]`（`#963`），以及 Klipper 重启期间的顶盖存在检测（`#989`）。

### 打印启动检查 {#print-start-gating}

- 上传子目录中的 G-code 文件（包括切片软件耗材元数据中带引号的文件和 UFP 缩略图），验证缩略图和打印启动参数均能正确解析（`#750`、`#960`、`#971`）。
- 根据预期工具映射验证混合喷嘴检查（`#929`）和 `0.2 mm` PCTG 许可（`#930`）。
- 确认 `afc-lite` 和完整 `afc` 模组无法同时启用（`#962`），并验证 [Klipper 打印钩子](klipper_hooks.md)在 `PRINT_START`、`PRINT_END` 和 `CANCEL_PRINT` 时触发。

### SSH 锁定 {#ssh-lockout}

- 切换到 `pubkey_only` 模式（`#937`）前，验证现有 root SSH 登录正常且公钥已持久保存。
- 关闭活动的 root 会话前，在新的终端会话中测试基于密钥的登录。
- 确认仍可通过 HTTP 访问[固件配置](firmware_config.md)，以备需要 `Reset Extended to Defaults`。

### 显示 {#display}

- 让原厂触摸屏经过多次休眠和唤醒周期，确认实体 LCD 恢复正常，没有黑屏 DRM/IOMMU 错误（`#896`）。
- 验证[远程屏幕访问](remote_screen.md)（`/screen/stream`、`#827`）在实体背光开启和关闭时均可显示和更新画面。
- 如果测试 HelixScreen，请在重启和空闲期间监控 Moonraker 和 Klipper 连接状态（`#1012`、`#1021`），并将 `[camera] internal` 保持为 `paxx12` 或 `snapmaker`，以便启动 `lmd`。

### 耗材身份 {#filament-identity}

- 验证启动和 Klipper 重启后，四个进料槽均能检测原厂 Snapmaker 标签和 OpenRFID 标签（`#1025`），并检查实体料架顺序和交换行为（`#942`）。
- 验证 Snapmaker 子类型解码（`#999` 代码 9–18、`Gradient` = 19，以及未知子类型回退到 `Basic`）。
- 如果使用 Spoolman，请验证 14 天卡片缓存过期（`#1013`）、Spoolman 重启后的恢复（`#748`）和已加载线轴的位置镜像（`#987`）。
