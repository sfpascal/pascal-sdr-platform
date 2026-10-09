# 2026-10-10 AD9545 解锁 / 参考优先级 / no-OS 时钟覆盖层 / HDL 对齐 / 板框试排

**目标**：AD9545 用存货解除 BLOCKED；定 REFA / REFB 优先级；no-OS 按本板改 AD9528（并接入 AD9545）；验证 HDL 与固件对齐；按真实封装试排定板框坐标，尽量高集成。

## 决策与约束

- **AD9545**：用户手上有存量 → 首版客供，`sourcing-lock.csv` 由 `BLOCKED` 改 `USER_REVIEW`（数量 / 批次待登记）。
- **参考优先级**：有铷钟用铷钟，无铷钟用 GNSS PPS，自动可回切。
  - DPLL0 profile 0 = REFA 铷钟 10 MHz（差分 AC，R = 50），优先级 0，环宽 0.1 Hz。
  - profile 1 = REFB PPS（单端 DC 1V8，R = 1），优先级 16，环宽 0.05 Hz。
  - 0x2105[3:2] 保持默认（自动按优先级），优先级差 ≥ 8 即可回切（DS Table 59）；两路都丢 → OCXO holdover。
- **JESD**：profile `tx_bw200_ir245p76_rx_bw200_or245p76_orx_bw200_or245p76_dc245p76`；RX L=2 9.8304 Gb/s、TX L=4 和 ORx L=2 各 4.9152 Gb/s，全部走 QPLL0（-1 速度级 CPLL 跑不到 9.8304 Gb/s）。SYSREF = LMFC / 10 = 768 kHz。
- **AD9528**：VCXO 单端 CMOS 进 11 脚（`osc_in_diff_en = 0`、`cmos_neg_inp_en = 0`）；REFA = AD9545 30.72 MHz，`refb_en = 0`；输出 OUT0 DEV_CLK、OUT12 FMC_CLK、OUT5/6 SYSREF；SPI ≤ 10 MHz（电平转换器限速）。
- **EMIO**：沿用 ADI ZCU102 约定（GPIO = 78 + bit），本板新增 61 / 62 = AD9528 STATUS0 / STATUS1；PS SPI0 走 EMIO，SS0 = AD9528、SS1 = ADRV9009。
- **板框**：**100 × 98 mm**（射频边宽 100，深 98），上限 100 × 100。早前 98 × 98 的结论没算穿板件，作废。
- 板级规则按嘉立创 HDI 一阶下限写进 `.kicad_pro`；仅对 GPPO / Type-C / 侧按键三种厂家焊盘图在 `.kicad_dru` 开例外。
- ADI `no-OS` 子模块不改；本板改动全部在 `firmware/no-OS-pascal/` 覆盖层。

## 文件（均未提交）

- 固件 `firmware/no-OS-pascal/`（新）：`README.md`、`apply_overlay.py`（`--check` / `--revert`）、`CMakeLists.txt`、`pascal.conf`、`src/app/app_clocking.{c,h}`、`src/app/pascal_ad9545.{c,h}`、`src/app/app_transceiver.c`（RX / ORx 改 QPLL0）、`src/devices/adi_hal/parameters.h`。
- HDL：`firmware/hdl/pl/gen_top.py`（EMIO 固件位 + SPI0 映射）、`bd_pl.tcl`（SPI0 EMIO + SS1）、`pascal_top.v`（重新生成）、`README.md`。
- PCB：`hardware/kicad/tools/floorplan_pcb.py`（新）、`hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`（新）、`pascal-sdr-min.kicad_dru`（新）、`pascal-sdr-min.kicad_pro`（只改 `board` / `net_settings`）。
- 文档：
  - 新 `docs/specs/board-outline-floorplan-2026-10-10.md`（板框、固定件坐标、规则、DRC）。
  - `handheld-terminal-min-system.md`（AD9545 存货、优先级、板框 100 × 98、§13 三项关闭）。
  - `schematic-readiness-2026-10-09.md`、`pcb-readiness-audit-2026-10-08.md`、`rf-ssmp-edge-assignment-2026-09-25.md`、`pl-build-power-2026-10-07.md`（10-10 两次复跑）。
  - `clock-tree-2026-10-10.html`（由 `D:\pascal-build\gen_clock_html.py` 重新生成，`[待定]` 清零）。
  - `docs/specs/README.md`、`docs/CATALOG.md`、`firmware/README.md`、`hardware/kicad/README.md`、`.pcba-workflow/sourcing-lock.csv`。

## 验证

| 项 | 结果 |
|---|---|
| PL 复跑 1（GTH 按实际 JESD） | BUILD_DONE，WNS +0.520 ns；GTH 0.775 W，片上 4.028 / 4.644 W，Tj 79.7 °C |
| PL 复跑 2（EMIO / SPI0 对齐） | BUILD_DONE，DRC 0、关键告警 0，WNS +0.520 / WHS +0.010 ns；4.040 / 4.657 W |
| 板框搜索 | 100 × 100、100 × 98 全部放下；98 × 98 差 1 颗 |
| 试排 PCB | 1052 件全放下；正面占用 83.8 %、背面 49.5 %；异网焊盘重叠 0 |
| KiCad DRC | 错误 0（未连线 499 属未布线）；警告 455（丝印 423、GPPO padstack 32） |
| no-OS 覆盖层 | `apply_overlay.py --check` 通过；**未编译**（缺 ADI HDL 生成的 XSA） |

试排中修正的问题：穿板件（GPPO 背面地脚、Type-C 壳脚、FX23L 定位柱、QFN 散热过孔）原先只占本面，导致背面 π 匹配电阻压在 GPPO 地脚上；改为按真实焊盘外包占另一面。`pcbnew` 写板会重写 `.kicad_pro`（丢 / 改原理图字段），已改为写前备份、写后只合并 `board` / `net_settings`。

## 待办 / 开放问题

- no-OS 覆盖层需在有 ADI HDL XSA 后编译、上板验证；holdover 进入 / 退出门限实测后再定。
- PCB：BGA 扇出、LPDDR4 / JESD 等长、射频分腔墙、铺铜由人工细排；`--write` 会覆盖手工布局，细排开始后不再使用。
- 板框圆角、卡扣、壳体 SMA 转接坐标交 `enclosure/` 出 2D 草图后回填。
- 若细排后数字岛有余量，可再试 98 × 98。
- AD9545 存货数量 / 批次登记进锁料表。
