# PL bank 电压与引脚规划（XAZU4EV SFVC784）— 2026-10-07

> **10-08 接口审计更正（[`io-interface-audit-2026-10-08.md`](io-interface-audit-2026-10-08.md) §3 #4 / #11–#13）**：
> - `pwr_status0–7` **不接 PG 网络**（PG 先于 `VCCO_HD_3V3` 有电），保留为 HD 3.3 V 备用。**10-09**：`pwr_status0`（W12）改作 `RF_EN` 输出（→ TPS62916 EN，100 kΩ 下拉），剩 `pwr_status1–7`。
> - `gnss_ant_off_drv` / `gnss_ant_short` / `gnss_ant_open` **释放**：天线开关与短路检测改由 F9P `ANT_OFF` / `ANT_SHORT_N` 直接接 `TPS2552`。
> - §4.1 GTH `MGTREFCLK0` / 9009 DEV_CLK 由 AD9528 输出 **LVDS**（不用 HSTL），GTH refclk 两腿 10 nF AC 耦合。
> - `RF_EN` 前：9009 SYNC 输出用 OBUFTDS 三态，共享 SPI / GPIO 驱动低；`spi_csn_adrv9009` 上拉接 9009 VDD_INTERFACE 所在轨。
> - 文中“`TPS259474L` FLT”应为 PGTH（不进 FPGA）。

