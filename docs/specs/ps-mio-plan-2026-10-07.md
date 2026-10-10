# PS 侧（MIO bank 500/501/502 + bank 503 / 505）引脚规划 — 2026-10-07

状态：**Vivado 已验证**（10-07，`xazu4ev-sfvc784-1Q-q` 上 `validate_bd_design` 通过，MIO 树与本表逐脚一致）。外设组 MIO 号与 ZCU102 / ZCU106 预设一致；SD1 已锁。PS8 脚本和导出文件在 [`firmware/hdl/ps8/`](../../firmware/hdl/ps8/README.md)。PL 侧见 [`pl-bank-plan-2026-10-07.md`](pl-bank-plan-2026-10-07.md)。

## 0. 原则

1. **启动前或 PL 未加载时必须工作的信号留 MIO**：QSPI、TF、调试 UART、USB DFU、GNSS UART、掉电握手（`PSHOLD` / `PB_INT`）、用户键、M.2 复位、安全告警。其余（9009 / 屏 / 风扇 / 灯 / AD9545 状态）已移到 PL。
2. 三个 MIO bank 统一 **1.8 V**；bank 503 = 1.8 V。
3. 外设组的 MIO 号是硬件固定的可选组，**照搬 ZCU102 / ZCU106**：
   - 来源：Vivado 2025.2 自带的 `exdes_zcu102_pt_bd.tcl`（`v_dp_txss1_v3_1`）中的 `PSU__QSPI__PERIPHERAL__IO {MIO 0 .. 12}`、`GRP_FBCLK {MIO 6}`、`SD1 {MIO 39 .. 51}`、`SLOT_TYPE {SD 3.0}`、`I2C0 {14 .. 15}`、`I2C1 {16 .. 17}`、`UART0 {18 .. 19}`。
   - 另据 ZCU106 预设，`UART1 {20 .. 21}`。
4. **复位后 MIO 为三态并默认带内部弱上拉**。DS925 v1.23 Table 5：上电后 MIO 上拉使能，1.8 V 时上拉电流 **15–65 µA**。所以 FSBL 前必须保持"低 / 无效"的脚要用 **4.7 kΩ** 外部下拉：最坏 65 µA × 4.7 kΩ ≈ 0.31 V；换成 10 kΩ 则约 0.65 V，会超过 TPS22918 `ON` 的 VIL 上限 0.5 V。

## 1. Bank 500（MIO0–25，1.8 V）

| MIO | 信号 | 方向 | 器件 / 外部电路 | 备注 |
|---|---|---|---|---|
| 0–5 | QSPI 下片：`SCLK`、`IO1`、`IO2`、`IO3`、`IO0`、`CS_B` | — | `MT25QU01GBBB` #1 | 双并联，已锁 |
| **6** | QSPI 反馈时钟 `FBCLK` | — | **悬空，不得它用** | 与 ZCU102 同（> 40 MHz 必需） |
| 7–12 | QSPI 上片：`CS_B`、`IO0–IO3`、`SCLK` | — | `MT25QU01GBBB` #2 | |
| 13 | `USER_KEY_N` | 入 | `SKRTLAE010` #2 → GND；10 kΩ 上拉 1.8 V、100 nF 消抖、TVS | 按下 = 0 |
| 14 / 15 | `I2C0_SCL` / `I2C0_SDA` | 双向 | 1.8 V 主总线：AD9545、TMP1075 ×3、SHT40、监管 MCU（0x30，bootloader 0x51）；经 1.8↔3.0 V 转换挂 RV-3028 | 2.2 kΩ 上拉 1.8 V；同 ZCU102 |
| 16 / 17 | `I2C1_SCL` / `I2C1_SDA`（预留） | 双向 | 空 | PS8 中 I2C1 未使能，当前为 GPIO0；需要时再在 Vivado 打开 I2C1（MIO 16..17），保留给后续 PD / 电量计 |
| 18 / 19 | `UART0_RX` / `UART0_TX` | 入 / 出 | 调试串口：TC2050 第 9 脚（RX）/ 第 7 脚（TX），与 PS JTAG 合一（10-07） | 同 ZCU102 |
| 20 / 21 | `UART1_TX` / `UART1_RX` | 出 / 入 | ZED-F9P UART1，经 **1.8↔3.0 V 2 bit 转换器**（带 Ioff） | 同 ZCU106 |
| 22 | `PSHOLD` | 出 | 经 0 Ω 直连 STM6601 `PSHOLD`（**无转换器**，门限 VIH 1.05 V，见 §7） | **外部 4.7 kΩ 下拉**；FSBL 在 5.6 s 内拉高 |
| 23 | `PB_INT_N` | 入 | STM6601 `INT`（短按 / 关机请求） | 开漏，10 kΩ 上拉 1.8 V，直连（已核，见 §7） |
| 24 | `TEMP_ALERT_N` | 入 | TMP1075 ×3 `ALERT` 线与 | 开漏，10 kΩ 上拉 1.8 V；PL 未加载也能报过温 |
| 25 | `RTC_INT_N` | 入 | RV-3028 `INT`（经转换或开漏上拉 1.8 V） | 定时唤醒 / 闹钟 |

