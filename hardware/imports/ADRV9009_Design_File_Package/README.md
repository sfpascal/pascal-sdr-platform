# ADRV9009 设计文件包（导入源）

ADI 单片 **ADRV9009-W/PCBZ** 射频卡（Talise Design Package）。版权属 Analog Devices, Inc.，只作电路对照，不改画、不再分发。

分析见 [`docs/specs/adrv9009-w-pcbz-sample-circuit-analysis.md`](../../../docs/specs/adrv9009-w-pcbz-sample-circuit-analysis.md)。

## 是什么

| 项 | 值 |
|---|---|
| 板 | 图号 `02_047210` / PCB `08_047210b` / P/N **09-047210 Rev B** |
| 形态 | 单片 ADRV9009 FMC 射频卡 + Samtec `ASP-134488-01` 400 针 SEARAY 接 EVAL-TPG-ZYNQ3 母板 |
| 器件 | ADRV9009（BGA196 14×14）、**AD9528BCPZ**、122.88 MHz VCXO、**ADP5054** 四路 buck |
| PCB | **14 层**，6 个地层 + 2 个电源层，盲/埋孔多阶，Allegro 16.2，裸板电测 + TDR |

## 目录内容

| 路径 | 说明 |
|---|---|
| `ADRV9009/ADRV9009-W_PCBZ_Schematic_RevB.pdf` | 9 页原理图 |
| `ADRV9009/ADRV9009-W_PCBZ_BOM_RevB.csv` | BOM（含 DNI 预留位） |
| `ADRV9009/ADRV9009-W_Layout_RevB.brd` | Allegro 板图，**KiCad 10 可导入** |
| `ADRV9009/ADRV9009-W_PCBZ_Gerbers_RevB/` | 14 层光绘 + 钻孔 + IPC-356 |
| `s-parameters/` | TX / RX / ORX 封装阻抗 `.s1p` |
| `IBIS AMI/` | SERDES 串行器/解串器 IBIS-AMI |
| `IBIS/` | GPIO / SYNC（CMOS 与 LVDS 两版）IBIS |
| `BSDL IBIS/` | JTAG BSDL |
| `User Guide/` | UG-1295 硬件参考手册、UG-1378 评估板指南 |

## 本项目边界

| 可借鉴 | 不要照搬 |
|---|---|
| 9009 去耦配方、RF 巴伦/匹配与预留位、AD9528+VCXO 接法、LVDS 端接、JESD AC 耦合位置 | SEARAY 母板接口、14 层 6 地层叠层与多阶盲埋孔、评估板级的 SMA/U.FL 测试口规模与监测链 |
