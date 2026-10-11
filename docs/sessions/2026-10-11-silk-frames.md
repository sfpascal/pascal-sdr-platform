# 2026-10-11 位号图的框和叉号

目标：位号图上的器件框、图形和 DNP 叉号不再互相盖住，也不再盖住旁边的器件。

## 决定

- KiCad 自带的 DNP 叉按 courtyard 的对角来画，比 Fab 本体大一圈，会伸出八角形或连接器、压住位号和邻居。出图改为在本体框内画叉，位号让到框外或框内空档。
- 多笔画的符号（巴伦、射频座）位号改放在本体旁边。简单的阻容位号仍缩在框内，并离开框线。
- 只改出图副本。板上的字、框和丝印图形没有动。
- 原理图未改。电源树、时钟树已查，无需改。位号对照图已重出。

## 文件

- `hardware/kicad/tools/silk_map.py`
- `.cursor/rules/refdes-map.mdc`
- `hardware/kicad/pascal-sdr-min/assembly/refdes-top.pdf`
- `hardware/kicad/pascal-sdr-min/assembly/refdes-bottom.pdf`

## 未决

背面仍有 4 对电容位号贴在一起：`C0564`/`C0514`、`C0522`/`C0551`、`C0512`/`C0545`、`C0523`/`C0607`。
