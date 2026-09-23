# 2026-09-21 — MPSoC 开源 PCB 设计资源检索

**目标：** 检索有哪些基于 Zynq UltraScale+ MPSoC（不限本项目 XAZU4EV）的开源 PCB 设计文件，作为板级对照来源。

## 决策与约束

- 真正**带板图源文件 + 开源许可**的 ZU+ 设计不多，已锁定 8 个：Apollo SM（KiCad，ATCA，含 Gerber）、Antmicro Kria K26 Devboard（KiCad 7，Apache-2.0）、Antmicro UltraScale+ Processing Module（Altium，Apache-2.0）、CERN OHWR DI/OT SB-ZU（Altium，CERN-OHL-W）、OHWR ZU-SoM、CircuitValley Ultrabase（CC BY 4.0）、OpenAVSwitch（KiCad，进行中）、ultra96v2-design。
- **AMD 官方 ZCU102/104/106 与 Kria 载板**有 Allegro `.brd` + Gerber + 原理图，但要过 design-license 表单，且**不得再分发**；结合先前结论——本机 KiCad 10 可导入 Allegro `.brd`（原理图不可）——这是 DDR4/GTH 叠层与扇出的最佳量化参考。
- **ALINX AXU4EV-P** 与本项目同为 `XCZU4EV-SFVC784`，但公开侧只有 Vivado 例程，无 PCB 源。
- 许可分层记录在文档中：Apache-2.0 / CC BY 4.0 / CERN-OHL-W 义务不同；本仓只放自绘内容与合法导入件。

## 文件创建 / 变更

- 新增：`docs/specs/mpsoc-open-hardware-references.md`（A 类开源源文件 / B 类表单件两张表 + 用法建议）
- 本归档：`docs/sessions/2026-09-21-13-mpsoc-open-hardware-survey.md`

## 开放问题 / 下一步

1. Apollo SM 仓库未标 SPDX，若要借鉴具体布局需先确认许可归属（BU EDF）。
2. 需要时用表单下载 ZCU104 Allegro + Gerber，导入 KiCad 10 量 DDR4/GTH 走线与叠层。
3. OHWR ZU-SoM 的实际文件在 ohwr 项目页而非 GitLab 仓，待要用时再拉。
