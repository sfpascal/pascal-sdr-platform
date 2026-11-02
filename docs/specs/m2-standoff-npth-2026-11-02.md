# M.2 Würth 9774025243R 加手册 Ø3.0 NPTH — 2026-11-02

## 决定

Fei：仍用 **`9774025243R`**；在 Ø5.3 单面 SMT 铜盘中心加手册 **NPTH Ø3.0**（凸台定位主机）；**对面不加铜环**；禁 Ø4.2 PTH / via 阵不变。

依据：`m2-spigot-feasibility-2026-11-02.md`（CONDITIONAL GO）+ Würth `9774025243R` p1 Recommended Land Pattern。

## Before → After

| | Before | After |
|---|---|---|
| 贴片铜盘 / Mask / Paste | Ø**5.3** 单面 | **不变**（库层 `F.*`；板上 J1303 在 B 面 → `B.*`） |
| 板孔 | **无** | **NPTH Ø3.0** @ 盘心（`pad "" np_thru_hole`） |
| 对面 | 无铜无孔 | **无铜环**；仅钻孔/阻焊可随孔开口 |
| PTH / via 阵 | 禁 | **仍禁** |
| MH5_3D STEP offset | (0,0,0) @ 尖端世界坐标 | **未改** |
| TE_M.2 库内 Würth 3D offset | (0,−28.25,0) 仅 Footprint Viewer | **未改**；板级仍由 `pcb_3d` 剥掉、MH5_3D 承载 |

## KiCad 实现

- SMT：`(pad "9"|"1" smd circle … (size 5.3 5.3) (layers "F.Cu" "F.Mask" "F.Paste"))`
- 孔：`(pad "" np_thru_hole circle … (size 3 3) (drill 3) (layers "*.Cu" "*.Mask"))`  
  NPTH 不镀铜、不产生环形焊盘；与座子定位孔写法一致。
- **不是** PCIE §2.5.1 Ø4.2 PTH。

## 文件

- `hardware/kicad/lib/pascal.pretty/Wuerth_WA-SMSI_9774025243R.kicad_mod`
- `hardware/kicad/lib/pascal.pretty/TE_M.2_1-2199230-x_M-Key_Socket_H4.2mm.kicad_mod`（pad **9** + tip NPTH）
- `hardware/kicad/lib/tools/gen_pascal_lib.py`
- `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`（J1303：B 面 Ø5.3 + NPTH @ `(0,-28.25)`；**MH5_3D 未动**）
- `docs/specs/m2-socket-2026-10-07.md` §4.2、`m2-standoff-smt-2026-11-01.md` 口径同步
- 本纪要

## Reload（Fei）

1. 若 Pcbnew 已打开 `pascal-sdr-min`：**关掉重开**或 Revert；对 **J1303** Update Footprint 亦可（板实例已手同步 NPTH）。
2. 3D 仍只看 **MH5_3D**；勿把 Würth STEP 当板级铜载体。
3. 封装查看器：尖端应见 Ø5.3 盘 + 中心 Ø3 孔。
