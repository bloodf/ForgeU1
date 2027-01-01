---
title: "备用工具头"
---

# 备用工具头 {#backup-toolhead}

料盘卡住或用完时，使用另一个工具头继续打印。

原厂固件只在料盘用完时自行切换，且只切换到匹配的耗材。料盘缠绕时，它会暂停并等待。本功能也能处理料盘缠绕，并允许您选择其他颜色或品牌的备用耗材。

该功能默认禁用。

## 设置 {#setup}

1. 在触摸屏上开启 **Auto-Refill** 和 **Air Printing Detection**
2. 装入备用料盘，并在触摸屏上设置其耗材
3. 在 Firmware Config 中打开 **Snapmaker Components → Backup Toolhead** 并选择模式

![Firmware Config 设置中的 Backup Toolhead](images/backup_toolhead_setting.png)

| 模式 | 作用 |
|---|---|
| Disabled | 原厂行为 |
| Automatic | 切换到品牌、类型和子类型相同的工具头。优先使用相同颜色。仅当原厂自动续料设置允许时才使用其他颜色 |
| Touchscreen | 同上，并在没有相同料盘时在触摸屏上询问备用工具头 |

## 在触摸屏上选择 {#choosing-on-the-touchscreen}

圆圈中的数字是工具头编号，颜色是其中装载的耗材颜色。文字使用触摸屏上所选的语言。

![两个工具头正在打印，并各自选定了备用工具头](images/backup_toolhead_start.png)

- **开始打印时**，每一行显示一个参与打印的工具头以及可以接替它的工具头。如果某个已被标记，则无需点按即由它接替：原厂自动续料会选择它。点按可确认或选择其他工具头。打印不会等待回答，问题会在一分钟后关闭。如果某工具头已装有相同料盘作为备用，则不会询问
- **暂停打印时**，其他工具头会在 20 秒内供您选择。点按其中一个即用它继续打印，或等待以保持暂停。新工具头还会沿用您在开始时选择的备用工具头

  ![打印已暂停，选中了工具头 2 中的白色耗材](images/backup_toolhead_pause.png)

- **料盘停止且没有已知备用时**，打印会暂停，问题保持打开 10 分钟
- **切换过程中**，屏幕会显示由哪个工具头接替。点按可关闭

  ![工具头 2 已停止，正在切换到工具头 4](images/backup_toolhead_switch.png)

备用工具头需要相同的耗材类型（例如 PLA 对 PLA）和相同的喷嘴。该选择仅适用于当前打印。

显示问题时，原厂触摸屏界面会停止，之后继续运行。其文件不会被修改。使用 [HelixScreen](helixscreen.md) 时无法显示该问题；此时功能按自动模式运行。

## 须知 {#good-to-know}

> 暂停后工具头会自行开始移动。请勿将手伸入打印机。

- 缠绕的料盘可能在打印件上留下痕迹。打印机在约 6 mm 耗材后才能发现，因此切换前的最后几条线可能偏细或出现缺口
- 已停止的工具头在同一次打印中不会再次用作备用
- 打印继续时，缠绕提示可能仍保留在触摸屏上

## 与 `SWITCH_PRINT_EXTRUDER` 配合使用 {#with-switch_print_extruder}

[`SWITCH_PRINT_EXTRUDER`](switch_print_extruder.md) 可从控制台将打印转移到另一个工具头。两者可以一起使用：

- 该命令造成的暂停不会在触摸屏上弹出问题
- 如果在问题打开时发送该命令，命令开始后点按将不再切换工具头
- 开始时选择的备用工具头仍归旧工具头。如果新工具头停止，则使用匹配的工具头，或在 Touchscreen 模式下询问您
- Backup Toolhead 只提供相同类型的耗材。要改用其他类型继续打印，请使用带 `FORCE=1` 的命令

## 检查是否正常工作 {#checking-that-it-works}

日志位于 `/var/run/backup-toolhead.log`。通过 SSH 执行以下命令，可在不触碰料盘的情况下将正在打印的工具头视为缠绕：

```bash
/etc/init.d/S99backup-toolhead test
```

打印机会暂停、切换到备用工具头并继续打印。
