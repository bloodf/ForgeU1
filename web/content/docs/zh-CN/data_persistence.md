---
title: "数据持久化"
---

# 数据持久化 {#data-persistence}

默认情况下，Snapmaker 固件会在重启时重置所有系统更改以保持稳定。

## USB 设备规则 {#usb-device-rules}

对于 USB 集线器或串口适配器，请保持系统持久化和触摸屏调试模式关闭。创建 `/oem/printer_data/config/extended/udev.d/` 并在其中保存一个以 `.rules` 结尾的纯文本文件。使用以下一行或两行。将 `2148` 和 `7022` 替换为集线器的四位小写十六进制厂商和产品 ID。

```text
SUBSYSTEM=="usb", ATTR{idVendor}=="2148", ATTR{idProduct}=="7022", ATTR{power/control}="on"
SUBSYSTEM=="tty", KERNEL=="ttyUSB*", GROUP="lava", MODE="0660"
```

第一行禁用匹配 USB 设备的自动挂起。第二行授予 `lava` 组对 USB 串口的读写权限。请保持空格、字段顺序和引号完全一致。允许空行和以 `#` 开头的注释。最多使用 16 个普通文件，每个 4096 字节，总共最多 16 条不同规则。链接、可执行命令和其他规则会导致整组规则被跳过。

在打印机空闲时，在 Firmware Config 中启用**设置 > 调整 > USB 设备规则**，然后重启。此设置默认禁用。启用时会检查文件并设置 `/oem/.persist_udev`。每次启动时会在 Klipper 启动前再次检查，并将规则写入 `/run/udev/rules.d/`。更改和禁用操作在重启后生效。USB 恢复和故障排查重置操作会移除该标志。

## 启用系统持久化 {#enable-system-persistence}

要持久化对 `/etc` 的系统级更改（SSH 密码、授权密钥等）：

```bash
touch /oem/.debug
```

要恢复原始系统状态：

```bash
rm /oem/.debug
reboot
```

## 打印机数据 {#printer-data}

无论 `/oem/.debug` 如何，`/home/lava/printer_data` 目录始终持久保留。

## SSH 密钥 {#ssh-keys}

无论 `/oem/.debug` 如何，SSH 密钥在重启和固件升级后都会保留：

- `/oem/dropbear/` 保存 `root` 的授权密钥和 ed25519 主机密钥。只有 `root` 可以打开它
- `/oem/printer_data/dropbear/authorized_keys_lava` 保存 `lava` 的授权密钥

早期版本将它们全部存储在 `/oem/printer_data/dropbear/` 中。更新后 SSH 首次启动时，`root` 的密钥和主机密钥会移到 `/oem/dropbear/`，且只移动一次。参见 [SSH 访问](ssh_access.md#authorized-keys)。

## 固件升级 {#firmware-upgrades}

**固件升级会清除系统覆盖层并删除 `/oem/.debug`。**

升级后，如有需要可以重新启用持久化：

```bash
touch /oem/.debug
```
