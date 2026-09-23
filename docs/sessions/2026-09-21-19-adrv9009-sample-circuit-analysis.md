# 2026-09-21 — ADRV9009-W/PCBZ 样板电路分析

**目标：** 分析 `hardware/imports/ADRV9009_Design_File_Package` 里的 ADI 单片 ADRV9009 射频卡电路，提取可借鉴项与不可照搬项。

## 样板识别

图号 `02_047210` / PCB `08_047210b` / P/N **09-047210 Rev B**，Allegro 16.2，BOM `05-047210-01-b`（2018-05）。单片 ADRV9009（BGA196 14×14）FMC 射频卡，经 Samtec `ASP-134488-01` 400 针 SEARAY 接 EVAL-TPG-ZYNQ3；**14 层**（6 地 + 2 电源 + 4 内层信号），盲/埋孔多阶（1-4、1-9、11-14、1-10、1-14），裸板电测 + TDR。

## 提取到的关键设计点

- **电源**：12 V / 1 A 输入（端子或 FMC 12 V），两颗 2 A 保险 + S2A 反接保护；**单颗 ADP5054 四路 buck**（2.2 µH ×2 / 6.8 µH ×2），标注负载为 INTERFACE / TX·BB / CLOCK / 2.5 V，1500·1500·1500·3000 mA。轨名：`1P3_BUCK_OUT`→`VDD1P3_DIG`/`VDDA1P3_ANLG`、`VDDA_1P8`→`VDDA1P8_TX`/`VDDA1P8_BB`、`VDDA_3P3`、`VDD_INTERFACE`(1.8 V)、`3P3V_VCXO`、`3P3V_CLK1`、`LDO_VCO_2P5`。**子轨用铁氧体隔离**（120/470/30 Ω），并留了 `ADP125` LDO 后级位（DNI）。
- **去耦**：9009 侧 **45 × 0.1 µF 0201** + 23 × 1 µF 0402 + 35 × 0.1 µF 0402，另有 9 个 0201 位标 DNI 作余量。
- **时钟**：TAITIEN A0145 **122.88 MHz VCXO** → **MABA-007159-000000 1:1 变压器** → AD9528 `VCXO_IN±`；`OUT1/OUT3`→9009 DEV_CLK，`OUT5/7/8`→SYSREF 系列，`OUT12/13`→FPGA_REF_CLK；LVDS 收端 **100 Ω + 0.1 µF**；`SYSREF_REQ` 由母板发起；另有 `DIR_CLK` 旁路（DNI，调试用）。
- **JESD204B**：4 对 SERDOUT + 4 对 SERDIN，**0.01 µF AC 耦合**，原理图明确标注 **“JESD CAPS CLOSE TO FPGA”**；`SYNCINB/SYNCOUTB` 用 0 Ω 跳线可切 LVDS/CMOS（配两份 IBIS）。
- **RF 前端**：6 × Mini-Circuits **TCM1-83X+**（1:1，10–8000 MHz）+ 1 × TDK **HHM1595A1**（3–8 GHz）+ 4 × 43 nH 绕线电感 + NP0 匹配电容；**30 个 0201 匹配位标 DNI** 作预留；SMA 6 GHz 边沿发射 ×5。
- **控制**：SPI 共享总线 + `SPI_CS0`(9009)/`SPI_CS1`(9528)，读回经 NC7WV125 三态合并；电平用 ADG3304（**已 LTB**）/ADG3301；监测 AD7291 + M24C02。

## 结论

去耦配方、时钟链接法、LVDS/JESD 端接与耦合电容位置、RF 匹配预留位做法可直接借鉴；SEARAY 母板接口、14 层 6 地层叠层与多阶盲埋孔、评估板级测试口与监测链不照搬。样板每个内层信号都夹在地层之间，而本板 §6.2 的 L5/L8 各有一侧参考电源层，先天不足，需靠分割纪律与仿真补。

## 文件创建 / 变更

- 新增：`docs/specs/adrv9009-w-pcbz-sample-circuit-analysis.md`（10 节：资产清单、叠层、电源树、去耦、时钟、JESD、RF、控制、取舍表、下一步）
- 新增：`hardware/imports/ADRV9009_Design_File_Package/README.md`
- 更新：`docs/specs/README.md`（索引补登）
- 本归档：`docs/sessions/2026-09-21-19-adrv9009-sample-circuit-analysis.md`

## 下一步

1. KiCad 10 导入 `ADRV9009-W_Layout_RevB.brd`，量 BGA 扇出与 RF 走线/参考层。
2. 用 `*.s1p` + 巴伦 S 参数仿 RX/TX/ORX 匹配，定本板 0201 预留位值。
3. 用 IBIS-AMI 包跑 4 lane JESD204B 通道仿真，验证 L3 走线与 AC 耦合位置。
4. 把轨名与去耦配方并入 `minimum-system-hardware-framework.md` 电源树章节。
