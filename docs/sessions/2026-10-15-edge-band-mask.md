# 2026-10-15 竖直边 1.5 mm 阻焊开窗与离边 1 mm

**目标：** 左右竖直边 1.5 mm 过孔带绿油开窗（不包覆阻焊）；一般器件 courtyard 离 Edge.Cuts ≥ 1.0 mm。

## 决策与约束

- 边带 GND 缝合过孔：`TENTING_MODE_NOT_TENTED`（正反面）。
- F.Mask / B.Mask 各两条 1.5×板高填充矩形开窗。
- 器件离竖直边 ≥ 1 mm；冻结板边连接器除外。
- 中途一次粗暴网格搜索卡死已杀；板面以复核结果为准。

## 结果

| 项 | 状态 |
|---|---|
| 边带过孔去包覆 | **33** |
| 阻焊开窗条 | **4**（L/R × F/B） |
| 非保护件离边 <1 mm | **0** |
| 保护件仍贴边 | `J1301`/`J1302` courtyard≈0.58 mm（FX23L 锚点，保留） |

工具：`fix_edge_band_mask_clearance.py`、`fix_edge_band_pass2.py`；`fix_pdn_drc_stitch.py` 新建缝合孔亦写 NOT_TENTED。

## 文档

- `sdr-gates.md` → `mech_clearance` §4–7
- `pcb-layout-handbook` 左右板边与离边规则
- 位号对照图已重出

## 未决

- `J1301`/`J1302` 贴边为设计锚点，不内移。
- 发板前目视阻焊层确认边带开窗连续、与座焊盘桥接合规。
