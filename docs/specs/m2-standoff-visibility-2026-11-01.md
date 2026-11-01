# M.2 STANDOFF 焊盘可见性 — 2026-11-01

## 结论（为何“看不见”）

`a01f0ce` 起库封装 **已经有** SMT 螺柱焊盘，**不是**漏加 / 尺寸为 0 / 删掉：

| 项 | 值 |
|---|---|
| 焊盘名 | **`STANDOFF`** |
| 位置 | 封装坐标 **(0, +28.25)** = 2230 模组螺钉端（相对插槽原点约 **+28 mm**） |
| 尺寸/层 | SMT 圆盘 **Ø5.8**，库内 `F.Cu`/`F.Mask`/`F.Paste`（无 PTH） |
| 主板 J1303 | 在 **B.Cu**；实例焊盘已翻到 **`B.Cu`/`B.Mask`/`B.Paste`**，接 **GND** |
| layout4 | **空板**，尚无 J1303，故板上当然看不到 |

常见误判：Footprint Editor / Pcbnew 只放大插槽本体（y≈−6…+3）时，模组尖端的 `STANDOFF` 在视口外；Fab 上原有细圆也容易不当成铜盘。

## 本次修复

- 在 **(0,28.25)** 加粗 **F.SilkS** 圆+十字 + 文字 `STANDOFF` / `9774025243R SMT D5.8 no-PTH`
- 插槽旁丝印：`SMT STANDOFF pad -> +Y 28.25 (module tip)`
- **Dwgs.User** 虚线从插槽指到螺柱位
- `descr` 标明 VISIBLE / 坐标；生成器 `gen_pascal_lib.py` 已同步

## 如何查看

1. **库**：打开 `pascal:TE_M.2_1-2199230-x_M-Key_Socket_H4.2mm` → **Zoom to Fit** → 看 **+Y 模组尖端** 铜盘 + 丝印 `STANDOFF`；Pads 列表应有 `STANDOFF`。
2. **layout4**：先 *Update PCB from Schematic* 放入 J1303，或手摆该封装；座在正面则看 **F.Cu**，若翻到背面则看 **B.Cu**。
3. **旧主板 J1303**：选中 → *Update Footprint from Library*（或 Revert/重开后再 Update）以刷新丝印标注；铜盘 `a01f0ce` 已在。

勿再找通孔 MH5；背面应保持无孔以便布线。

## 库与 3D（t96u）

已入库 STEP/独立封装/符号，并挂到 TE_M.2 第二 model。见 `docs/specs/m2-standoff-lib-3d-2026-11-01.md`。
