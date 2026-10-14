# 2026-10-14 PCB 细排

- 日期：2026-10-14
- 标题：按审计建议细排
- 目标：时钟出射频岛、解开硬 courtyard、尽量收紧 OCXO/AD9528 去耦

## 决定和约束

- 不移动三颗 BGA、八 GPPO、Y0402、Type-C `J0102` 本体。
- 时钟页与 `U0305`/`L0305`/`FB030x` 必须 y≥130.5。
- `U0102` 用软清口袋离开 Type-C；`R0110` 重定位失败记 OPEN（异面，无 courtyard 硬碰）。
- AD9528 `C4927/29/32` 搜索被挤到 >40 mm 后已恢复原较好坐标。

## 文件创建或修改

- `hardware/kicad/tools/place_fine_tune.py`
- `pascal-sdr-min.kicad_pcb`、`sync_pcb_from_schematic.py` PLACEMENTS
- 位号对照图已重出
- `pcb-remediation-plan` §5.4 一行；电源树/时钟树 HTML 已查无需改

## 验证

- 时钟/电源页射频岛侵入：0
- Y0403×U0204、Y0601×U0211、U0102×J0102：同面 courtyard 无碰撞
- Y0401–U0402 ≈27.6 mm；C4920–34 仍约 14–27 mm（未全面收到脚边）

## 未决 / 下一步

1. 可选再收 AD9528 去耦与 Y0401。
2. `R0110` 与 U0102 邻近手调。
3. 铺铜 / DRC；仍不布信号铜冻结。
