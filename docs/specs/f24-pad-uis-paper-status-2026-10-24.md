# F24 PAD / UIS 纸面状态快照（2026-10-24）

> **不**关闭 F24；**不**放行入口铜。供应门已关。  
> 汇总：[f24-pre-schematic-checklist-2026-10-23.md](f24-pre-schematic-checklist-2026-10-23.md)、[f24-uis-pulse-plan-2026-10-23.md](f24-uis-pulse-plan-2026-10-23.md)。

## 1. 已齐（纸面）

| 项 | 状态 |
|---|---|
| 锁料 F24=A | `TVS1800DRVR` + `SQJQ980EL` + `SMAJ24CA`；VIN `TVS2200` KEEP |
| 原理图/生成器 **Value 文本** | 与锁料一致（§8 核对表） |
| LCSC C# 记录 | 已记；**不再**核库存 |
| UIS/脉冲 **判据草案** | P1–P5+U1 已写 |

## 2. 仍 OPEN（挡铜 / 挡电气闭环）

| 项 | 阻塞 |
|---|---|
| PowerPAK **PAD Pattern** vs `pascal:Vishay_PowerPAK_8x8L_Dual` 几何逐脚比对 | **COND PASS（BOT 2026-10-26）** — 见 [f24-pad-geometry-compare-2026-10-26.md](f24-pad-geometry-compare-2026-10-26.md)；仍要 Fei 目视；不挡供应，**不**自动铜 GO |
| UIS / 热插 **台架截图**（P1–P4、U1） | 挡入口大电流铜 GO |
| datasheet PDF 归档（工程卫生） | **DONE 2026-10-26** — `docs/datasheet/SQJQ980EL/sqjq980el.pdf` |
| conncheck / port-tvs 全文翻案 | 卫生；非铜 GO 唯一门槛 |

## 3. 明确不写死

- 文本换料 ≠ 入口铜冻结 ≠ F24 电气 PASS。  
- 未测不得声称裕量足够。

## 4. 修订

| 日期 | 内容 |
|---|---|
| 2026-10-24 | 纸面状态快照 |
| 2026-10-26 | PAD 比对 COND PASS + 980EL PDF 归档 |
