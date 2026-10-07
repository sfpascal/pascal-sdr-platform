# 2026-10-08 · TE0820 CPLD 用途与外部 MCU 评估

**目标**：查清 TE0820-05 上 CPLD 的作用，并评估本板是否需要外部 MCU 来管上电时序、`PS_POR_B` 和 PD 功率判断。

## 结论与决定

- **检查未提交文件**：工作区干净。被忽略的 2075 个文件都是故意不进库的，包括第三方 imports、Hirose STEP、一博截页和缓存。
- **TE0820 的 CPLD**：只有一颗 Lattice `LCMXO2-256HC`（U21），没有其他 FPGA。
  - 作用：JTAG 3.3 V↔1.8 V 转接与切换（`JTAGEN`）；启动模式生成（拨码或 I²C 0x20）；改模式后经 T2 拉 `PS_POR_B` 复位；`PG_ALL` 转发为 `PGOOD`；状态灯；I²C 转 GPIO。
  - 官方明确说明它**不管上电时序**。因此 `te0820-xazu4ev-lpddr4-reference` 中"CPLD 上电状态机"的说法不准确，但"不需要 CPLD"的结论不变。
- **外部 MCU**：建议**不加**，待用户确认。
  - 上电时序：维持 EN / PG 硬连线链。
  - `PS_POR_B`：用单路监控器测 1.1 V（PS 侧最后一级），带延时和 MR。
  - PD 判档：由 FSBL 通过 I²C 读合约。C1 挂 I2C0、C2 挂 I2C1，两颗 PD 的 `VIN_3V3` 接 3.3V_ALWAYS。
- **新风险**：判档前自动上电的负载约 26 W，18 W 充电器会陷入重启循环。对策是 3V3_SSD 和 OCXO 的 EN 改为 GPIO 门控、默认关。

- 用户追问"加 MCU 是否提高灵活性"：结论是能提高，体现在 SYS 上电前判档、关机态行为、故障记录、看门狗、启动模式救砖、独立热保护。代价是常电功耗、第二套固件，以及固件 bug 可能导致无法上电。若要加，建议做"监管者"：硬件 EN / PG 链保留，MCU 只管总开关、PD I²C、`PS_POR_B`（与监控器线与）、`PS_MODE`、风扇。已补入评估文档 §5a。

- **用户确认增加 MCU 作为监管者**，要求尽可能小、优先 WLCSP。
  - 推荐 `STM32G071EBY6TR`（WLCSP-25，2.30 × 2.48 mm，1.7–3.6 V，2 路硬件 I²C，22 GPIO，LCSC C529344），配 `TPS70918DBVR` 1.8 V 常电 LDO（LCSC C779346）。
  - 落选：`MSPM0C1104`（I/O 太少）、`STM32C0`（最低 2.0 V）、`STM32G031` WLCSP18（I/O 不足）、`STM32L031`（1 路 I²C）。
  - MCU 跑 1.8 V，原因是要直接接 `PS_POR_B` / `PS_MODE` / PS I2C0。总开关 EN 节点最高 2.43 V，接 FT 脚开漏。
  - C1 口 PD 走硬件 I2C2，C2 口 PD 走软件 I²C（两颗地址同为 0x21）。MCU 作为从机挂在 PS I2C0 上。
  - MCU 空片时所有输出高阻，行为等同无 MCU 方案。
  - 待用户定：是否用 MCU 取代 `CVS-04TB` 拨码。

