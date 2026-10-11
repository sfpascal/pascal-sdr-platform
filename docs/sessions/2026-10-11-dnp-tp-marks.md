# 2026-10-11 位号图上的 DNP 灰底和测试点蓝圆

位号对照图上看不出哪些是 DNP。出图副本把 DNP 本体框填成浅灰，测试点画成浅蓝色实心圆。

## 决定

- 只改两张 PDF。板上的丝印、字号、坐标和叉号线段都不动。
- 浅灰填在 Fab 本体框里，垫在框线、叉号和位号下面。矩形封装用本体矩形，线段画成的外形（巴伦、座子）用外轮廓，不按 courtyard 铺开。
- 测试点的圆直径等于 courtyard（半径 0.75 mm）。正面 15 颗，背面 58 颗。位号仍压在圆上。
- DNP 填色正面 29、背面 35，和板上 64 颗 DNP 一致。
- 原理图未改，电源树与时钟树已查无需改。位号和坐标未改，但这张图的画法改了，位号对照图已重出。

## 文件

- `hardware/kicad/tools/silk_map.py`（写出本体轮廓和测试点圆）
- `hardware/kicad/tools/amoled_overlay.py`（浅灰、浅蓝垫在笔画下面）
- `.cursor/rules/refdes-map.mdc`
- `assembly/refdes-top.pdf`、`assembly/refdes-bottom.pdf`
