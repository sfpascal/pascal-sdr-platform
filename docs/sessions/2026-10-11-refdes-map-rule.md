# 2026-10-11 位号对照图改为必更新

- 日期：2026-10-11
- 会话：后续原理图或 PCB 变动都要求更新位号对照图
- 目标：把「位号对照图随原理图 / PCB 变动重出」写成以后每次会话都要执行的规则，并收成一条命令。

## 决定

- 改了位号、器件有无、所在层或坐标，收尾前必须重出 `assembly/refdes-top.pdf` 与 `assembly/refdes-bottom.pdf`。
- 原理图已改但 PCB 还是旧的时，先同步 PCB，再出图。
- 纯文档、位号和坐标都没变，不用重出。会话记录里写已重出，或写明未重出的原因。
- 命令：在 `hardware/kicad/tools` 用 KiCad 10 的 python 运行 `silk_map.py`。位号已隐藏时不改写 PCB；有新位号显示在丝印上时先隐藏再出图。

## 文件

- `.cursor/rules/refdes-map.mdc`（每次会话都生效）
- `.cursor/rules/schematic-doc-sync.mdc`、`.cursor/rules/pcb-design.mdc` 各加了一条指向
- `hardware/kicad/tools/silk_map.py` 增加导出
- `docs/specs/minimum-system-hardware-framework.md` 丝印一行

## 核对

- 跑了一次 `silk_map.py`：隐藏 0（位号本来就关着），两张 PDF 已按同一参数重出。PCB 未改写。
- 未改原理图。电源树、时钟树无需改。
