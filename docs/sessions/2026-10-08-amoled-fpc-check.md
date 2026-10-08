# 2026-10-08 AMOLED 排线座选型核查

- 日期：2026-10-08
- 会话：检查 AMOLED 排线接口是否已选型
- 目标：确认屏 FPC 座的型号、封装和接法依据是否完整

## 结论与决定

- 已选型：10-07 锁定 Hirose `FH26W-33S-0.3SHW(60)`，LCSC C424654，sourcing-lock 位号 J1201。与面板 `HD191001C33` 的 33P、0.3 mm 交错、0.2 mm 厚、10.2 mm 宽一致。
- KiCad 官方封装 `Connector_FFC-FPC:Hirose_FH26-33S-0.3SHW_2Rows-33Pins-1MP_P0.60mm_Horizontal` 和 STEP 都在。封装为 33 个焊盘两排交错加 2 个固定脚。
- 新发现：原定“触点面 / 翻盖方向以 QT17 Gerber 为准”不成立。QT17 顶层是 30P、0.5 mm 的 FPC 座，不是 33P 座。
- 已核：`FH26W` 下接触（手册 p8）；面板 FPC 折回背面后金手指朝外（`HD191001C33` p6）。主板在面板背后、FPC 折回直插时触点面匹配。

## 改动文件

- `docs/specs/connectors-fpc-b2b-fan-2026-10-07.md` §1：更正 QT17 依据，写入触点面核实结果和封装核对结果。
- `docs/specs/handheld-terminal-min-system.md` 器件表第 12 行：由“型号待定”改为已锁。

## 待办

- PCB 阶段放入官方 STEP 和面板外形，按面板 1 脚确定座子朝向（开口朝屏）。
- ~~若结构改为 FPC 不折回，需要换上接触座子~~：用户确认 FPC 折回，`FH26W` 下接触定稿。
