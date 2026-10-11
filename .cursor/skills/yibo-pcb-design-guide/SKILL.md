---
name: yibo-pcb-design-guide
description: Apply verified 2006 Yibo (一博科技) PCB house-practice as a DFM/layout overlay—placement keepouts, fanout, PDN, clocks, Ethernet/USB/RF, silkscreen, fab notes—after checking corrections. Use when designing or reviewing PCB layout, spacing, fiducials, decoupling fanout, fabrication notes, or when the user mentions 一博, Yibo, CE29, or that design guide. Never override Pascal SDR frozen HDI/LPDDR4/JESD rules or copy the source PDF.
---

# 一博 PCB 设计指导（已校验 overlay）

源文档：深圳市一博科技有限公司《PCB设计指导书》Ver 1.0，2006-08-10，Cadence Allegro 内部稿，66 页。原件在网盘 `CE29一博科技PCB/`，**机密 / 版权所有**。本 skill 只保留抽象后的工程规则，不摘录原文、不入库 PDF、不复制作图。

先读：

1. [verified-rules.md](verified-rules.md) — 经 IPC / JEDEC / USB-IF / PCI-SIG 核对后仍可用的规则
2. [corrections.md](corrections.md) — 错误、单位混用、排版笔误
3. [vintage-and-conflicts.md](vintage-and-conflicts.md) — 2006 过时项，以及与本仓库冻结约束的冲突
4. [source-map.md](source-map.md) — 章节索引（便于回查原件，不是引用许可）

本 skill 是 `$pcb-layout-review` 与 `$pascal-sdr-pcb` 的 **DFM/工艺 overlay**，不是发板门禁。本板现行数字在 [`docs/specs/pcb-layout-handbook-2026-10-11.md`](../../../docs/specs/pcb-layout-handbook-2026-10-11.md)。冲突时优先级：

1. 本仓库冻结规格与 `$pascal-sdr-pcb` / `sdr-gates.md`
2. 器件手册、JEDEC、USB-IF、PCI-SIG、IPC-2221/2152/7351、板厂工艺单
3. 本 skill 的 [verified-rules.md](verified-rules.md)
4. 一博原文（仅作历史语境）

## 何时用

- 布局间距、基准点、压接/插拔禁布、传送边、拼板辅助边
- 电源/地分割、去耦与电源模块 fanout、时钟/晶体、网口变压器挖空
- 丝印极性、阻焊桥、安装孔禁布、叠层/钻孔/阻抗说明
- 用户点名「一博指导书」「CE29」或要对那份 PDF 做审查

不要用它决定：LPDDR4 拓扑、JESD/GTH 阻抗、0.8 mm BGA 盘中孔、嘉立创 HDI 叠层、Gerber 是否镜像。

## 工作顺序

1. 确认板级源是 **KiCad 10**，不是 Allegro。忽略原文 Anti-Etch、Board Geometry/Dimension、Film mirrored、RS-274-D、PCBTEMP 操作步骤。
2. 把原文数字先对照 [corrections.md](corrections.md)。未列出的速率单位默认怀疑 `MB`/`GB` 实为 `Mb`/`Gb`。
3. 按 [verified-rules.md](verified-rules.md) 审查布局 → 电源地 → 关键信号 → fanout → 接口模块 → 丝印/钻孔说明。
4. 每条规则标来源：`VERIFIED` / `DATED` / `WRONG` / `CONFLICTS_PASCAL`。`WRONG` 与 `CONFLICTS_PASCAL` 不得写入 DRC。
5. 载流用 **IPC-2152** 或板厂表，不要用原文「MIL-STD-275」表当唯一依据。
6. 证据写 `.pcba-workflow/`。状态只允许 `PASS` / `BLOCKED` / `USER_REVIEW`。

## 对 Pascal SDR 的硬限制

- 线宽/间距、阻抗、微孔：跟嘉立创 10 层一阶 HDI 工艺单，不跟原文 6/7 mil、4/5 mil。
- 0.8 mm BGA：一阶盲孔 + 盘中孔 + 塞树脂，不是「BGA 区绿油塞孔、禁止盘中孔」。
- 内存：LPDDR4 / UG583，不是 SDRAM/DDR1 的 ±25 mil 与 SSTL_2。
- 地：数字/射频不割成孤岛。网口变压器挖空仍然适用。
- 发板：Gerber RS-274X / X2，底层**不**镜像；表面处理沉金，不是默认喷锡。

## 输出

审查时用短表，不要复述 PDF：

```markdown
| 项 | 一博说法 | 判定 | 本板采用 |
|----|----------|------|----------|
| 例：USB 速率 | 480MB | WRONG（480 Mb/s） | 按 USB-IF |
```
