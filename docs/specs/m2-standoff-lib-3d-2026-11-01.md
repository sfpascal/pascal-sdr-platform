# Würth 9774025243R 入库 + M.2 3D 螺柱 — 2026-11-01

## 回答：M.2 封装 3D 能否带螺柱？

**可以（Yes）。** KiCad 封装可挂多个 `(model …)`。已在 `TE_M.2_1-2199230-x_M-Key_Socket_H4.2mm` 上于焊盘 **STANDOFF (0, +28.25)** 增加第二模型，3D 视图可见支柱。

## 路径

| 项 | 路径 |
|---|---|
| 3D STEP | `hardware/kicad/lib/pascal.3dshapes/Wuerth_WA-SMSI_9774025243R.step` |
| 独立封装 | `hardware/kicad/lib/pascal.pretty/Wuerth_WA-SMSI_9774025243R.kicad_mod` |
| 符号 | `pascal:Wuerth_WA-SMSI_9774025243R` in `hardware/kicad/lib/pascal.kicad_sym` |
| 嵌入 M.2 | 同上 TE 封装第二 model，offset `(0, 28.25, 0)` |
| 手册 | `docs/datasheet/9774025243R/wurth-9774025243R.pdf`（已有） |
| MH5 | Value=`9774025243R`，Footprint=`pascal:Wuerth_WA-SMSI_9774025243R`，`on_board no`（铜仍只在 J1303 STANDOFF） |

## 来源

- Würth 官网 STP 有挑战页/403；改用 **KiCad packages3D** 同料号模型 `Mounting_Wuerth_WA-SMSI-M2_H2.5mm_9774025243.step`（对应 9774025243 / 9774025243R）。
- LCSC **C22431115**。
- 独立封装为 Pascal **无 NPTH** 版（D5.8 单面圆盘）；KiCad 官方封装含 Ø3 NPTH，本板不用。

## 3D 注意

STEP 含手册 NPTH 凸台几何，无孔板上 3D 会有约 **1.4 mm** 穿板虚影，仅外观；PCB **无孔、无背面焊盘**。

## 查看

Footprint Editor 打开 TE_M.2 → 3D → 模组尖端应有钢柱；或打开独立 `Wuerth_WA-SMSI_9774025243R`。Pcbnew 对 J1303 **Update Footprint from Library** 后刷新 3D。
