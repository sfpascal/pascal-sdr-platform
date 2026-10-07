# 2026-10-07 会话 6：PS8 待办收尾（PSHOLD、MIO 外围、PL 验证工程、功耗复核）

目标：逐项处理 [`2026-10-07-4-ps8-config.md`](2026-10-07-4-ps8-config.md) 的 6 条待办。

## 待办处理结果

| # | 待办 | 结果 |
|---|---|---|
| 1 | 原理图 MIO 下拉 4.7 kΩ | 已整理为 `ps-mio-plan` **§6.1 MIO 外围无源元件清单**（每个 MIO 的上下拉 / 串阻 / ESD / NC）；06 页原理图本身仍为空页 |
| 2 | ROM 是否驱动 `bus_pow` | 只能首板验证，DNP 10 kΩ 上拉退路保留 |
| 3 | STM6601 `INT` / `PSHOLD` 电平 | **两根都不需要转换**：`PSHOLD` VIH ≥ 1.05 V（固定门限），MIO22 直驱；`INT` 开漏，10 kΩ 上拉到 1.8 V。**原 1.8→3.3 V 转换器取消** |
| 4 | DQMAP | PCB 布线后回填 |
| 5 | PL 工程 | `firmware/hdl/pl/` 完成：PS8 + 164 个 PL IO + GEM3 EMIO → `gmii_to_rgmii` + `jesd204_phy` ×4 @ 9.8304 G；布线后 **DRC 0、WNS +0.520 ns、WHS +0.016 ns、0 条严重警告** |
| 6 | XPE 功耗 | 用 Vivado `report_power`（routed，50 °C）代替：片上 **4.15 W 典型 / 4.78 W 最坏工艺**（不含 PL 数据通路） |

## 决策与约束

- **`TPS82085` #5 锁定给 PSINTFP + DDR**：最坏工艺 1.97 A < 2.7 A 门限，不换第二颗 `MPM3860`。
- 预算上调（稳压器不变）：`VCCINT_VCU` 0.10 → 0.30 A（Vivado 最坏 0.237 A，纯漏电）；`MGTAVTT` 0.40 → 0.45 A（0.378 A）；`VCC_PSPLL` 0.06 → 0.10 A（0.069 A，**LDO 额定 ≥ 150 mA**）；VCCINT_IO + BRAM 0.25 → 0.30 A（上电电流）。SW1 50 % → 52 %，MPSoC 合计 ≈ 7.8 W。
- VCCINT 保持 3.0 A：验证工程只有约 400 LUT，完整 HDL 后复跑。
- Vivado 热模型为 10"×10" 12–15 层板，对手持板偏乐观，结温另算。
- PL 时钟：批处理不跑 PS 时钟求解，PL1 手写 IOPLL / 4 = 375 MHz（`gmii_to_rgmii` 的 IDELAYCTRL 需要）；XDC 里重定义 `clk_pl_1` = 2.667 ns，MDIO 跨时钟 `set_max_delay -datapath_only 10`。

## 文件

- 新增：`firmware/hdl/pl/`（`bd_pl.tcl`、`gen_top.py`、`build_pl.tcl`、生成的 `pascal_top.v` / `pascal_gth_timing.xdc`、`README.md`）；`docs/specs/pl-build-power-2026-10-07.md`。
- 修改：
  - `ps-mio-plan-2026-10-07.md`（§6.1 无源清单、MIO22 / 23 行、Gate 表）
  - `power-budget-2026-09-25.md`（§0 #10、§1.3、§3.1、§7、§9 #1）
  - `unlocked-items-audit-2026-10-07.md`（P0 #1 / #3、PSHOLD 转换取消、PSPLL LDO 额定、闭合顺序）
  - PSHOLD 转换取消同步：`pwr-stm6601-tps25947`、`handheld-terminal-min-system`、`current-bom-min-system-map`、`kicad-library-readiness`、`schematic-readiness-2026-10-01`、`power-architecture`
  - `CATALOG.md`、`specs/README.md`
- 构建产物在 `D:/pascal-build/pl`（不入库）。

## 未决 / 下一步

1. **上电 / 掉电时序文档**（审计 P0 唯一剩项），顺带锁 `PS_POR_B` 监控器。
2. `VCC_PSPLL` 1.2 V LDO 选型（≥ 150 mA、低噪）。
3. 完整 PL HDL（JESD204B + DMA + DSP）后用同一脚本复跑功耗，收紧 VCCINT。
4. 手持板热模型（外壳 + 风扇风道）。
5. 原理图 06 页按 §6.1 实际放件。
