# M.2 螺柱焊盘收到手册 Ø5.3 — 2026-11-01

## 决定

Fei：仍用 Würth **`9774025243R`**，焊盘收到手册 **Ø5.3**（不再用先前相对手册略放大的 Ø5.8）。

## 手册依据

`docs/datasheet/9774025243R/wurth-9774025243R.pdf` p1 Recommended Land Pattern：

| 项 | 值 |
|---|---|
| Suggested solder pad | **Ø5.3** |
| Non plated through hole | Ø3.0（**本板仍省略**，对面无孔无盘） |
| Stencil suggestion | Ø5.2 / 内 Ø3.1（本封装仍用与铜盘同径实心锡膏窗，不另做甜甜圈，避免比手册更紧） |

## Before → After

| | Before | After |
|---|---|---|
| 贴片铜盘 / Mask / Paste | Ø**5.8** | Ø**5.3** |
| 对面 | 无铜无孔 | 不变 |
| CrtYd（尖端独立框） | ±3.15（约盘+0.5） | ±2.9 |
| 丝印/Fab 盘圈 | r2.9 | r2.65 |
| MPN / MH5 BOM-only / MH5_3D | 不变 | **未改** 3D offset |

## 文件

- `hardware/kicad/lib/pascal.pretty/Wuerth_WA-SMSI_9774025243R.kicad_mod`
- `hardware/kicad/lib/pascal.pretty/TE_M.2_1-2199230-x_M-Key_Socket_H4.2mm.kicad_mod`（pad **9** @ tip）
- `hardware/kicad/lib/tools/gen_pascal_lib.py`
- `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`（J1303 实例 pad 9；**未**把 STEP 挂回 TE_M.2）
- 本纪要；`m2-socket-2026-10-07.md` §4.2 同步口径

## Reload（Fei）

1. 若 Pcbnew 已打开 `pascal-sdr-min`：**关掉重开**或 Revert，再对 **J1303** 做一次 Update Footprint from Library（会刷尖端盘到 Ø5.3）。
2. **不要**把 Würth STEP 嵌回 TE_M.2；3D 仍只看 **MH5_3D**（本改未动其 model offset）。
3. 看 **layout4** 不必；主看 `pascal-sdr-min.kicad_pcb`。
