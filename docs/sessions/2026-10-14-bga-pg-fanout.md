# 2026-10-14 BGA 电源/地扇出与 KiCad 10 断言

- 日期：2026-10-14
- 标题：三颗 BGA 电源地球盘中孔扇出；修复 GetWidth 断言
- 目标：受控落下 L1–L2 微孔 + L2–L9 埋孔（及有背面去耦时的 L9–L10），不布信号铜

## 决定和约束

- 只扇出 GND/电源球；信号球不动。
- 孔规：激光 0.125/0.275，埋孔 0.15/0.30；叠孔按 handbook。
- KiCad 10 必须 `SetWidth(layer, size)` / `GetFrontWidth()`；无层参数的 `GetWidth()` 会弹 wx assert（`pcb_track.cpp:387`），不代表板文件损坏。

## 文件创建或修改

- `hardware/kicad/tools/fanout_bga_pg.py`（新；含 `--repair`）
- `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`：1152 过孔并已按层重写线宽
- 电源树/时钟树 HTML：未改电气，无需改

## 验证

- U0501 GND141+PWR113；U0701 58+54；U0901 84+24
- 新增：uvia L1–L2 ×474、buried L2–L9 ×474、uvia L9–L10 ×204
- LoadBoard + `GetFrontWidth` 扫描 1152 孔正常

## 未决 / 下一步

1. 在 KiCad 中重开 PCB 确认无 assert；跑 DRC/铺铜。
2. 信号 escape 仍禁止；继续 F05/F06 证据项与机械项。

## 补充（同日）

- 位号对照图已重出：`assembly/refdes-top.pdf`、`assembly/refdes-bottom.pdf`（hidden 0；fab overlap 5）。