## 2. Bank 501（MIO26–51，1.8 V）

| MIO | 信号 | 方向 | 器件 / 外部电路 | 备注 |
|---|---|---|---|---|
| 26 | `MCU_INT` | 入 | 监管 MCU PA8（**开漏，低有效**） | **10-08**；10 kΩ 上拉到 1.8V_DIG（在 01c 页），无下拉；PMU GPI0，可唤醒 |
| 27 | `SSD_PWR_EN` | 出 | `TPS62913` #3 EN（3V3_SSD） | **10-08**；4.7 kΩ 下拉 = 默认关，FSBL 判档后拉高 |
| 28 | `OCXO_EN` | 出 | `NCV59744` 3P3V_OCXO EN | **10-08**；4.7 kΩ 下拉 = 默认关 |
| 29 | 空 | | | PMU GPI 区，留作扩展 |
| 30 | `M2_REFCLK_OE_N` | 出 | `9FGV0241` OE1#（M.2 参考钟使能，低有效） | **10-10**：10 kΩ 上拉到 1.8V_DIG = 默认停钟；FSBL 在 `SSD_PWR_EN` 后拉低，≥100 µs 后释放 `PERST#`。`CLKREQ#` 不接 MIO，在 M.2 侧 10 kΩ 上拉到 `3V3_SSD` |
| 31 | `M2_PERST_N` | 出 | M.2 `PERST#` | Vivado `PSU__PCIE__RESET__POLARITY = Active Low`；**外部 4.7 kΩ 下拉**，FSBL 前保持复位；MIO 号同 ZCU102 习惯 |
| 32–37 | 空 | | | PMU GPO 区，留给 PMU 固件功能（如关机输出） |
| 38 | `USB_PHY_RESET_N` | 出 | `USB3320C` `RESETB` | 4.7 kΩ 下拉，软件释放；在 Vivado 中设为 `PSU__USB0__RESET__IO` |
| **39** | `SDIO1_SEL`（1 = 1.8 V） | 出 | `TPS2116` `PR1` | 4.7 kΩ 下拉 = 3.3 V，**已锁** |
| 40–42 | `SDIO1_DIR_CMD/DAT0/DAT1-3` | — | NC 或 100 kΩ 下拉 | NXS0506 自动方向，不用；槽型须保持 **SD 3.0**（见 §7 注），这三脚由 SD1 占用，不能作 GPIO |
| **43** | `SDIO1_BUS_POW`（1 = 上电） | 出 | `TPS22918` `ON` | **10 kΩ 上拉到 1.8V_DIG**（默认卡槽有电）+ DNP 4.7 kΩ 下拉退路（10-09 按原理图同步；§0 第 4 条的下拉方案保留为 DNP） |
| **44** | `SDIO1_WP` | 入 | 下拉到 GND | 设备树 `disable-wp` |
| **45** | `SDIO1_CD_N` | 入 | DM3AT 卡检测 DET_A / DET_B | 4.7 kΩ 上拉 1.8 V，插卡 = 0 |
| **46–49** | `SDIO1_DAT0–3` | 双向 | NXS0506GU A 侧 | |
| **50** | `SDIO1_CMD` | 双向 | NXS0506GU `CMDA` | |
| **51** | `SDIO1_CLK` | 出 | NXS0506GU `CLKA` | 同 ZCU102 `SD 3.0` |

