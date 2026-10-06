# 2026-10-01（2）：核电 OTP 否决 + XAZU4EV 引脚文件 + KiCad 工程骨架

**会话**：接「原理图开工就绪度」同一对话，用户说「可以继续」。
**目标**：闭合就绪度 P0 的 1.3（`LP87524-Q1` 订货变体），拿到 XAZU4EV 引脚文件，建 KiCad 工程。

## 结论与决策

1. **`LP87524-Q1` 撤。** 下载并查完全部公开 TRM（T / B·J·P / 241J / 241S / 241U；241M 无公开 TRM），**没有一颗四路默认电压能满足 ZU+ 0.85 V 核电**（多为 TI 雷达配套的 1.0 / 1.2 / 1.8 / 3.3 V；241S 是 0.9 V，超出 DS925 VCCINT 0.876 V 上限）。OTP 决定上电默认值，上电前没有主控能写 I²C。
2. **用户选定照 TE0820 抄核电**：`VCCINT` = `MPM3860GQW-Z`（6 A 模块，内置电感，2.75–7 V 输入，VFB 0.6 V，分压 10.0 k / 24.0 k → 0.85 V；**非 AEC-Q100**，用户已接受）；`VCC_PSINTFP`+`_DDR`、`VCC_PSINTLP`、`VCCINT_IO`+`VCCBRAM` 各一颗 `TPS82085`（10 k / 160 k → 0.85 V）。`TPS82085` 总数 4 → 7。
3. **预算影响**：SW1（5V_DIG）9.65 → 9.99 W，2.00 A，占 50 %；数字域 17.3 W；整机 32.8 W 稳态 / 39.4 W NVMe 峰值（15 V 档余 12 %）；9 V 档 26.0 W，只余 4 %，NVMe 宜限速。
4. **引脚文件**：AMD 不发 XA 版 `xazu4evsfvc784pkg.txt`（404）。用商用版 `xczu4evsfvc784pkg.txt`（Rev 1.1），并在 D: 用 Vivado 2025.2 批处理导出 `xazu4ev-sfvc784` 的 784 脚，**逐脚一致**。本板 Vivado 器件名 `xazu4ev-sfvc784-1Q-q`。
5. **KiCad**：`hardware/kicad/pascal-sdr-min/` 建 KiCad 10 层次骨架（根 = 00 封面 + 01–14 子图，按就绪度 §5 分页，文件名 ASCII）。`kicad-cli sch erc` 0 违规，PDF 导出 15 页正常。子图只有占位文字。
6. **封装约束**：KiCad 自带库没有 SFVC784，必须按 UG1075 封装图建，不借用其它 784 球封装（`hdi_bga_fanout` 门）。

## 改动文件

新建：
- `docs/specs/mpsoc-core-power-2026-10-01.md`：否决证据表、新映射与分压、预算对比、时序接口
- `docs/datasheet/LP87524-Q1/` 五份 TRM；`docs/datasheet/MPM3860/MPM3860.pdf`；`docs/datasheet/MPSOC/xczu4evsfvc784pkg.txt`
- `hardware/kicad/lib/src/xazu4ev-sfvc784-vivado2025.2-pins.csv`
- `hardware/kicad/pascal-sdr-min/`：`.kicad_pro`、根 `.kicad_sch`、14 张子图、空 `sym-lib-table` / `fp-lib-table`

修改：
- `power-budget-2026-09-25.md`：§0 #5、§2 效率、§3.1 SW1、§3.5、§6 三档、§7 器件表、§9 XPE 项
- `schematic-readiness-2026-10-01.md`：1.3 闭合、引脚文件已到、电源器件 20 颗、02 页、门禁、闭合顺序
- 加更正框：`power-architecture-2026-09-22.md`、`mpsoc-te0820-tps82085-2026-09-24.md`、`tps65400-mpsoc-feasibility-2026-09-24.md`
- 现行值同步：`handheld-terminal-min-system.md`（速查表 + §13 已决表）、`current-bom-min-system-map.md`、`minimum-system-hardware-framework.md`、`sensor-selection-2026-09-23.md` / `imu-selection-2026-09-23.md`（I²C 0x60 段空出）
- 目录：`docs/specs/README.md`、`docs/CATALOG.md`、`docs/datasheet/README.md`、`hardware/kicad/README.md`

D: 构建树（不入库）：`D:\pascal-build\pinout\`（`dump.tcl` 导脚脚本）、`D:\pascal-build\kicad-check\`（ERC 报告、PDF）。

历史评审页（`design-review-2026-09-25`、`bom-audit-2026-09-23`、`schematic-readiness-2026-09-24`）里的 `LP87524` 保留原样，作为当时记录。

## 未决 / 下一步

1. **XPE**（`xazu4ev-sfvc784-1Q-q`，4 GTH @ 9.83 G、LPDDR4 ×32 @ 2400、APU 4×1.2 GHz）：复核 VCCINT 3.0 A、PSINTFP 2.5 A；PSINTFP > 2.7 A 则 #5 改第二颗 `MPM3860`。
2. **上电时序文档**（就绪度 1.2）：20 颗电源器件的 EN / PG 链、`PS_POR_B` 监控器选型、`MPM3860` SS 电容。
3. **Vivado I/O 规划**（1.1，工程放 D:）：MIO 分配、各 HP/HD bank VCCO、GTH 224 lane 映射、PS-GTR 参考钟。
4. **XAZU4EV 符号**：由 CSV 按 bank 生成多单元符号；**SFVC784 封装**按 UG1075。
5. `MPM3860` 实际效率曲线复核（预算里 0.83 为估值）。