- **用户确认 MCU 取代拨码**。`PS_MODE` 默认电阻固定为 QSPI32（MODE1 上拉，其余下拉）。插电时按住电源键超过 5 s 进 SD1-LS，超过 10 s 进 USB0；JTAG 由 PS 命令选择。MCU 只在 `PS_PG` 为高时把 MODE 驱动为高，以防倒灌。
- **替代型号评估**：
  - `STM32F411CEY6TR`（库存 C1-0093 有 10 片）：可替代但有条件。内部复位只保证 1.8–3.6 V，POR 上升门限最高 1.80 V，而 1.8 V LDO 最低 1.764 V，因此需 `PDR_ON` 接地并加外部监控器。另外需要 VCAP 电容，面积是 G071 的 1.7 倍、内圈球 25 个。适合用库存料打样。
  - `STM32L496VGY6TR`：不建议。面积 3.4 倍、100 球，库存与 LCSC 都没有。
  - 首选仍是 `STM32G071EBY6TR`。

## 修改文件

- 新增 `docs/specs/external-mcu-eval-2026-10-08.md`、`docs/specs/supervisor-mcu-2026-10-08.md`。
- `unlocked-items-audit-2026-10-07.md`：新增监管 MCU 行。
- `.pcba-workflow/sourcing-lock.csv`：新增 U0110（MCU）、U0111（LDO），状态 `USER_REVIEW`。
- 取消拨码的同步修改：`boot-mode-bank503`（§0 / §2 重写）、`handheld-terminal-min-system`（§3 表、§4.4、bring-up、可做性表）、`ps-mio-plan`、`current-bom-min-system-map`、`kicad-library-readiness`、`passive-cap-policy`、`docs/specs/README.md`。
- `docs/specs/README.md`、`docs/CATALOG.md`：索引与会话条目。

## 待办

- 用户确认"不加 MCU"及 §4 的硬件改动后，修改 `power-sequence`、`ps-mio-plan`、`tps25730-strap-eval`。
- `PS_POR_B` 监控器型号（候选 `TPS3808G01` 一类）待用户确认并查库存。

- **10-08 用户确认锁定 `STM32G071EBY6TR`**（不用库存 F411 打样）。已同步：`supervisor-mcu` 状态行与 §7 表头、`unlocked-items-audit` 01 行、`sourcing-lock.csv` U0110 备注（状态仍为 `USER_REVIEW`，因封装/引脚/CAD 未核验）。

## 续：MCU 收尾五项（10-08 01:20）

- WLCSP-25 引脚核验：KiCad 10 库符号 / 封装与球位表一致。修正 3 处：PC15 只能弱灌电流、不能拉电流，与 PA0 互换（`PWR_KEY` 改到 PC15，`MCU_LED` 改到 PA0 开漏）；`PS_POR_B` 改为 MCU 驱动 `TPS3808` 的 MR；`PS_PG` 改为检测 1.8V_DIG。
- `PS_POR_B` 监控器锁 `TPS3808G01DBVR`（C19653）：测 1.1 V，140 kΩ / 100 kΩ 分压，门限 0.972 V，CT 悬空 20 ms，上拉改为 10 kΩ。
- `TPS70918DBVR`：JLC 357 片，10+ 约 1.04 美元。
- `Si2302CDS`：1.8 V 栅驱用于信号级负载够用，不换型。
- AN2606：G07x bootloader 走 I2C1 PB6/PB7（0x51），PS 可在线升级；应用地址定 0x30。
- PD `VIN_3V3` 接 3.3V_ALWAYS：手册允许。
- SSD / OCXO 门控：MIO27 / MIO28，4.7 kΩ 下拉，EN 门限已核；`MCU_INT` 接 MIO26。
- 风扇移到 MCU：`gen_io_plan.py` 删除 bank 44 风扇 3 脚，重新生成 `pascal_pl_pins.csv/.xdc` 与 `pascal_top.v`。顺带修正 `pascal_top.v` 此前未随 bank 46 更新的问题。Vivado 尚未重跑。
- 修改：`supervisor-mcu`、`power-sequence`、`ps-mio-plan`、`pl-bank-plan`、`connectors-fpc-b2b-fan`、`sourcing-lock.csv`（U0111 价格、新增 U0112）、`hardware/pinout/*`、`firmware/hdl/pl/pascal_top.v`。
