---
title: "触摸屏翻译"
---

# 触摸屏翻译 {#touchscreen-translations}

选择内置翻译，或上传自己的触摸屏文本和错误消息。打印机默认使用原厂语言。

| 选项 | 语言 |
|---|---|
| `stock` | 原厂固件语言（默认） |
| `pl-PL` | Polski（波兰语） |
| `it-IT` | Italiano（意大利语） |
| `pt-PT` | Português（葡萄牙语，葡萄牙） |

## 选择语言 {#selecting-a-language}

1. 打开 [U1 Studio](firmware_config.md)。
2. 在 Snapmaker 组件下的**触摸屏语言**中选择语言。
   触摸屏界面会重启。
3. 在触摸屏上选择英语。此时会显示所选语言。

也可通过 [SSH](ssh_access.md) 在 `extended/extended2.cfg` 中手动设置并重启：

```ini
[components]
gui_language: pl-PL
```

## 上传语言 {#uploading-a-language}

1. 从 `/home/lava/resource/locales/en-GB.json` 中的原厂英文文件
   和 `/home/lava/resource/text/exception_en-GB.json` 开始。复制文件前选择**使用原厂语言**，以获取原始英文文本。
2. 将文件命名为 `<code>.json` 和 `exception_<code>.json`，两者使用相同的
   语言标签。例如 `cs-CZ` 和 `sr-Latn-RS`。英语（`en-GB`）和内置翻译不能覆盖。在触摸屏文件中将 `language_name` 设为 U1 Studio 中显示的名称。
3. 在 U1 Studio 设置中打开**触摸屏语言文件**。选择两个
   文件，选择**上传语言文件**，然后**启用**保存的语言。触摸屏会重启。在触摸屏上选择英语。

使用 UTF-8 JSON，键必须唯一、值类型与原厂一致，每个字符串中 `#` 和 `%` 占位符的数量也必须相同。每个文件最大 256 KiB。每个文件至少提供一半的原厂文本条目。缺失条目使用当前原厂英文文本。最多可存储 32 种上传语言。

替换正在使用的上传语言前，请选择其他语言或**使用原厂语言**。删除正在使用的上传语言时会先切换到原厂语言。**保护活动打印**设置会在打印或暂停期间阻止语言更改和删除。

如果无法打开 U1 Studio，请使用[安装指南](install.md)中的 USB `extended-recover.txt` 或 `full-recover.txt` 流程。恢复会将语言选择重置为原厂语言。上传的文件保留在磁盘上，之后可再次选择。

## 限制 {#limits}

- 所选语言仅替换英语。其他原厂语言
  不变，因此要在触摸屏上选择英语才能看到翻译。
- 只有原厂 Snapmaker 界面会被翻译，
  [HelixScreen](helixscreen.md)、网页界面或其他应用不会。选择 HelixScreen 作为界面时不会更改任何内容。
- [推送通知](notifications.md)从同一个英文文件获取错误消息，
  因此也会以所选语言发送。
- 大多数上传语言使用原厂 Roboto 字体。`ar-SA` 和 `ro-RO` 标签使用
  内置的阿拉伯语和罗马尼亚语字体。包含其他不受支持字符的文本可能显示不正确。

## 添加语言 {#adding-a-language}

欢迎通过拉取请求贡献翻译。功能原理及添加或更新语言的方法参见[覆盖层 README](https://github.com/bloodf/ForgeU1/blob/develop/overlays/firmware-extended/43-feature-gui-i18n/README.md)。

## 致谢 {#credits}

此机制和波兰语翻译由 xtronets 提供（[#919](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/919)）。意大利语和葡萄牙语翻译由 u1lab 提供（[#931](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/931)）。上传功能和额外字体借鉴了上游 [#1032](https://github.com/paxx12-snapmaker-u1/SnapmakerU1-Extended-Firmware/pull/1032)。
