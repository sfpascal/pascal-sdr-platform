# 2026-10-11 两个调试口挪到右缘

目标：按右上角评估，把 `J0501`、`J0104` 竖排到 TX2 右侧。

## 决定

用户确认占用射频岛这一角。只这二颗例外，其余非射频页器件仍不进 y < 30。

| 位号 | 锚点 | 旋转 | 占位 |
|---|---|---|---|
| J0501 | (78.865, 12.695) | 90° | 背面夹子 (76.03, 6.90)–(81.70, 18.49) |
| J0104 | (79.655, 22.535) | 90° | (77.61, 18.99)–(81.70, 26.08) |

焊盘离右板边 1.62 mm / 0.83 mm。这两张网都还没有铜皮走线。与其余 1121 个封装的坐标、朝向、所在层相比，只动了这两颗。

## 文件

- `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`
- `hardware/kicad/tools/floorplan_pcb.py`：`skeleton()` 改为定点；TC2050 的正反面 courtyard 在 90° 也一起占位
- `docs/specs/board-outline-floorplan-2026-10-10.md`
- `assembly/refdes-top.pdf`、`assembly/refdes-bottom.pdf`

`.kicad_pro` 未改。原理图未改。电源树、时钟树已查无需改。位号对照图已重出。
