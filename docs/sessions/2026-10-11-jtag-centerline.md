# 2026-10-11 两个调试口中线对齐

目标：`J0501` 与 `J0104` 的竖向中线重合。

## 决定

原先两颗右沿都在 x = 81.70，中线相差 0.79 mm。`J0501` 背面夹子更宽，右沿已经贴着 0.30 mm 板边余量，不能再往右。把 `J0104` 锚点 x 从 79.655 收到 78.865，与 `J0501` 相同。y 仍是 22.535。

`J0104` courtyard 变为 (76.82, 18.99)–(80.91, 26.08)，落在夹子的 x 范围里面。焊盘离右板边 1.62 mm。与相邻 courtyard 不相交。

## 文件

- `pascal-sdr-min.kicad_pcb`：只动了 `J0104`
- `hardware/kicad/tools/floorplan_pcb.py`
- `docs/specs/board-outline-floorplan-2026-10-10.md`
- `assembly/refdes-top.pdf`、`assembly/refdes-bottom.pdf`

`.kicad_pro` 未改。原理图未改。电源树、时钟树已查无需改。位号对照图已重出。