## 3. Bank 502（MIO52–77，1.8 V）

| MIO | 信号 | 器件 | 备注 |
|---|---|---|---|
| 52–63 | USB0 ULPI：`CLK`、`DIR`、`STP`、`NXT`、`DATA0–7` | `USB3320C` | 固定组，USB DFU 启动也用它 |
| 64–77 | 空（14 根） | | GEM3 / USB1 默认组，已不用（GbE 改 EMIO） |

## 4. Bank 503（PS 专用，1.8 V）— 按键与拨码

| 脚 | 接法 | 来源 |
|---|---|---|
| `PS_MODE[3:0]` | **10-08 改**：监管 MCU 控制；默认电阻 QSPI32（MODE1 上拉、其余下拉，4.7 kΩ）；取消 `CVS-04TB` | [`boot-mode-bank503-2026-10-06.md`](boot-mode-bank503-2026-10-06.md) |
| `PS_SRST_B` | **复位键 `SKRTLAE010` #3** 经 RC，与 JTAG `SRST` 线与；4.7 kΩ 上拉 1.8 V；**不直接短地** | §4.5 |
| `PS_POR_B` | **10-08 锁 `TPS3808G01DBVR`**（测 1.1 V，MR 接监管 MCU），**10 kΩ** 上拉 1.8 V；**不挂按键** | [`supervisor-mcu-2026-10-08.md`](supervisor-mcu-2026-10-08.md) §5.1 |
| `PS_PROG_B` / `PS_INIT_B` | 4.7 kΩ 上拉 1.8 V | TE0820 同 |
| `PS_DONE` / `PS_ERROR_OUT` / `PS_ERROR_STATUS` | 经 MOSFET 驱动状态 LED | TE0820 同 |
| `PS_REF_CLK` | ~~`VCC1-H3D-33M3333000`~~ **`OT201633.3333MJBA4SL`**（1.8 V，10-10 改）经 33 Ω | 已锁 |
| `PS_JTAG_*` | **TC2050**（与 UART0 合一，VREF = 1.8 V，脚位见 `handheld-terminal-min-system` §4.7）；10-07 取消 FTSH-105 | |
| `PS_PADI/PADO` | 32.768 kHz（若用 PS RTC）或悬空 | 板上已有 RV-3028 |

**电源键（`SKRTLAE010` #1）不接 MPSoC**：接 STM6601 `PB`，MPSoC 只通过 MIO22 `PSHOLD` 和 MIO23 `PB_INT_N` 与它握手。

## 5. Bank 505（PS-GTR）— Vivado 已验证

| Lane | 用途 | 参考钟 |
|---|---|---|
| 0、1 | M.2 NVMe PCIe Gen2 ×2 Root Port（5.0 Gb/s） | `PS_MGTREFCLK0`，9FGV0241 100 MHz |
| 2 | USB 3.0（USB0 SS，经 HD3SS3212） | `PS_MGTREFCLK2`，9FGV0241 100 MHz |
| 3 | **扩展 B2B J1302**（10-07）：PS8 默认不使能；扩展板定协议后打开。已逐项 validate：SATA1、DP 单 lane（`Single Higher`）、SGMII（GEM3，RGMII 改挂 GEM0–2 EMIO）、USB3_1（需 MIO64–75 ULPI，不推荐） | `PS_MGTREFCLK3`，扩展板经 J1302 送入 |

