---
title: "SSH 访问"
---

# SSH 访问 {#ssh-access}

从 v1.2.0 开始，打印机 GUI 原生支持 SSH 访问。

依次进入 `Settings` > `Maintenance` > `Root Access` > 同意（向下滚动以接受）> `Open`。

从打印机 Web 界面切换 SSH：

1. 在浏览器中打开 `http://<printer-ip>/firmware-config/`。
2. 向下滚动到 SSH 访问区域并选择：
   - `Enabled` - 密码和公钥登录
   - `Enabled (Public key only)` - 仅公钥登录，禁用密码登录
   - `Disabled`

## 通过 USB 启用 SSH {#enabling-ssh-via-usb}

如果无法完成初始设置或无法访问触摸屏或 Web 界面，例如使用 `extended-recover.txt` 或 `full-recover.txt` 后（两者均会将 `[remote_access]` `ssh` 重置为 `false`），可以通过 FAT32 USB 驱动器在启动时启用 SSH：

1. 在 FAT32 USB 驱动器上创建名为 `enable-ssh.txt` 的空文件
   （在隐藏文件扩展名的 Windows 上也可识别 `enable-ssh.txt.txt`）。
2. 将 USB 驱动器插入打印机并重启。
3. 启动期间，`S49extended-config` 将 `[remote_access]` `ssh` 设为 `true`，位置为
   `extended2.cfg`，仅当回读的 `[remote_access]` `ssh` 为 `true` 时删除触发文件，将诊断日志写入 USB 驱动器上的 `enable-ssh-log.txt`（UTC 时间戳、SSH 启用结果以及 `eth0` 和 `wlan0` 上的 IPv4 地址），然后同步驱动器。如果 `extended2.cfg` 无法解析或回读的 `ssh` 不为 `true`，`enable-ssh.txt` 将保留在 USB 驱动器上，`enable-ssh-log.txt` 记录错误并建议 `extended-recover.txt`。
4. 打印机在后台等待 Dropbear 响应和 IPv4 地址分配，最长等待 90 秒。日志中的 `dropbear` 表示服务是否响应，`ssh_enable` 表示设置是否生效。请等待整整 2 分钟后再移除 USB 驱动器。
5. 移除 USB 驱动器，必要时检查 `enable-ssh-log.txt`
   以确认结果或查询打印机 IP 地址。

`enable-ssh.txt` 始终将 `ssh` 设为 `true`。如果 `ssh` 为 `pubkey_only`，触发文件会覆盖该值，密码登录将重新生效，直到您再次在 Web 界面中设置 `Enabled (Public key only)`。

可以在同一 USB 驱动器上将 `enable-ssh.txt` 与 `extended-recover.txt` 一同放置，以便在不失去 SSH 访问的情况下重置配置。详情参见[通过 USB 重新启用 SSH](firmware_config.md#re-enabling-ssh-via-usb)。

## 凭据 {#credentials}

- 用户：`root` / 密码：`snapmaker`
- 用户：`lava` / 密码：`snapmaker`

使用 `Enabled (Public key only)` 时，这些密码不被接受；请改用密钥登录。

## 设置公钥登录 {#setting-up-public-key-login}

上传公钥需要密码登录，因此请在切换到 `Enabled (Public key only)` 前完成：

1. 在 Web 界面中将 SSH 设为 `Enabled`。
2. 使用上述密码，将公钥复制到打印机上的每个所需用户：

   ```bash
   ssh-copy-id -i ~/.ssh/id_ed25519.pub root@<printer-ip>
   ssh-copy-id -i ~/.ssh/id_ed25519.pub lava@<printer-ip>
   ```

   `ssh-copy-id` 将密钥追加到打印机上的 `~/.ssh/authorized_keys`，该文件链接到持久存储上的文件（参见[授权密钥](#authorized-keys)）。
3. 使用密钥登录以确认其可用：

   ```bash
   ssh root@<printer-ip>
   ```

4. 在 Web 界面中将 SSH 设为 `Enabled (Public key only)`。

如果在上传密钥前切换到 `Enabled (Public key only)`，将无法再通过 SSH 登录。请使用 Web 界面将 SSH 设回 `Enabled` 并上传密钥。

## 连接 {#connecting}

```bash
ssh root@<printer-ip>
```

将 `<printer-ip>` 替换为打印机的 IP 地址。

## 授权密钥 {#authorized-keys}

每个用户的公钥存储在各自单独的目录中：

- `root`：`/oem/dropbear/authorized_keys_root`
- `lava`：`/oem/printer_data/dropbear/authorized_keys_lava`

只有 `root` 可以打开 `/oem/dropbear/`。原厂固件会在每次启动时将 `/oem/printer_data/` 中的所有内容交给 `lava`，因此 `root` 的密钥保存在该目录之外。

SSH 首次启动时，每个用户的 `~/.ssh/authorized_keys` 都会创建为指向上述文件的符号链接，因此添加到该位置的密钥在重启后仍会保留。如果 `~/.ssh/authorized_keys` 已作为普通文件存在，则保持不变，也不会移到 `/oem`。

早期版本将 `root` 的密钥存储在 `/oem/printer_data/dropbear/` 下的 `authorized_keys_root` 中。更新后 SSH 首次启动时，该文件会移到 `/oem/dropbear/`，指向旧路径的 `/root/.ssh/authorized_keys` 符号链接会替换为指向新路径的链接。此移动只执行一次。`lava` 曾可写入旧文件，因此请检查 `/oem/dropbear/authorized_keys_root` 是否只列出了您认识的密钥。

SSH 设置会跳过属于符号链接的密钥文件或目录，并将路径记入日志。

## 主机密钥 {#host-key}

ed25519 主机密钥存储在 `/oem/dropbear/dropbear_ed25519_host_key`，只有 `root` 可以读取。如果不存在，则使用 `dropbearkey` 生成。之前位于 `/oem/printer_data/dropbear/` 中的 `dropbear_ed25519_host_key` 会在更新后 SSH 首次启动时移到该位置，且只移动一次。如果没有该密钥，则改为移动 `/etc/dropbear/dropbear_ed25519_host_key` 处的密钥。两种情况下打印机都保留相同的主机密钥，SSH 客户端不会显示密钥更改警告。

从早期版本升级时，迁移过来的主机密钥之前存储在 `/oem/printer_data/dropbear/` 中，`lava` 可以读取它。要生成新密钥，请删除 `/oem/dropbear/dropbear_ed25519_host_key`，以及 `/etc/dropbear/dropbear_ed25519_host_key`（如果存在），然后重启 SSH。之后 SSH 客户端会显示密钥更改警告。

## 更改密码 {#changing-passwords}

要在重启后保留密码更改，请启用数据持久化。参见[数据持久化](data_persistence.md)。

## 安全注意事项 {#security-considerations}

- SSH 提供对打印机的完整系统访问权限
- 仅在可信网络上启用 SSH
- 不需要时考虑禁用 SSH
- 首次登录后更改默认凭据或使用公钥身份验证
