# 2026-10-15 全局元件重叠/干涉清理

**目标：** 全局检查 PCB 元件干涉与重叠（用户举例 R0301/C0448、C0219/U0603），清掉真实焊盘干涉并拉开 courtyard 冲突软件。

## 决策与约束

- 只挪 SOFT（C/R/D/FB/TP）及少量非保护小 IC（U08xx 等）；BGA/连接器/MH/J0601/R0110 等 PROTECTED 不碰。
- `R0110` 锁定 Kelvin 位 `(114, 180) F`，不得再压到 `U0102`。
- 判定分两层：
  - **焊盘 bbox 重叠** = 真实铜皮干涉，必须清零。
  - **courtyard 0.15 mm 间隙** = 布局密度指标；电源大电容阵列等允许贴靠，板面已满时无法再全部拉开。
- RF 岛 `y < 130.5` 的软件不迁出 RF 区。

## 结果

| 指标 | 初值（本轮开始） | 终值 |
|---|---|---|
| courtyard 对（gap 0.15） | 784 | ~209（残余多为大电容/电源簇贴靠 + hard_hard） |
| 焊盘 bbox 重叠 | 14 | **0** |
| R0301/C0448 | 重叠 | **clear**（已分面） |
| C0219/U0603 | 重叠 | **clear** |
| R0110/U0102 | 曾冲突 | **clear**，R0110@`(114,180)F` |

残余 courtyard `hard_hard` 示例（未强挪锚点）：`U0101/U0102`、`J0102/U0102`、`U0701/U0502`、电感簇 `L0203/L0204`、`MH5` 附近等——属锚点邻接或机械孔，后续按网络/机械规则个案处理。

`mh` 残余 3：`D0401/MH5`、`MH5/U0606`、`J1102/MH4`。

## 变更文件

- `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb` — 多轮重排 + 区填充
- `hardware/kicad/tools/fix_courtyard_overlaps.py` — 全局 courtyard 软件重排（含 R0110 锁定）
- `hardware/kicad/tools/fix_courtyard_pass2.py` — 空间哈希第二轮
- `hardware/kicad/tools/fix_courtyard_park.py` — 停车带尝试
- `hardware/kicad/tools/fix_pad_overlaps.py` — 焊盘干涉清理
- `hardware/kicad/tools/sync_pcb_from_schematic.py` — PLACEMENTS 与板面同步（~181 条）
- `hardware/kicad/pascal-sdr-min/assembly/refdes-top.pdf` / `refdes-bottom.pdf` — 已重出
- 审计产物：`D:/pascal-build/pcb/courtyard_overlaps.json`、`courtyard_pass2.json`、`pad_overlaps.json`、`final_overlap_audit.json`

## 文档同步

- 未改原理图；电源树/时钟树 HTML 与相关 specs **已查无需改**。
- 位号对照图已重出。

## 开放问题 / 下一步

1. 残余 courtyard 贴靠是否接受为电源去耦阵列密度，或需扩大板内空隙再压一轮。
2. `MH4/MH5` 与邻件、以及 `hard_hard` 锚点邻接是否单独开机械/PDN 任务。
3. 信号铜皮 / placement freeze 仍为 NO-GO；可选再跑 DRC 看挪件后遗留。
