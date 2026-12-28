---
title: "Klipper 和 Moonraker 自定义包含文件"
---

# Klipper 和 Moonraker 自定义包含文件 {#klipper-and-moonraker-custom-includes}


通过 Fluidd/Mainsail 网页界面添加自定义 Klipper 和 Moonraker 配置文件。

配置文件自动从以下位置包含：
- Klipper：`extended/klipper/*.cfg`
- Moonraker：`extended/moonraker/*.cfg`

## 用法 {#usage}

1. 打开 Fluidd 或 Mainsail（`http://<printer-ip>`）
2. 转到 **Configuration** 标签页
3. 进入 **extended/klipper/** 或 **extended/moonraker/** 文件夹
4. 创建包含自定义配置的 `.cfg` 文件
5. 更改后重启相应服务

### 示例：自定义 Klipper 宏 {#example-custom-klipper-macro}

创建 `extended/klipper/custom-macros.cfg`：

```cfg
[gcode_macro CUSTOM_MACRO]
gcode:
    G28
    G1 Z10 F600
```

摄像头配置示例参见[摄像头支持](camera_support.md#configuration)。

## 重要说明 {#important-notes}

- `extended/klipper/` 和 `extended/moonraker/` 中的所有 `.cfg` 文件都会自动包含
- 配置文件在重启后保留
- 不要修改或删除 `00_keep.cfg` 占位文件
- 无效配置会阻止 Klipper/Moonraker 启动
- 打印前请仔细测试更改

## 配置恢复 {#configuration-recovery}

如果无效配置导致 Moonraker 出错（打印机无法连接 WiFi），请参见[固件配置 - 恢复与重置](firmware_config.md#recovery--reset)中的恢复说明。

## 另请参阅 {#see-also}

- [Klipper 打印钩子](klipper_hooks.md) - 在自定义包含文件中响应 `PRINT_START`、`PRINT_END` 和 `CANCEL_PRINT` 事件
