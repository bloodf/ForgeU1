---
title: "打印机主机名"
---

# 打印机主机名 {#printer-hostname}

打印机请求 IP 地址（DHCP）时，可以向路由器发送原厂主机名（`U1`）、配置的打印机名称或自定义名称。大多数家庭路由器会将该主机名加入本地 DNS，因此可以使用 `http://workshop-u1.home.lan` 之类的地址访问打印机，而不必使用 IP 地址。

默认情况下，ForgeU1 使用**原厂（U1）**，因此在 Firmware Config 中启用自动或自定义主机名之前，行为与原厂固件一致。

## 模式 {#modes}

在 [Firmware Config](firmware_config.md) 的 **设置 > 网络 > 主机名**下配置模式，或在 `extended/extended2.cfg` 的 `[network]` 下配置：

```ini
[network]
hostname_mode: stock   # stock (default), auto, or custom
# hostname: shop-printer
```

- **原厂（U1）**（`stock`，默认）— 将系统主机名保持为 `U1`，不运行后台重命名监视器。从 `auto` 或 `custom` 切回时会恢复 `U1` 并续订 DHCP 租约。
- **自动（打印机名称）**（`auto`）— 将触摸屏或 Fluidd 中设置的打印机名称转换为有效主机名，并监视名称更改。更改名称后几秒内，主机名会更新，打印机也会续订 DHCP 租约。
- **自定义…**（`custom`）— 使用存储在 `[network] hostname` 中的固定主机名（1–63 个字母、数字或连字符）。

## 重命名打印机 {#renaming-the-printer}

选择<strong>自动（打印机名称）</strong>时，打印机名称会转换为 RFC 1123 主机名标签：

- 字母转换为小写
- 删除撇号
- 空格和其他字符转换为 `-`
- 合并连续的 `-` 字符，并删除开头和末尾的 `-` 字符
- 结果截断至 63 个字符

| 打印机名称 | 主机名 |
|--------------|----------|
| `U1`（默认） | `u1` |
| `Kim's U1 #2` | `kims-u1-2` |
| `Workshop U1` | `workshop-u1` |
| `打印机` | `u1`（没有剩余可用字符） |

## 在 Firmware Config 中配置 {#configuring-in-firmware-config}

1. 打开 [Firmware Config](firmware_config.md)。
2. 转到 **设置 > 网络 > 主机名**，选择**原厂（U1）**、<strong>自动（打印机名称）</strong>或**自定义…**。
3. 对于**自定义…**，输入由 1–63 个字母、数字或连字符组成的主机名。

![Firmware Config 中的主机名设置](screenshots/hostname-setting.png)

![输入自定义主机名](screenshots/hostname-custom.png)

如需更改现有自定义主机名，请先选择<strong>原厂（U1）</strong>或**自动（打印机名称）**，然后再次选择**自定义…**。

Firmware Config 顶部的**网络**部分显示当前主机名；如果路由器提供 DNS 域名，也会附加该域名。例如：`workshop-u1.home.lan`。

![网络状态部分中的当前主机名](screenshots/hostname-status.png)

如果名称无法解析，请检查路由器设置。部分路由器不会在 DNS 中注册 DHCP 主机名，或者需要启用“DHCP 主机名注册”或“本地 DNS”。