状态：**HD bank = 3.3 V 已锁（用户 2026-10-07 确认方案 A）**；bank 归属为基线；**逐球 v1 已出并过 Vivado DRC / SSN（§7.1）**。PS 侧 MIO 见 [`ps-mio-plan-2026-10-07.md`](ps-mio-plan-2026-10-07.md)。逐球分配交给 Vivado 2025.2 I/O 规划工程（放 `D:\pascal-build\`），本文定 bank 级归属、电压、GC 脚和电平接口。

## 0. 结论

| 项 | 推荐 |
|---|---|
| **HD bank 43 / 44 / 45 / 46 VCCO** | **全部 3.3 V**（同一路 `VCCO_HD_3V3`，由 `3.3V_DIG` 经负载开关按时序上电） |
| HP bank 64 / 65 / 66 VCCO | **全部 1.8 V**（`1.8V_DIG`） |
| 原则 | 1.8 V 器件、LVDS、高速 → HP；3.3 V 域低速 / 开漏 / 状态脚 → HD；**启动前必须用的信号仍留 MIO** |
| 参考 | ZCU102（HD = LVCMOS33 接 LED / 拨码 / I²C；FMC HP = LVCMOS18 / LVDS）、ADI `adrv9009/zcu102` HDL 约束、TE0820（PL bank VCCO 由底板给） |

## 1. 资源与物理位置

数据来自 `hardware/kicad/lib/src/xazu4ev-sfvc784-vivado2025.2-pins.csv`（脚本 `D:\pascal-build\pinout\bank_summary.py` / `bank_geo.py`）。

| Bank | 类型 | I/O | 差分对 | GC 对 | 封装位置（行 / 列） | 相邻 |
|---|---|---|---|---|---|---|
| 64 | HP | 52 | 24 | 4（L11–L14） | 下左（AA–AH / 1–9） | PS 500、HD 43/44 |
| **65** | HP | 52 | 24 | 4 | **左中（H–Y / 1–9）** | **GTH Quad 224（P–Y / 1–6）** |
| 66 | HP | 52 | 24 | 4 | 上左（A–G / 1–9） | PS 502、HD 45/46 |
| 43 | HD | 24 | 12 | 4（HDGC L5–L8） | 下中（W–AH / 8–12） | 64 |
| 44 | HD | 24 | 12 | 4 | 下中（W–AH / 11–15） | 64、PS 500 |
| 45 | HD | 24 | 12 | 4 | 上中（A–K / 10–13） | 66 |
| 46 | HD | 24 | 12 | 4 | 上中（A–L / 13–15） | PS 502 |

- HD bank **不能输出 LVDS**，无 DCI / VREF / 字节时钟；HP bank ≤ 1.8 V。
- 每个 HP bank 的 `IO_T0U_N12_VRP_6x` 不用 DCI 时当普通 I/O。
- GTH 224 离 bank 65 最近 → ADRV9009 / AD9528 控制组放 65，与 ADI 参考一致（FMC LA 组同在一个 HP bank）。

## 2. 参考方案证据

| 来源 | 结论 |
|---|---|
| Vivado 2025.2 自带 ZCU102 约束（`D:\AMDDesignTools\2025.2\data\ip\xilinx\*\*zcu102*.xdc`） | `LED_tri_o[7:0]`、`gpio_cdc_dipstatus[7:0]`、`IIC_MAIN` = **LVCMOS33**（HD bank）；FMC / DP 控制、SPI = **LVCMOS18**，`aux_*` = LVDS（HP bank） |
| ADI `hdl/projects/adrv9009/zcu102/system_constr.xdc`（GitHub main，2026-10-07 取） | `rx_sync`、`rx_os_sync`（FPGA 出，LVDS）；`tx_sync`、`tx_sync_1`、`sysref`（FPGA 入，LVDS + `DIFF_TERM_ADV TERM_100`，`sysref` 在 `LA00_CC` 即 GC 脚）；`spi_clk/mosi/miso`、`spi_csn_ad9528`、`spi_csn_adrv9009`、`ad9528_reset_b`、`ad9528_sysref_req`、`adrv9009_tx1/tx2/rx1/rx2_enable`、`test`、`reset_b`、`gpint`、`gpio_00..18` 全部 **LVCMOS18**；**JESD core clock 不走 I/O**，由 GT `TXOUTCLK/RXOUTCLK` 派生，两路 `ref_clk` 进 GT 参考钟 |
| TE0820-05 原理图 p7 / p8（`D:\pascal-build\te0820sch\`） | 4 个 HD bank 全部引到 B2B，VCCO 由底板供；`PUDC_B` 1 kΩ 上拉 1.8 V（本板已同，见 [`boot-mode-bank503-2026-10-06.md`](boot-mode-bank503-2026-10-06.md)） |

## 3. HD bank 电压评估

| 方案 | 优点 | 代价 |
|---|---|---|
| **A：4 个 HD 全 3.3 V（推荐）** | 3.3 V 域状态 / 开漏脚直连（F9P 状态、风扇 TACH、电源 PG / 故障比较器、ADS7953）；DF40 得到 24 根 **3.3 V GPIO**（PMOD / 传感器类扩展常用）；与 ZCU102 同做法 | 1.8 V 器件不能放 HD（屏、IMU、9009 均已放 HP，无影响）；`VCCO_HD` 须按 DS925 时序在 VCCAUX 之后上电（加 1 颗负载开关） |
| B：4 个 HD 全 1.8 V | 只有一组 VCCO 电压，时序最简单 | F9P 输出（VOH 2.6–3.0 V）、TACH、3.3 V PG 全要分压或转换；DF40 失去 3.3 V GPIO |
| C：43/44 = 3.3 V，45/46 = 1.8 V | 灵活 | 多一路 VCCO 网络与去耦；1.8 V 侧 HP 已有 100+ 余量，收益小 |

**推荐 A**。HD 的 3.3 V 能力在本板是"免费"的（`3.3V_DIG` 已存在，`TPS65400` SW4 负载 33 %），HP 的 156 根 1.8 V I/O 足够容纳全部 1.8 V 负载。

### 3.1 对之前假设的修正

- **F9P UART 不能因 HD = 3.3 V 而省转换**：ZED-F9P 手册 p.14 Table 15：输入范围 **0 – VCC**，VIH = 0.8·VCC；本板 F9P VCC = **3.0 V**（LDO 从 `3.3V_DIG` 取，3.3 V 输出做不到），HD 3.3 V 推挽驱动 F9P 输入超工作范围（仅在绝对最大 VCC + 0.5 内）。且 UART1 属 MIO 红线（PL 未加载前 GNSS 要能通），**保持 MIO + 2 bit 转换**。
- F9P → FPGA 方向（TIMEPULSE 缓冲后、天线监测状态）进 HD 3.3 V 输入合法（LVCMOS33 VIH 2.0 V < F9P VOH 2.6 V）。
- `SK6805-1515` 无论 1.8 还是 3.3 V 都要转到 5 V（VIH = 0.7·VDD = 3.5 V @ 5 V）。

## 4. Bank 分配

### 4.1 Bank 65（HP 1.8 V）— ADRV9009 + AD9528 控制（照搬 ADI zcu102 信号集）

| 信号 | 根数 | 标准 | 说明 |
|---|---|---|---|
| `RX_SYNC±` → 9009 `SYNCIN0±` | 2 | LVDS 出 | |
| `RX_OS_SYNC±` → 9009 `SYNCIN1±` | 2 | LVDS 出 | |
| 9009 `SYNCOUT0±` → `TX_SYNC±` | 2 | LVDS 入，`DIFF_TERM_ADV TERM_100` | |
| 9009 `SYNCOUT1±` → `TX_SYNC_1±` | 2 | LVDS 入，同上 | |
| AD9528 SYSREF → `FPGA_SYSREF±` | 2 | LVDS 入，同上 | **放 GC 对**：`L12P/N`（L3 / L2）或 `L13P/N_QBC`（L7 / L6） |
| `SPI_CLK`、`SPI_MOSI`、`SPI_MISO`、`SPI_CSN_AD9528`、`SPI_CSN_ADRV9009` | 5 | LVCMOS18 | 共用 SPI，4 线 |
| `AD9528_RESET_B`、`AD9528_SYSREF_REQ` | 2 | LVCMOS18 | |
| `AD9528_STATUS0/1`（预留） | 2 | LVCMOS18 | ADI 未接，本板引入便于锁定监测 |
| 9009 `TX1/TX2/RX1/RX2_ENABLE` | 4 | LVCMOS18 | |
| 9009 `~RESET`、`GP_INTERRUPT`、`TEST` | 3 | LVCMOS18 | `TEST` 同 ADI 由 PL 驱动低，另加下拉 |
| 9009 `GPIO_0..18` | 19 | LVCMOS18 | 全接，与 ADI 一致 |
| **合计** | **45 / 52** | | 余 7（含 VRP） |

- GTH 参考钟（AD9528 OUT12，LVDS 3.5 mA，每腿 10 nF AC 耦合；10-10 更正，原写 HSTL）进 Quad 224 `MGTREFCLK`，不占本 bank；ADI 用两路 `ref_clk`（TX / RX），本板 AD9528 预算只开 1 路给 FPGA，**单路同时喂 TX/RX QPLL 可行**，见 §8 待办。
- 9009 `GPIO_3P3_0..11` 不接 FPGA（3.3 V 域，留测试焊盘或 NC）。

### 4.2 Bank 64（HP 1.8 V）— 板载 1.8 V 外设

| 信号 | 根数 | 说明 |
|---|---|---|
| 屏 QSPI：`CS`、`SCL`、`D0–D3`、`RESET`、`TE` | 8 | RM67162 IOVCC 1.8 V；`SCL` 放 GC 脚旁便于时序（非必须） |
| 屏 `SWIRE`、`OL_EN`（0 Ω 备份） | 2 | `SGM3833B` CTRL 门限待核（§8） |
| IMU `ISM330DHCX`：`CS`、`SCK`、`SDI`、`SDO`、`INT1`、`INT2` | 6 | **VDDIO = 1.8 V**（与 VDD 同轨） |
| AD9545 `M0–M3`（状态 / 同步） | 4 | AD9545 VDDIOA/B = 1.8 V（[`power-budget-2026-09-25.md`](power-budget-2026-09-25.md)）；具体用几根按寄存器规划，预留 4 |
| **合计** | **20 / 52** | 余 32：留板载测试排针 / 后续 1.8 V 外设；不足时可给 DF40 |

### 4.3 Bank 66（HP 1.8 V）— DF40 扩展组 A（整 bank 引出）

| 信号 | 根数 | 说明 |
|---|---|---|
| RGMII：`TXC`、`TXD[3:0]`、`TX_CTL`、`RXC`、`RXD[3:0]`、`RX_CTL` | 12 | GEM → EMIO → PG160 GMII-to-RGMII；**`RXC` 放 GC 对**（`L11P` D4 / `L12P` C3 等），同字节组放 RXD/RX_CTL |
| `MDC`、`MDIO` | 2 | |
| 其余 1.8 V I/O（19 对可作 LVDS） | 38 | 扩展板自由使用 |
| **合计** | **52** | `VCCO_66`（1.8 V）一并引到 DF40 作 VIO 参考，**仅输出，不允许扩展板反灌** |

扩展板 PHY 必须支持 1.8 V RGMII I/O（[`handheld-terminal-min-system.md`](handheld-terminal-min-system.md) §3.3 已写"主板不为载板改 bank 电压"）。

### 4.4 Bank 44（HD 3.3 V）— 板载 3.3 V 低速 / 状态

| 信号 | 根数 | 接口 |
|---|---|---|
| ~~风扇 `FAN_PWM` / `FAN_TACH` / `FAN_EN`~~ | ~~3~~ → **0** | **10-08 移到监管 MCU**（PA6 / PA15 / PA2，见 [`supervisor-mcu-2026-10-08.md`](supervisor-mcu-2026-10-08.md) §3；10-09 `FAN_EN` 取消，`TPS22918` ON 改接 `SYS_PG`），释放 3 根 HD 脚作余量 |
| `LED_DIN`（SK6805 链） | 1 | 经 1.8/3.3 → 5 V 单路转换（候选 `SN74LVC1T45DBVR`，VCCA = 3.3 V、VCCB = 5 V，带 Ioff），**未锁** |
| GNSS `TIMEPULSE`（缓冲后） | 1 | 放 **HDGC 脚**（如 `L5P_HDGC_44` AD15）以便必要时进时钟网络 |
| GNSS `TIMEPULSE2`（若订货码支持） | 1 | 同上，HDGC |
| GNSS `RESET_N`、`SAFEBOOT_N` | 2 | HD → N-MOSFET 开漏（栅极下拉），不直驱 F9P |
| GNSS 天线监测 `ANT_SHORT`、`ANT_OPEN` / `ANT_OFF` | 2–3 | 外部监测电路输出 → HD 输入；`ANT_OFF` 若由 FPGA 控制则同样经开漏 |
| ADS7953：`CS`、`SCLK`、`SDI`、`SDO` | 4 | **VBD = 3.3 V** |
| 电源故障 / PG：`TPS259474L` `FLT`/`PG`、OVP / UVLO / OCP 比较器、各轨 PG | ~8 | 开漏，上拉 3.3 V |
| **合计** | **~19 / 24**（10-08 风扇移出前 ~22） | 超出时溢到 bank 43 |

### 4.5 Bank 45（HD 3.3 V）— DF40 扩展组 B（整 bank 引出）

24 根 3.3 V GPIO（12 对，4 对 HDGC），`VCCO_45` 一并引出作 VIO 参考。与 bank 66 合计 **76 根**，落在 §10 规定的 60–80 根内。

> **10-07 修订**：扩展 B2B 定为 **2 × FX23L 60 芯**（左右各一，[`connectors-fpc-b2b-fan-2026-10-07.md`](connectors-fpc-b2b-fan-2026-10-07.md) §2.1）。**J1301** = bank 66 的 42 根（RGMII 12 + MDC/MDIO 2 + L1–L12 / L16–L17 共 28），**J1302** = bank 45 整 bank 24 根 + **bank 46** L1–L6 共 12 根 + PS-GTR Lane3（bank 505，不占 PL）。合计 78 根 PL I/O。

### 4.6 Bank 43 / 46（HD 3.3 V）— 备用

- 43：bank 44 溢出 + 板载测试排针（3.3 V）。
- 46：**10-07 起 L1–L6（12 根）引到 J1302**（J1302 另有 PS-GTR Lane3 高速区），L7–L12 共 12 根备用。
- 两者 VCCO 照样接 `VCCO_HD_3V3` 并按常规去耦（与 ZCU102 / TE0820 一致，所有 bank 均上电），不悬空。

### 4.7 汇总

| Bank | 电压 | 板载占用 | DF40 | 余量 |
|---|---|---|---|---|
| 64 | 1.8 | 20 | 0 | 32 |
| 65 | 1.8 | 45 | 0 | 7 |
| 66 | 1.8 | 0 | 42（J1301） | 10 |
| 43 | 3.3 | 0（溢出用） | 0 | 24 |
| 44 | 3.3 | ~22 | 0 | ~2 |
| 45 | 3.3 | 0 | 24（J1302） | 0 |
| 46 | 3.3 | 0 | 12（J1302） | 12 |
| **合计** | | **~87** | **78** | **~87** |

（"DF40" 列 10-07 起指 2 × FX23L 扩展 B2B。）

## 5. 电源与时序约束

1. **`VCCO_HD_3V3` 用负载开关**：`3.3V_DIG` → `TPS22918DBVR`（BOM 已有，用于 TF）→ 4 个 HD bank VCCO；`ON` 接 VCCAUX / `VCCO_PSIO` 之后的上电时序信号，`QOD` 接 VOUT 做下电放电。按 DS925 上电顺序（VCCINT → VCCINT_IO/VCCBRAM → VCCAUX → VCCO），下电反序。写入待建的上电时序文档。
2. HP bank VCCO 用 `1.8V_DIG`（与 VCCAUX 同电压等级，按同一时序要求）。
3. **配置期间 I/O 状态**：`PUDC_B` = 高（1 kΩ → 1.8 V），PL 配置前 I/O 无上拉、高阻 → 所有由 HD/HP 控制的 MOSFET 栅极、使能脚**必须板上下拉 / 上拉到安全态**：~~风扇 PWM 高阻 = 风扇全速（安全）、`FAN_EN` 下拉~~（10-08 风扇移到 MCU，同样的下拉照旧）、GNSS `RESET_N`/`SAFEBOOT_N` MOSFET 栅极下拉、9009 `~RESET` 下拉、9009 `TX*_ENABLE` 下拉、AD9528 `RESET_B` 下拉、`LED_DIN` 下拉。
4. **GNSS 备份隔离**：F9P 的所有输出经缓冲或外部电路再进 FPGA，F9P 的输入只由开漏 MOSFET 或 MIO 侧转换器驱动 → `SYS` 掉电 V_BCKP 模式下没有任何 FPGA 推挽脚挂在 F9P 上，满足 §4.16"I/O 必须高阻"。TIMEPULSE 缓冲器选带 Ioff 的型号。
5. DF40 的 `VCCO_66` / `VCCO_45` 只作扩展板参考；扩展板 I/O 必须在主板 VCCO 有电后才可驱动（扩展板用 VIO 做其驱动器电源即可天然满足）。

## 6. 对 MIO 的影响

`handheld-terminal-min-system.md` §3.3"各类 GPIO ~19"中，9009 控制、风扇、显示、AD9545 状态按本表全部改走 PL，MIO 再回收约 10 根。**留 MIO 的**：按键、`PSHOLD`（STM6601 掉电握手，启动早期）、M.2 `PERST#`、SD 电源 / 电压选择（MIO39 / 43）、时钟 OE（需在 PL 前稳定的）。

