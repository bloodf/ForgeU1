---
title: "服务钩子"
---

# 服务钩子 {#service-hooks}

这是固件叠加层的扩展契约。它用独立维护的钩子文件取代对原厂服务初始化脚本的功能补丁。

Klipper、Moonraker 和 LMD 初始化脚本在处理服务操作前加载可选 shell 钩子。钩子为固件功能和本地叠加层提供稳定的扩展点，无需进一步修补原厂初始化脚本。

| 服务 | 钩子目录 |
| --- | --- |
| Klipper | `/etc/hooks/klipper.d/` |
| Moonraker | `/etc/hooks/moonraker.d/` |
| LMD | `/etc/hooks/lmd.d/` |

每个可读取的 `*.sh` 文件按字典顺序加载。钩子通过 `$1` 接收服务操作：`start`、`stop` 或 `restart`。钩子与初始化脚本共享 shell 环境，因此可以在服务启动前调整导出的环境变量或服务变量。

顺序重要时请使用数字文件名前缀。例如，`20-camera-selection.sh` 在 `10-firmware-imposter.sh` 之后运行。

## 示例 {#example}

创建 `/etc/hooks/moonraker.d/10-example.sh`：

```sh
if [ "$1" = start ]; then
    export EXAMPLE_OPTION=enabled
fi
```

必须有意阻止操作的钩子可以使用 `exit 0`；这会使调用它的初始化脚本成功退出。不要在常规设置中使用 `exit`，因为它会阻止后续钩子和原厂服务操作运行。
