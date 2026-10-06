# 2026-10-07 · PL bank 电压与引脚规划

**目标**：评估并推荐 HD bank 电压，按所驱动器件做 PL bank 级引脚规划，尽量沿用成熟开发板做法。

## 决策与约束

- **HD bank 43–46 VCCO = 3.3 V（用户确认方案 A，已锁）**；HP bank 64–66 = 1.8 V。
- 参考依据：
  - Vivado 2025.2 自带的 ZCU102 约束：LED、拨码、I²C 用 LVCMOS33（HD bank）；FMC 用 LVCMOS18 和 LVDS（HP bank）。
  - ADI `adrv9009/zcu102` HDL 约束：4 对 SYNC 加 SYSREF 用 LVDS，SPI、使能和 GPIO_0..18 用 LVCMOS18；core clock 由 GT 派生，不占普通 I/O。
  - TE0820：HD bank 的 VCCO 由底板供电，`PUDC_B` 1 kΩ 上拉到 1.8 V。
- 封装位置：GTH 224 离 bank 65 最近，所以 9009 / AD9528 控制组（45/52）放 bank 65。
- 各 bank 分配：
  - bank 64：屏 QSPI、IMU（VDDIO 1.8 V）、AD9545 Mx，共 20 根。
  - bank 66：整 bank 引到 DF40，含 RGMII（RXC 放 GC 脚）。
  - bank 45：整 bank 引到 DF40，提供 3.3 V GPIO。两组合计 76 根。
  - bank 44：板载 3.3 V 低速信号，包括风扇、GNSS 状态、ADS7953、PG / 故障信号。
  - bank 43 / 46：备用，VCCO 同样接 3.3 V。
- 修正之前的假设："HD 3.3 V 可以省掉 F9P UART 转换"不成立。
  - 依据：F9P 手册 Table 15 规定输入范围为 0–VCC，而本板 F9P VCC = 3.0 V。
  - 结论：UART1 仍留 MIO，并保留 1.8↔3.0 V 转换。
  - `RESET_N` / `SAFEBOOT_N` 改由 N-MOSFET 开漏驱动。
  - TIMEPULSE 经缓冲后进 HD bank 的 HDGC 脚。
- 风扇：PWM 用开漏 MOSFET，TACH 上拉到 3.3 V 后直接进 HD bank，不再需要电平转换。
- SK6805 的数据线仍需转换到 5 V，候选 `SN74LVC1T45DBVR`，未锁。
- 新增 `VCCO_HD_3V3` 负载开关：复用 `TPS22918DBVR`，按 DS925 在 VCCAUX 之后上电。PL 配置期间 I/O 为高阻，所有使能脚和 MOSFET 栅极都要板上下拉。

## 文件

- 新建 `docs/specs/pl-bank-plan-2026-10-07.md`
- 修改：
  - `docs/specs/handheld-terminal-min-system.md`：屏接口 bank、§3.5 表、风扇 MIO 行、§11 #6 / #21、GNSS 管脚说明。
  - `docs/specs/unlocked-items-audit-2026-10-07.md`：1 / 1a / 1d、§2 小器件、§5 #4、闭合顺序。
  - `docs/specs/README.md`、`docs/CATALOG.md`
- 辅助脚本（D:）：`D:\pascal-build\pinout\bank_geo.py`（bank 球位置）、`f9p_io.py`（抽取 F9P I/O 电气参数）

## 待办

1. 建 Vivado I/O 规划工程（`D:\pascal-build\vivado-io\`），完成逐球分配并跑 DRC / SSN。
2. AD9528 给 FPGA 的 GTH 参考钟用 1 路是否够。
3. 核对 RM67162 QSPI 的 FPC 脚位和 `SGM3833B` SWIRE 门限。
4. 确定 AD9545 Mx 的根数和方向。
5. 小器件选型：TIMEPULSE 缓冲、SK6805 转换、风扇 / GNSS MOSFET。
6. 上电时序文档写入 `VCCO_HD_3V3` 节点。