## 7. Gate

| Gate | 状态 |
|---|---|
| HD bank 电压 = 3.3 V | **LOCKED**（2026-10-07 用户确认） |
| HP bank 电压 = 1.8 V | PASS（屏 / 9009 / AD9528 / IMU / RGMII 全 1.8 V） |
| ADRV9009 / AD9528 控制组 → bank 65 | PASS（与 ADI zcu102 信号集一致，45/52） |
| 扩展 B2B = bank 66 + 45 + 46 | **PASS（10-07）**：2 × FX23L 60 芯，J1301 = bank 66 42 根，J1302 = bank 45 24 + bank 46 12 根 + PS-GTR Lane3（共 78 PL I/O，[`connectors-fpc-b2b-fan-2026-10-07.md`](connectors-fpc-b2b-fan-2026-10-07.md) §2.1）；XDC 已重生成 |
| 逐球分配 | **v1 PASS（10-07）**：`hardware/pinout/pascal_pl_pins.xdc` / `.csv`（**v3 10-07**：166 个 PL 端口 + 20 个 GTH 脚，bank 46 L1–L6），Vivado 2025.2 pin-planning `report_drc` **0 违例**、`report_ssn` **132/132 在余量内**；反向测试（HP 放 LVCMOS33、HD 放 LVDS 输出）能被 `BIVB-1` / `BIVC-1` 抓到，证明 DRC 有效 |

