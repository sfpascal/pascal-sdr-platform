# ADRV9009

本目录只放 **ADRV9009** 器件手册、API/调试包与说明。产品页：[analog.com/ADRV9009](https://www.analog.com/en/products/adrv9009.html)。版权属 ADI，仅作本仓库设计对照。

| 文件 | 说明 |
|------|------|
| [ADRV9009.pdf](ADRV9009.pdf) | 数据手册 Rev. B |
| [adrv9008-1-w-9008-2-w-9009-w-hardware-reference-manual-ug-1295.pdf](adrv9008-1-w-9008-2-w-9009-w-hardware-reference-manual-ug-1295.pdf) | UG-1295 硬件/API 参考 |
| [adrv9009-register-and-debug.md](adrv9009-register-and-debug.md) | 寄存器与调试入口（无公开逐位寄存器手册） |
| [adrv9009-api-source-code.zip](adrv9009-api-source-code.zip) | 官方 API 源码包 |
| [adrv9008-x-adrv9009-profile-config-tool.zip](adrv9008-x-adrv9009-profile-config-tool.zip) | Profile / Filter 配置工具 |
| [adrv9009-release-build-software-release-notes.pdf](adrv9009-release-build-software-release-notes.pdf) | 软件发布说明 |
| [ADRV9009-SDCARD.zip](ADRV9009-SDCARD.zip) | 评估卡 SD 镜像 |
| [DpdGui_RelNotesv3p1p0.pdf](DpdGui_RelNotesv3p1p0.pdf) | DPD GUI 发行说明 |
| [troubleshoot-and-fine-tune-digital-predistortion.pdf](troubleshoot-and-fine-tune-digital-predistortion.pdf) | DPD 调试文章 |

裸机驱动在 `firmware/no-OS/`（[说明](../../../firmware/NO-OS.md)）。满配 200 MHz 的 FPGA GTH 约束见 `docs/specs/adrv9009-full-duplex-200mhz-mpsoc.md`。板级时钟默认 **AD9528**（不是 AD9250）；与 HMC7044 等替代件见 [`docs/specs/adrv9009-clock-chip-selection.md`](../../specs/adrv9009-clock-chip-selection.md)。MPSoC 对接 9009 的电路对照见 [`docs/specs/adrv9009-zu11eg-jesd-reference.md`](../../specs/adrv9009-zu11eg-jesd-reference.md)（导入目录 `hardware/imports/adrv9009-zu11eg/`）。

## 特性摘要

双通道敏捷射频收发器：2 发、2 收，外加 2 输入时分共用的 ORx（TDD PA 预失真）。片内分数 N 射频/时钟综合器、AGC、QEC、直流校正与数字滤波。封装 12 mm × 12 mm、196 球 CSP_BGA。

| 项 | 指标（Datasheet Rev. B） |
|------|--------------------------|
| 调谐范围 | 75 MHz – 6000 MHz |
| 接收带宽 | 最大 **200 MHz** |
| 发射合成带宽 | 最大 **450 MHz** |
| 观察接收带宽 | 最大 **450 MHz**（与主接收时分） |
| 数据接口 | **JESD204B**，lane 最高 **12.288 Gb/s** |
| 控制 | 4 线 SPI；核心约 1.3 V / 1.8 V |
| 多片同步 | 射频 LO 与基带时钟可相位同步 |
