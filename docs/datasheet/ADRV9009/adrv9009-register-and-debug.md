# ADRV9009 寄存器与调试文档

ADI **没有**对外发布类似 AD9361 UG-570 那种逐位寄存器手册。9009（Talise）配置走片内 ARM + Stream 处理器，官方要求用 **Talise API**，不要手写大部分 SPI 寄存器。

## 能公开拿到的材料

| 文档 | 内容 | 获取 |
|------|------|------|
| [UG-1295 硬件/API 参考手册](adrv9008-1-w-9008-2-w-9009-w-hardware-reference-manual-ug-1295.pdf) | HAL/SPI（15-bit 地址）、API 目录结构、错误处理、调试时 dump ARM / SPI | 已放在本目录；官网：[UG-1295](https://www.analog.com/media/en/technical-documentation/user-guides/adrv9008-1-w-9008-2-w-9009-w-hardware-reference-manual-ug-1295.pdf) |
| **Talise.chm** | API 函数级手册（寄存器级说明在这里，不是独立 PDF） | TES 安装目录 `src/doc/`，或 TES 的 Help 页；随 [设计资源包](https://www.analog.com/en/design-center/landing-pages/001/integrated-rf-agile-transceiver-design-resources.html) 发放，需 myAnalog 登录 |
| `talise_reg_addr_macros.h` | 公开的寄存器**地址**宏（无位域说明） | [no-OS Talise API](https://github.com/analogdevicesinc/no-OS/blob/main/drivers/rf-transceiver/talise/api/talise_reg_addr_macros.h) |
| 评估板用户指南 | 上电、IIO Oscilloscope、JESD 状态 | [Wiki：ADRV9009 Prototyping UG](https://wiki.analog.com/resources/eval/user-guides/adrv9009) |
| Linux 驱动调试 | `debugfs`、`direct_reg_access`、`iio_reg` | [Linux ADRV9009 driver](https://wiki.analog.com/resources/tools-software/linux-drivers/iio-transceiver/adrv9009) |
| no-OS 工程 | TES 导出 `talise_config.c` / `TaliseStream.bin` | 本地 `firmware/no-OS/`（[说明](../../../firmware/NO-OS.md)）；Wiki [no-OS setup](https://wiki.analog.com/resources/eval/user-guides/adrv9009/no-os-setup) |

TES（Talise Transceiver Evaluation Software）在评估板产品页下载，Help 页即 Talise.chm。`Tools → Create Script → Init .c Files` 生成初始化代码，这是官方推荐的“寄存器配置”方式。

## 调试入口（官方路径）

1. **TES GUI**：改 profile、看校准/JESD、再导出 `talise_config.*` 与 Stream 二进制。  
2. **API 日志**：UG-1295 要求实现 `ADIHAL_writeToLog`；失败时读 ARM 校准状态，必要时 dump ARM 存储器和 SPI。  
3. **Linux**：`/sys/kernel/debug/iio/iio:deviceX/` 下 `adi,*` 属性和 `direct_reg_access`（需 root；会绕过驱动，谨慎）。JESD 用 `jesd_status` / IIO Oscilloscope Advanced 插件。  
4. **不要**把 4 路 PS-GTR 当 JESD PHY；9009 只走 PL GTH。

芯片级完整设计包（原理图符号、IBIS 等）同样在上述 design-resources 登录页，不在公开 datasheet 目录。