### 7.1 逐球 v1 要点

- ⚠ **10-08 复评**：`AD9528` 由 3.3 V 供电，SDO / STATUS 输出高约 3 V，不能直连本 bank（且会经共享 `spi_miso` 顶到 9009 SDO）；须在 `AD9528` 侧加 1.8 ↔ 3.3 V 电平转换（SCLK、MOSI、CS、RESET_B、SYSREF_REQ 出，SDO、STATUS0/1 入），SDO 单独占一根空脚或转换器 OE 跟 CS（[`schematic-readiness-2026-10-08`](schematic-readiness-2026-10-08.md) D1）。
- bank 65：T1 字节组 = 全部 LVDS（`adrv9009_sysref` L12 GC = L3/L2，`tx_sync` L11 GC = K4/K3，`tx_sync_1` L10，`rx_sync` L9，`rx_os_sync` L8）；T0 = SPI + AD9528 + 9009 复位/中断/TEST；T2 = 4 个 ENABLE + GPIO_00..08；T3 = GPIO_09..18；空 7（VRP W9、T1U H2、L7 对、L24 对、T3U）。
- bank 64：T0 = 屏 QSPI 10 根；T3 = IMU 6 + AD9545 M0–M3。
- bank 66：RX 组在 T2L（`rgmii_rxc` = L13P GC_QBC D7），TX 组在 T3L，MDC/MDIO = L22；`df40_b66_*` 28 根（L1–L12、L16–L17）→ J1301，L18 / L23 / L24 / T0U–T3U 备用。
- bank 45：`df40_b45_*` 24 根、bank 46：`df40_b46_L1–L6` 12 根 → J1302。
- bank 44：`gnss_timepulse` = L5P HDGC（AD15），`gnss_timepulse2` = L6P HDGC（AC14）；LVCMOS33 输出 `DRIVE 8 SLEW SLOW`。
- GTH 224：默认 RX0–3 ← 9009 SERDOUT A–D、TX0–3 → SERDIN A–D，`MGTREFCLK0`（Y6/Y5）接 AD9528；**lane 顺序与极性允许在布线时调换**（JESD 框架里改映射即可）。
- 同一 bank、同一电平标准的单端信号布线时可互换（改 XDC 回填）；LVDS 对、GC 脚、RGMII 字节组不要跨组调换。
- 生成脚本 `hardware/pinout/gen_io_plan.py`（按引脚名查球号，不手抄）；Vivado 工程在 `D:\pascal-build\vivado-io\pascal_io\`。

## 8. 待办

1. ~~建 Vivado I/O 规划工程并逐球分配~~ ✅ v1（10-07）。布局后按实际走线回填 XDC，再跑一次 DRC / SSN。
2. AD9528 给 FPGA 的 GTH 参考钟：确认 1 路是否足够（TX/RX 同速率时 QPLL 共用即可），否则多开 1 路输出（+≈ 14 mA）。
3. `RM67162` QSPI 数据线落 FPC 哪几脚（§4.8 遗留）；`SGM3833B` `SWIRE` 门限确认能被 1.8 V 驱动，否则改到 HD 3.3 V。
4. AD9545 `Mx` 实际用几根、方向。
5. GNSS `TIMEPULSE` 缓冲器、SK6805 5 V 转换器、风扇 MOSFET 选型（并入小料清单）。
6. 上电时序文档写入 `VCCO_HD_3V3` 负载开关节点。
