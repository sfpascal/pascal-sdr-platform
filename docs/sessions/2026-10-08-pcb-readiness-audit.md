# 2026-10-08 PCB 布线就绪度审计

- **会话**：重新检查全部硬件设计是否完备、能否开始 PCB 布线
- **目标**：给出可否布线的结论与差距清单

## 结论与依据

- **不能开始布线（BLOCKED）**。
- 14 页子原理图全部为空（元件 0、连线 0）；仓库中没有 `.kicad_pcb`；`enclosure/` 为空，壳体射频口坐标与板框未定。
- 设计输入已基本闭合：选型、PS / PL 引脚、上电时序与 POR、叠层与 netclass、布线规则文档。
- 符号：KiCad 官方库 + 自建 25 个覆盖大部分，约 8 个 IC 需自建（`TPS2552`、`NXS0506`、`TPS22918`、`TPS3808G01`、`TPS72012`、`TPS709xx` 等）。封装首版齐（只缺 C2 预留 `TUSB1044`）。
- `sourcing-lock.csv`：32 行，31 `USER_REVIEW`、1 `BLOCKED`（`AD9545BCPZ` 缺货），引脚核验 1 / 32，主芯片未写入。
- 发现文档不一致 4 处：技能基线射频座型号过时、GTH 表页号、TE0820 CPLD 描述、原理图页数。只记入审计文档，未改技能文件。

## 修改文件

- 新建 `docs/specs/pcb-readiness-audit-2026-10-08.md`。
- `docs/specs/unlocked-items-audit-2026-10-07.md`：`PS_POR_B` 行与监管 MCU 行更新。
- `docs/specs/README.md`、`docs/CATALOG.md`：新增审计条目，`supervisor-mcu` 状态改为已锁。

## 待办

- 用户：壳体射频口坐标 / 板框、主射频天线频段。
- 补符号 → Vivado 复跑 PL 引脚工程 → 画原理图 01–14 → ERC 与电路审查 → 建 PCB。
- 可并行：MPSoC + LPDDR4 + 9009 扇出与面积试排。

## 续：Vivado 复跑（10-08）

- 风扇移出 bank 44、补 bank 46 后复跑 `build_pl.tcl`：DRC 0、WNS +0.520 ns、WHS +0.012 ns、SSN Passed，功耗 4.142 / 4.773 W。已写入 `pl-build-power` 与 `pcb-readiness-audit`。

## 续：风扇接口（10-08）

- 用户确认台达 4pin 1.27 mm。锁定为 PicoBlade **1.25 mm**（市面称 1.27 mm），板端 `Molex 53261-0471`（C696092，SMT 卧贴）；脚序 GND / FAN_5V / TACH / PWM。取消 Ø1 mm 测试点。供电仍 5 V；若风扇为 12 V 须另开轨。风扇本体型号未定。

- 用户补充风扇规格：50×50×3 mm 涡轮扇 + CNC 铝散热器，5 V / 0.5 A，8 万小时，出风口 50 mm。用户指示原理图 / PCB 只考虑接口，风扇本体归结构。`power-budget` 风扇改 2.5 W：SW1 57 %，整机 33.9 / 40.5 W，9 V 档满速超合约约 0.1 W，由 MCU 限 PWM。
