# 2026-10-11 板上不印位号

- 日期：2026-10-11
- 会话：实际 PCB 不显示器件丝印，只要定位标记和视觉定位标记，位号另出对照图
- 目标：丝印去掉全部位号，保留封装上的极性 / 1 脚 / 外形和基准点，并把位号做成正反面对照图。

## 决定

- 1123 个封装的位号属性改为不显示。位号原来都在 `F.SilkS` / `B.SilkS`；值本来就在 Fab 层。
- 丝印图形不动。去掉位号后，顶层丝印导出没有文字。测试点和安装孔本来就没有丝印外形，板上只剩焊盘或孔。
- 对照图用 Fab 层（含位号和外形），不含值、不含焊盘号。背面图按看背面的方向做了镜像。DNP 器件打叉。
- `floorplan_pcb.py` 以后重写板时同样隐藏位号。现有板用 `silk_map.py` 处理，没有重排器件。

## 核对

- 顶层对照图 470 个文字，与正面器件数一致。背面 659 个文字（背面器件 653，多出的是 Fab 层上另有的标记文字）。
- DRC：0 错误，警告从 475 降到 84（丝印压丝印 39、丝印压铜 11、丝印离边 2、GPPO padstack 32）。未连接仍 499。
- 未改原理图。电源树、时钟树无需改。

## 文件

- `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`
- `hardware/kicad/pascal-sdr-min/assembly/refdes-top.pdf`
- `hardware/kicad/pascal-sdr-min/assembly/refdes-bottom.pdf`
- `hardware/kicad/tools/silk_map.py`、`floorplan_pcb.py`
- `docs/specs/minimum-system-hardware-framework.md` §11 丝印一行
- `docs/specs/board-outline-floorplan-2026-10-10.md` 的 DRC 警告一行

## 待办

- 未提交。剩下的丝印重叠是定位标记彼此或压到焊盘，留到出图前再挪。
