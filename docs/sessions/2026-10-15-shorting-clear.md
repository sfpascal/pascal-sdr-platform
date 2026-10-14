# 2026-10-15 短路个案清理

**目标：** 清掉剩余 pad 短路（Type-C/MH/热焊盘/PTH），不下信号铜。

## 决策与约束

- 只挪 DRC `shorting_items` 涉及的 SOFT（及 `U0603`）；不碰 BGA/GPPO/Type-C/J130x/MH 锚点。
- 碰撞检测必须含 **通孔 + 背面闪铜**（EPAD/PTH），不能只查同面 `IsFlipped` SMD。
- 大半径 FX23L 清场禁用（此前会堆叠）。

## 结果

| 项 | 前 (15e) | 后 (15f) |
|---|---:|---:|
| DRC 合计 | 729 | **591** |
| error | 275 | **135** |
| `shorting_items` | 65 | **0** |
| `courtyards_overlap` | 21 | 63（挪件代价） |
| `via_dangling` | 96 | 96 |
| 未连接 | 499 | 499 |
| 信号走线 | 0 | 0 |

挪件 34（含 `U0603`）；失败 0。清单 `D:/pascal-build/pcb/fix_shorting_softs.json`。

## 变更

- `hardware/kicad/tools/fix_shorting_softs.py`（新）
- `pascal-sdr-min.kicad_pcb` / `sync_pcb_from_schematic.py` PLACEMENTS
- `assembly/refdes-top.pdf` / `refdes-bottom.pdf` 已重出
- DRC：`drc_report_2026-10-15f.json`

## 文档同步

- 未改原理图；电源树/时钟树 **已查无需改**。
- 位号对照图已重出。

## 下一步

1. 摊开新增 courtyard 叠压（可选）。  
2. `via_dangling` / 平面缝合细排。  
3. 低速/关键布线仍 **NO-GO**，门禁未齐。
