# 2026-10-11 位号对照图叠加 AMOLED

目标：把不弯折方案里的 AMOLED 模组用红色画到正面位号对照图上。

## 决定

- 只叠在 `assembly/refdes-top.pdf`。玻璃 x 29.80–52.20、y 0.00–51.32；直排线 x 35.90–46.10、y 51.32–77.17；座子 courtyard x 34.75–47.25、y 77.17–82.21。红字 `AMOLED / HD191001C33`。
- 背面对照图不画模组。板上 J1201 仍在 (63.16, 92.8)，红框是结构目标，不是已移动的封装。
- `silk_map.py` 导出正面图之后调用 `amoled_overlay.py`，以后重出对照图会带上这层红框。

## 文件

- `hardware/kicad/tools/amoled_overlay.py`（新）
- `hardware/kicad/tools/silk_map.py`
- `hardware/kicad/pascal-sdr-min/assembly/refdes-top.pdf`、`refdes-bottom.pdf`（背面只是随重出刷新）

原理图未改。电源树、时钟树无需改。位号对照图已重出。PCB 位号和坐标未改。