## 6. MIO 占用汇总

| 类别 | 根数 |
|---|---|
| QSPI ×8（含 FBCLK） | 13 |
| SD1-LS | 13 |
| USB0 ULPI | 12 |
| UART0 + UART1 | 4 |
| I2C0（+ I2C1 预留 2） | 2（+2） |
| GPIO：用户键、`PSHOLD`、`PB_INT_N`、`TEMP_ALERT_N`、`RTC_INT_N`、M.2 参考钟 OE1#（10-10 替 `CLKREQ#`）、`PERST#`、USB PHY 复位、`MCU_INT`、`SSD_PWR_EN`、`OCXO_EN`（10-08 +3） | 11 |
| **合计** | **55（含预留 57）/ 78**，余 21 |

与 [`handheld-terminal-min-system.md`](handheld-terminal-min-system.md) §3.3 的 ~63 相比减少约 11 根：9009 控制、风扇、显示、AD9545 状态已按 PL 规划移出。

## 6.1 原理图输入：MIO 外围无源元件清单（第 06 页照此放置）

阻值依据：DS925 Table 5 规定 MIO 上电内部上拉电流 15–65 µA，所以要求"FSBL 前保持低"的脚一律用 4.7 kΩ 下拉（最坏约 0.31 V）。上拉均到 `1V8`（bank 500–502 VCCO），另注明的除外。

| MIO | 网络 | 元件 | 接到 | 备注 |
|---|---|---|---|---|
| 6 | `QSPI_FBCLK` | 无 | 悬空 | 不得它用 |
| 13 | `USER_KEY_N` | 10 kΩ 上拉 + 100 nF 到 GND + ESD | `SKRTLAE010` #2 | 按下 = 0 |
| 14 / 15 | `I2C0_SCL` / `I2C0_SDA` | 2.2 kΩ 上拉 ×2 | 1.8 V 主 I²C | 3.0 V 段由转换器另行上拉 |
| 16 / 17 | 预留 I2C1 | 不放 | 测试点 | |
| 22 | `PSHOLD` | **4.7 kΩ 下拉** + 0 Ω 串阻 | STM6601 `PSHOLD` | 直驱，无转换器 |
| 23 | `PB_INT_N` | 10 kΩ 上拉 | STM6601 `INT`（开漏） | |
| 24 | `TEMP_ALERT_N` | 10 kΩ 上拉 | TMP1075 ×3 `ALERT` 线与 | |
| 25 | `RTC_INT_N` | 10 kΩ 上拉 | RV-3028 `INT` | RV-3028 在 3.0 V 域，`INT` 开漏，上拉只接 1.8 V |
| 26 | `MCU_INT` | 10 kΩ 上拉到 1.8V_DIG（01c 页） | 监管 MCU PA8 开漏 | 10-08 |
| 27 / 28 | `SSD_PWR_EN` / `OCXO_EN` | **4.7 kΩ 下拉** ×2 | `TPS62913` #3 EN / `NCV59744` EN | 10-08 |
| 30 | `M2_REFCLK_OE_N` | 10 kΩ 上拉到 1.8V_DIG（04 页） | `9FGV0241` OE1# | 10-10 |
| 31 | `M2_PERST_N` | **4.7 kΩ 下拉** | M.2 `PERST#` | |
| 38 | `USB_PHY_RESET_N` | **4.7 kΩ 下拉** | `USB3320C` `RESETB` | |
| 39 | `SDIO1_SEL` | **4.7 kΩ 下拉** | `TPS2116` `PR1` | 低 = 3.3 V |
| 40–42 | `SDIO1_DIR_*` | 不放（可选 100 kΩ 下拉） | 悬空 | |
| 43 | `SDIO1_BUS_POW` | **10 kΩ 上拉** + DNP 4.7 kΩ 下拉 | `TPS22918` `ON` | 改默认断电时贴下拉、拆上拉（10-09 同步原理图） |
| 44 | `SDIO1_WP` | 4.7 kΩ 下拉 | GND | microSD 无 WP |
| 45 | `SDIO1_CD_N` | 4.7 kΩ 上拉 | DM3AT CD | 插卡 = 0 |
| 46–51 | `SDIO1_DAT0–3` / `CMD` / `CLK` | 0 Ω 串阻 ×6（预留） | NXS0506 A 侧 | NXS0506 内部已有上拉，不再外加 |
| 52–63 | USB0 ULPI | 按 `USB3320C` 参考设计 | | `CLK` 由 PHY 输出 |

