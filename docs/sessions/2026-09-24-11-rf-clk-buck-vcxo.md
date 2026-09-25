# 2026-09-24 — 5V_RF / 5V_CLK / VCXO 选型

**目标：** 按 ADRV9009-W 板级电源方案锁独立 buck，并选定 122.88 MHz VCXO。

## 决策

- 不整颗照搬 `ADP5054`；抄 INTERFACE / TX-BB / CLOCK / 1.3 V 分轨。
- `TPS62913RPUR` ×3：5.0 V_RF、5.0 V_CLK（OCXO+AD9545）、**3.3 V 独立给 VCXO+AD9528**。
- `TPS62916QRPYRQ1` @1.3 V：手册最坏 3.61 A，禁止 5 V LDO 降 1.3 V。
- VCXO：Taitien `A0145-O-002-3-122.88000MHz` + MABA 变压器（抄板）；备选 Crystek CMOS。

## 文件

- 新增 `docs/specs/rf-clk-buck-vcxo-2026-09-24.md`
- 回写 power-architecture、§13、bom-audit、schematic-readiness、current-bom、README、CATALOG

## 下一步

> 后续改定见 [`2026-09-24-12-tps62916-available.md`](2026-09-24-12-tps62916-available.md)：第三颗 3.3 V buck 已否；`TPS62916` 用户确认可获取。

向 Taitien 询 A0145 交期；WEBENCH 算两颗 62913 + 一颗 62916 电感；MGTAVCC 选型。
