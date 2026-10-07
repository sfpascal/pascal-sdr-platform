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

## 修改文件

- 新增 `docs/specs/external-mcu-eval-2026-10-08.md`。
- `docs/specs/README.md`、`docs/CATALOG.md`：索引与会话条目。

## 待办

- 用户确认"不加 MCU"及 §4 的硬件改动后，修改 `power-sequence`、`ps-mio-plan`、`tps25730-strap-eval`。
- `PS_POR_B` 监控器型号（候选 `TPS3808G01` 一类）待用户确认并查库存。
