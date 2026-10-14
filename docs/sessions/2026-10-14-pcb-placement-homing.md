# 2026-10-14 布线前器件归位

- 日期：2026-10-14
- 标题：处理画 PCB 前的器件归位问题
- 目标：关闭 §5.4 列出的 VCXO/去耦/ULPI/体电容/射频岛侵入，为 BGA 电源地扇出让路

## 决定和约束

- Y0402（VCXO）与 U0401 同面无法同时满足 courtyard 间隙和 ≤10 mm 中心距（几何下限约 13.2 mm），故放到 U0401 **背面**，中心距约 7.07 mm。
- 为清出背面口袋，移动 U0213、U0802 及若干测试点/电容；不碰三颗 BGA、八个 GPPO 与已冻 GU1604。
- Y0401（OCXO）与 Y0402 同级封装；腾出 VCXO 口袋后板外岛区暂无第二块合法空位，本轮保持 OPEN。
- 新增 `place_pre_route.py` 做 courtyard 搜索与落板；坐标并入 `sync_pcb_from_schematic.py` 的 `PLACEMENTS`。

## 文件创建或修改

- `hardware/kicad/tools/place_pre_route.py`（新）
- `hardware/kicad/tools/sync_pcb_from_schematic.py`：扩展 `PLACEMENTS`
- `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`
- 位号对照图已重出：`assembly/refdes-top.pdf`、`assembly/refdes-bottom.pdf`
- 文档：`pcb-start-readiness-2026-10-12.md`、`pcb-remediation-plan-2026-10-12.md`、`pcb-layout-handbook-2026-10-11.md`
- 已检查最新电源树/时钟树 HTML：未改电源轨/时序/时钟分配，无需改 HTML

## 验证

- Y0402–U0401 ≈ 7.07 mm（背面）；C4901–U0402 ≈ 5.59 mm；C0569/C0570–L0203 ≈ 6.5/7.2 mm；R0730/R0738–U0501 ≈ 13.3/13.5 mm
- C4932–C4934、R0730–R0738、Y0404 均 y≥130.5（出射频岛）
- Y0401 仍 y≈124.2（岛内 OPEN）
- `silk_map.py`：hidden 0，仍可见丝印位号 0

## 未决 / 下一步

1. 单独重排 Y0401 出岛，避免再次占用 VCXO 口袋。
2. 补全局/局部 fiducial。
3. 开始三颗 BGA 电源/地受控扇出；仍不布普通/关键信号铜。