## 7. Gate / 待办

| 项 | 状态 |
|---|---|
| SD1 MIO39–51、极性 | LOCKED（10-06） |
| QSPI / I2C / UART 组 | **PASS**（10-07 Vivado validate） |
| GPIO MIO 号 | **PASS**（10-07 Vivado validate） |
| PS8 配置（MIO、SD 3.0、USB0 / PCIe 复位脚、GTR lane、LPDDR4） | **PASS**（10-07），见 [`firmware/hdl/ps8/`](../../firmware/hdl/ps8/README.md) |
| MIO 内部上拉 vs 外部下拉 | **DONE**（10-07）：DS925 Table 5 上拉 15–65 µA；MIO22 / 31 / 38 / 39 / 43 一律 4.7 kΩ（MIO43 由 10 kΩ 改） |
| GTR 参考钟频率与 lane 组合 | **PASS**（10-07）：Ref Clk0 / Ref Clk2 均 100 MHz |
| STM6601 `INT` / `PSHOLD` 电平（3.3 V 域），是否需转换 | **DONE（10-07）：两根都不用转换**。STM6601 Table 5：`PSHOLD` VIL ≤ 0.99 V / VIH ≥ 1.05 V（固定门限），MIO VOH ≥ 1.26 V；`INT` 开漏，上拉到 1.8 V 即可（输出耐压 VCC + 0.3 V）。原 `PSHOLD` 1.8→3.3 V 转换器取消 |
| PS8 + 全部 PL 引脚 + GEM3 RGMII + GTH ×4 实现 / 功耗 | **PASS**（10-07）：DRC 0、时序满足；见 [`pl-build-power-2026-10-07.md`](pl-build-power-2026-10-07.md) |
| ROM 在 SD1-LS 启动时是否驱动 `bus_pow`（MIO43） | **首板验证**（DNP 10 kΩ 上拉退路） |
| LPDDR4 DQ / DQS 交换（DQMAP）回填 PS8 | **PCB 布线后** |

注：

- **SD 槽型保持 "SD 3.0"，不用 "SD 3.0 AutoDir"。** PG201 Table B-1 写 AutoDir 也输出 sel（`data_out[4]`），但 Vivado 2025.2 实测选 AutoDir 后，MIO39 变成 GPIO，MIO39–42 都不再属于 SD1。SD1-LS 启动时（UG1085 Ch.11），ROM 需要用硬件 sel 驱动 TPS2116 切到 1.8 V，所以保留 SD 3.0。MIO40–42 输出的方向信号在 NXS0506 方案里悬空即可。ZCU102 用的也是 SD 3.0。
- **SD1 数据宽度**：Vivado 在 SD 3.0 槽型下只接受 "8Bit"，它的含义是把 `data_out[4..7]` 分配给 sel / dir。卡侧仍是 4 bit。
- **LPDDR4**：速度档 LPDDR4_2133，DS925 Table 30 规定 SFVC784 -1Q 单 rank 为 1000–2400 Mb/s，2133 在范围内。DPLL 需手动设为 1066.656 MHz、DDR_CTRL /2，得到 533.328 MHz 控制器时钟。批处理默认值只有 400 MHz（约 LPDDR4-1600）。Vivado 也接受 LPDDR4_2400（1200 MHz），首板先以 2133 为基线，给手持板的走线和 SI 留裕量；SI 仿真和实测通过后可改成 2400。详见 `firmware/hdl/ps8/README.md`。
