# 器件 datasheet

按 **器件型号** 分子目录。通用应用笔记留在本层。版权属原厂，仅作设计对照。

手册随仓入库，`*.pdf` / `*.zip` 走 Git LFS（与 ADRV9009、AD9528 等已有目录一致）。本页同时记录版本与来源，便于换版核对。

| 路径 | 内容 |
|------|------|
| [ADRV9009/](ADRV9009/) | ADRV9009 数据手册、UG-1295、API/Profile 包、调试说明 |
| [AD9528/](AD9528/) | JESD204B/C 时钟发生器（本平台推荐，给 9009 供 DEV_CLK/SYSREF） |
| [AD9250/](AD9250/) | 双通道 14-bit ADC（不是时钟芯片，仅作对照） |
| [MPSOC/](MPSOC/) | Zynq UltraScale+ 平台级手册，见下表 |

时钟选型见 [`docs/specs/ad9528-vs-ad9250.md`](../specs/ad9528-vs-ad9250.md)。后续器件同样用订货型号建文件夹，不要把手册摊在这一层。

## MPSOC/

| 文件 | 版本 | 用途 | 来源 |
|------|------|------|------|
| `ug583-ultrascale-pcb-design.pdf` | **v1.29，2025-12-23，381 页** | UltraScale+ PCB 设计指南；本仓 LPDDR4 走线规则的唯一依据 | <https://docs.amd.com/r/en-US/ug583-ultrascale-pcb-design/> |

UG583 常用章节页码：

| 章节 | 页 |
|------|----|
| Transceiver PCB Routing Guidelines（GTH/GTY） | 11 |
| Reference Stackup | 23 |
| General Memory Routing Guidelines | 26 |
| Adjusting for Different Stack-Ups | 39 |
| PCB Guidelines for LPDDR4 Memories without ECC (PS) | 69 |
| PCB Guidelines for LPDDR4 Memories with ECC (PS) | 78 |
| PCB Routing Guidelines for LPDDR4 in High-Density Interconnect Boards | 92 |
| PS 接口（eMMC / SD / USB / PCIe / DisplayPort 等） | 205+ |

摘录与本板对照见 [`docs/specs/lpddr4-routing-rules-ug583.md`](../specs/lpddr4-routing-rules-ug583.md)。

相关：AMD 板级手册镜像在 [`hardware/imports/amd-docs/`](../../hardware/imports/amd-docs/)；ZCU10x 的 Allegro/Gerber 因账号出口合规校验失败无法下载。
