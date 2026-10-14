# 2026-10-15 netclass 清单 + PDN/DRC 缝合

**目标：** 按布线路径推进——复核 RF 差分 netclass 并导出清单 → 清 DRC/PDN 缝合；不下信号铜。

## 决策与约束

- 信号走线仍 **0**；不进入时钟/LPDDR/JESD/RF 布线。
- `RF_DIFF`×24 已确认；全量清单导出复核。
- PDN 清理只做：**L9–L10 异网微孔清除** + **左右 1.5 mm 边带 GND 缝合过孔**；大范围 keepout 挪件会堆叠短路，已回退。
- 布局基线取 `silk-export.kicad_pcb`（01:04，重叠清理后），再叠安全 PDN 步骤。

## 结果

### Netclass

| 项 | 值 |
|---|---|
| 有名网络 | 797 |
| `RF_DIFF` | **24** |
| `RF_50` | 21 |
| `JESD_100` | 52 |
| 清单 | `D:/pascal-build/pcb/netclass_checklist_2026-10-15.{json,csv}` |

Critical 仍在 Default 者多为电源 PG/使能/ULPI/控制，非阻抗铜漏配。

### DRC / PDN

| 项 | 本轮前（15.json） | 本轮后（15d.json） |
|---|---:|---:|
| 违规合计 | 763 | **729** |
| error | 318 | **275** |
| `shorting_items` | 74 | **65** |
| 其中 L9–L10 微孔短路 | 9 | **0** |
| `via_dangling` | 93 | 96 |
| `holes_co_located` | 199 | 199（VIP 叠孔预期） |
| 未连接 | 499 | 499 |
| 过孔 | ~1144 | **1153**（+边带缝合；−异网 L10） |

操作：清除 24 个 L9–L10 异网微孔；新增 33 个边带 GND 通孔；铜区重填。

## 变更文件

- `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb` / `.kicad_pro`
- `hardware/kicad/tools/export_netclass_checklist.py`（新）
- `hardware/kicad/tools/fix_pdn_drc_stitch.py`（安全默认：仅 purge+stitch）
- `hardware/kicad/tools/pcb_rules.py`（既有 `RF_DIFF`）
- 审计：`drc_report_2026-10-15d.json`、`pdn_drc_stitch.json`

## 文档同步

- 未改原理图；电源树/时钟树 **已查无需改**。
- 最终安全路径未改位号坐标，位号图未重出。

## 开放 / 下一步

1. 剩余 ~65 短路：入口 Type-C/MH 邻件、背面去耦贴靠等——个案挪开，禁 FX23L 大半径清场。  
2. `via_dangling`：平面连通与局部铜皮，随 PDN 细排。  
3. **门禁未齐**：普通低速 / 关键布线仍 **NO-GO**。齐后再按 时钟/复位 → LPDDR → JESD → RF。
