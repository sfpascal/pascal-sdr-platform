# 芯片输入输出接口审计（2026-10-08）

> 范围：BOM 内全部芯片的逻辑 / 时钟 / 模拟接口，逐信号核对驱动端与接收端的电平、绝对最大值、上下拉所在电源域、**一侧断电时的倒灌**、strap 与手册要求的未用脚处理。分三组（电源入口 / PD / MCU / USB；时钟 / 射频 / 9009；PS MIO / 存储 / 人机 / GNSS）逐信号建表，关键结论回手册复核。逐信号原始表在 `D:\pascal-build\io-audit\{A,B,C}-*.md`（仓库外工作稿）。
>
> 承接 [`schematic-readiness-2026-10-08.md`](schematic-readiness-2026-10-08.md)：D1–D3 已闭合（D1 见 [`small-parts-lock`](small-parts-lock-2026-10-07.md) §4.1）。本次新发现 **3 项会导致整机起不来的缺陷**（P1–P3）和一批接法缺陷，本页给出改法；能直接改的已同步到源文档。

## 1. 结论

| 级别 | 数量 | 说明 |
|---|---|---|
| **阻塞：整机不能上电** | 3 | P1 `STM6601` 订货码错（**10-08 用户定 `CM2D`，已闭合**）；P2 PG 线与死锁（已改）；P3 eFuse PGTH 未定义（已改） |
| 接法缺陷（超规格 / 倒灌 / 功能失效） | 14 | §3，全部给出改法，已改源文档 |
| 未定义项（画图时按本页默认值落） | 约 30 | §4 |
| 首板实测确认 | 4 | §5 |

**原理图开画判定**：P1–P3 均已闭合，01–14 页按 §3 / §4 的改法开画。

## 2. 阻塞缺陷

### P1 `STM6601AQ2BDM6F` 订货码与设计意图不符 — **✅ 10-08 用户定 `STM6601CM2DDM6F`**（锁料表 U0114，嘉立创仅 1 片 → 代理采购客供）

手册 DocID15453 Rev 12 Table 9 p48（命名规则）、Table 11 p50（产品表）：

| 项 | 设计意图（`pwr-stm6601-tps25947` §2） | `AQ2B` 实际 |
|---|---|---|
| V<sub>TH+</sub> | 3.10 V（低于 3.3 V 常电） | **3.30 V（3.20–3.40 V，Table 5 p39）** |
| 长按 | 撤 EN（强制断电） | **只拉 RST**（A 档） |
| t<sub>ON_BLANK</sub> | 5.6 s | **1.4 s**（B 档） |

VCC = 3.3V_ALWAYS（`TPS70933` ±1 %，3.267–3.333 V）**可能低于 V<sub>TH+</sub>，永远不开机**；长按强关失效（RST 现为 NC）；FSBL 要在 1.4 s 内拉 `PSHOLD`。原文档“Q = EN 高 / 2 = 撤 EN / B = 5.6 s”是把命名规则读错了；“`CQ2B` 为 3.40 V”也是错的（实为 3.30 V）。

| 候选 | 符合度 | 货源（10-08 嘉立创） |
|---|---|---|
| **`STM6601CM2DDM6F`**（推荐） | V<sub>TH+</sub> 3.10 V、EN 高有效、长按撤 EN、5.6 s——与原意完全一致；V<sub>TH+</sub> 上限 3.20 V 对 3.267 V 留 67 mV | C155599，**1 片** → 样机走代理 / 客供 |
| `STM6601CA2BDM6F` | 2.60 V、长按撤 EN，但窗口 1.4 s | C109022，59 片 |

封装（TDFN-12）与引脚相同，换型不改原理图。

### P2 PG 线与死锁 — 已改

原 `power-sequence` §3：PG#6 → #5 EN，同时 PG#6 ∧ PG#7 ∧ PG#4 线与 → ENSW3。开漏线与后 PG#6 与 PG#4 是**同一节点**，#5 的 EN 要等 PG#4，而 #4 由 PG#5 使能 → 互相等待，永不上电。
**改**：ENSW3 = **PG#7 ∧ PG#4**（线与），PG#6 单独一根网络只接 #5 EN。PG#4 有效已蕴含 #6、#5 均好，时序约束不变。

### P3 `TPS259474L` PGTH 未定义 — 已改

手册 SLVSFC9C Table 5-1 p5：TPS259474x 第 4 脚是 **PGTH 输入**（不是 FLT），§7.3.11 / Table 7-5：PGTH > V<sub>PGTH(R)</sub> = 1.20 V 时 PG 才释放。未接分压则 `SYS_PG` 恒低，整条链卡死。
**改**：PGTH 由 OUT（SYS）分压 **523 kΩ / 100 kΩ** → SYS 达 **7.48 V**（1.20 V × 6.23）时 PG 置高，PD 最低 9 V 档有 1.5 V 余量；16.4 V 时 PGTH 2.63 V < 绝对最大 6.5 V；SYS 侧静态 24 µA（仅开机时）。`SYS_PG` 上拉 **100 kΩ 到 3.3V_ALWAYS**。`pl-bank-plan` 里“`TPS259474L` FLT”一词作废。

## 3. 接法缺陷与改法

| # | 接口 | 问题（证据） | 改法 |
|---|---|---|---|
| 1 | `ADS7953` ch0 ← VIN 分压 | 关机时 VIN 仍在：分压 15 V 下常耗约 130 µA（超关机 10 µA 目标），且 2 V 灌进 +VA = 0 的 ADC（ads7953 §7.1 p5：输入 ≤ +VA + 0.3 V） | **ch0 改取 SYS**（eFuse 之后，关机即无）；分压不变，判 PD 档位功能不变 |
| 2 | `MCU_INT`（PA8 推挽，常电 1V8_AON）→ MIO26 | PS 断电时推高 → 违反 DS925 Table 1 / 2（V<sub>IN</sub> ≤ VCCO + 0.55 V） | **改开漏、低有效**：PA8 开漏，**10 kΩ 上拉到 1.8V_DIG**（取消 4.7 kΩ 下拉）；PS 断电时线上无源，MCU 不可能倒灌。PMU GPI0 唤醒极性随之设为低有效 |
| 3 | `PG_PU` 源阻 | 10 k / 15 k 分压戴维南 6 kΩ，多路 PG 漏电（`MPM3860` ≤ 10 µA）把高电平往 ENSW 门限压 | 改 **2.00 kΩ / 3.01 kΩ**（3.0 V，源阻 1.2 kΩ，静态 1 mA） |
| 4 | `pwr_status0–7` → HD 44 | 映射 TBD；PG 网络挂在 `PG_PU` / 常电上，先于 `VCCO_HD_3V3` 有电，直连 HD 违反 DS925 | **不接 PG 网络**，8 根球保留为 HD 3.3 V 备用；各轨状态由 `ADS7953`（全轨电压）+ `SYS_PG` 经 MCU 读。**10-09**：`pwr_status0`（W12）改作 `RF_EN` 输出，剩 7 根备用（`schematic-hierarchy-2026-10-09` §5） |
| 5 | `HD3SS3212` SEL / OEn | Rev F 删除了 SEL 内部下拉（p2、p4）；无确定电平 | VCC = 3.3V_DIG；**SEL 10 kΩ 上拉到 3.3V_DIG**（不接 PD 常电 LDO_3V3，否则关机时超 VCC + 0.5 V）；`TPS25730` PLUG_FLIP（开漏，1 = CC2 / 插反，tps25730 Table 5-1 p7）直连 SEL；SEL 高 = A → C，**C 口接连接器 TX2/RX2，B 口接 TX1/RX1**；OEn 接 GND |
| 6 | `USB3320` VDD18 | 文档只写 VDDIO；VDD18 = 0 时 VDDIO 绝对最大仅 0.7 V（Table 3-1 p9） | **VDD18 与 VDDIO 短接到 1.8V_DIG**（手册 p24 允许） |
| 7 | `USB3320` VBUS | 仅设备模式要求 R<sub>VBUS</sub> = 10 kΩ（Table 5-7）；过压保护靠芯片自身供电，关机时 C1 口 15 V 经 10 k / 内部 75 k 分到约 13 V > 6 V 绝对最大（p9） | R<sub>VBUS</sub> **10 kΩ 0402** + VBUS 脚 **约 5.6 V 稳压管到地**（基础库选型，画 06 页时定料号）；C<sub>VBUS</sub> 放连接器侧 |
| 8 | TF 卡供电 | 卡 VDD（`TPS22918` VIN）与 `TPS2116` VIN2 取自 `3V3_SSD`，而它要等 FSBL 经 MIO27 才开 → **BootROM 阶段 TF 无电，SD 启动与 SD1-LS 救砖全部失效** | **TF 两处改取 3.3V_DIG**（SW4 负载 0.66 → 约 1.06 A / 2 A，53 %）；`3V3_SSD` 只供 M.2。MIO43（`sdio1_bus_pow`）下拉改 **10 kΩ 上拉到 1.8V_DIG**：BootROM 未驱动时卡默认有电，控制器仍可拉低做 UHS 断电重启 |
| 9 | M.2 卡 REFCLK | `9FGV0241` 两路都给了 PS（PCIe Ref Clk0、USB Ref Clk2），卡侧无 100 MHz（M.2 r1.0 Table 16：PERST# 释放前 REFCLK 须稳定） | **PCIe 与 USB0 共用 Ref Clk0**（DIF0 → `PS_MGTREFCLK0`），**DIF1 → M.2 REFCLKp/n**（LP-HCSL 直连卡，不加 AC 电容）。PS8 已按此在 Vivado 2025.2 复验（§6）。OE1# 接 GND（常开）。**10-10 改**：OE1# 由 MIO30 驱动、10 kΩ 上拉 1.8V_DIG 默认停钟，满足 M.2 r1.0 §3.1.3.2.1“设备上电前参考钟 parked” |
| 10 | M.2 `PERST#` / `CLKREQ#` | MIO31 1.8 V 驱动 3.3 V 边带；`CLKREQ#` 10 kΩ 上拉到 1.8V_DIG，`3V3_SSD` 关断时倒灌 SSD | `PERST#`：第 4 颗 **`SN74LVC1T45DBVR`**（VCCA = 1.8V_DIG，VCCB = `3V3_SSD`，DIR 高；B 侧 10 kΩ 下拉 = 复位态；任一侧断电输出高阻）。`CLKREQ#`：**不接 MIO**，10 kΩ 上拉到 `3V3_SSD`（不做 CLKREQ# 时钟门控；PS PCIe 为 base 2.1，无 L1 PM Substates）；MIO30 释放后 10-10 改作 9FGV OE1# |
| 11 | F9P 天线馈电 | `TPS2552-1` 限流 110–150 mA 由 F9P `VCC_RF` 供电，而 `VCC_RF` **运行最大 50 mA**（ZED-F9P Table 15；300 mA 是 Table 14 绝对最大） | **`TPS2552` IN 改接 3.3V_DIG**，`VCC_RF` 悬空；天线偏置 3.3 V。EN̅ ← F9P `ANT_OFF`（高 = 关，100 kΩ 上拉到 F9P 3.0 V，默认关），FAULT̅ → F9P `ANT_SHORT_N`（10 kΩ 上拉到 F9P 3.0 V）。PL 侧 `gnss_ant_off_drv` / `gnss_ant_short` / `gnss_ant_open` **释放**，不再与 F9P 抢驱动。10-08 核：`TPS2552` EN V<sub>IH</sub> 1.1 V / V<sub>IL</sub> 0.66 V 固定门限 |
| 12 | 9009 在 `RF_EN` 前被 PL 倒灌 | 9009 逻辑脚绝对最大 VDD_INTERFACE + 0.3 V（ADRV9009 Table 3 p16），`RF_EN` 前接口电源为 0 | HDL：`RF_EN` 前 SYNC LVDS 输出用 **OBUFTDS 三态**，SPI / GPIO / ENABLE 全部驱动低或三态；`spi_csn_adrv9009` 上拉改接 **9009 VDD_INTERFACE 所在轨**（不接 1.8V_DIG）。共享的 SCLK / MOSI 同样在 `RF_EN` 前保持低 |
| 13 | GTH `MGTREFCLK0` / 9009 DEV_CLK 输出标准 | `pl-bank-plan` §4.1 写 “AD9528 HSTL”，HSTL 摆幅超 DS925 Table 97 V<sub>IDIFF</sub> ≤ 2000 mV 与 9009 DEV_CLK 2 V p-p 上限 | **全部统一 LVDS**；GTH refclk 两腿各 **10 nF** AC 耦合；DEV_CLK 按 UG-1295 100 Ω + 100 nF |
| 14 | `AD9528` VCXO 输入模式（固件） | no-OS 默认差分输入，硬件为脚 11 单端 3.3 V CMOS；差分模式下单脚限 1.8 V（手册 Table 4 p6） | 固件：寄存器 **0x0108 bit0 = bit1 = 0**（单端 CMOS，手册 p55）；写进固件契约 |

另有两项仅改文字：`ML414H` 充电区间按手册 p4 为 **2.7–3.1 V**（推荐 3.1 V；`BAT54J` + 1 kΩ 从 3.0 V 充，约 2.7 V，在区间内）；`SN74LVC2G17` 第二输入若 ZED-F9P-15B 无 TIMEPULSE2 脚则 **10 kΩ 接地**（15B 手册入库后确认）。

## 4. 未定义项的默认处理（画图时按此落，手册依据见工作稿）

**01 页**
- `TPS25730` ×2：`FAULT_IN` 10 kΩ 上拉到本口 LDO_3V3（0 = 断开，不可悬空）；`CAP_MIS`、`PLUG_EVENT`、`DBG_ACC` 悬空（MCU 经 I²C 读 Mismatch）；C2 口 `PLUG_FLIP` 悬空。
- `TPD2S300` ×2：VM 短接 VPWR（不用 VCONN，p27）；FLT 悬空。
- `STM6601`：PBOUT、VCCLO 悬空；RST 悬空（P1 选 C 档后长按直接撤 EN）。
- `TPS70918` EN 悬空（内部上拉即开）。`TPS3808` 已定。
- `TUSB1044`（DNP）：控制脚按手册默认留 0 Ω / DNP 位，CTL0 内部下拉 = USB3 关，贴片时再定。
- MCU `VIN_SENSE`：**2.00 MΩ / 200 kΩ + 100 nF**（16.4 V → 1.49 V，常耗 7 µA）。
- MCU 的 PS I2C0：上拉在 1.8V_DIG（PS 侧）；PS 断电时总线为低，MCU 固件须在 `PS_PG` 低时关闭 I2C1 从机、不当作总线故障。

**02 / 03 页**
- `TPS65400` RST_N 接 VDDD（p57）；PGOOD / SSx / SDA / SCL / I2CALERT / CLK_OUT 悬空。
- `TPS62913` ×3、`TPS62916` 的 PG：47 kΩ 上拉到 `PG_PU`；`TPS62913` #2 EN 的 RC：100 kΩ + 100 nF（10 ms）。
- `ADS7953`：+VA = 3.3V_DIG，**+VBD = `VCCO_HD_3V3`**（与 HD 44 同轨，避免 SDO 倒灌）；GPIO0–3 各 10 kΩ 到地；CS 10 kΩ 上拉到 `VCCO_HD_3V3`。

**04 页（时钟，画时定，`schematic-readiness` §3.2）**
- `AD9545` → `AD9528` REFA：HCSL 直连时共模约 0.375 V，低于 AD9528 REFA 输入共模下限 0.4 V → **两腿 0.1 µF AC 耦合**，由 AD9528 内部偏置（0.6–0.8 V）重建共模；AD9545 侧按所选输出模式加源端负载（HCSL 每腿 50 Ω 到地）。
- `AD9545` M0–M6 上电配置（**10-08 核定**，手册 p150 / Table 67 / Table 68、p37 脚表）：

  | 脚 | 内部 | 外接 | 上电值 / 作用 |
  |---|---|---|---|
  | M0、M1、M2 | 无 | 100 kΩ 到地 | 0（上电无功能，手册要求外接电阻定态；同时接 PL bank 64） |
  | M3 | 100 kΩ 下拉 | 100 kΩ 到地 | 0 = 不从 EEPROM 加载（接 PL，加外部电阻保证确定） |
  | M4 | 100 kΩ 下拉 | **4.7 kΩ 到 VDDIOB（1.8V_DIG）** | 1 = I²C；分压 1.72 V ≥ V<sub>IH</sub> 1.4 V（VDDIOB − 0.4） |
  | M5（SDO/M5） | 无 | 100 kΩ 到地 | 0 |
  | M6（CSB/M6） | **10 kΩ 上拉** | 不接 | 1（外接 100 kΩ 下拉压不住内部 10 kΩ，故顺其为 1） |

  → I²C 地址 **0x4A**（Table 68：M6 = 1、M5 = 0、M4 = 1），与 `sensor-selection` §3 原定一致，不撞 TMP1075 0x4C–0x4F。RESETB 内部 100 kΩ 上拉，留测试点；配置电平在 RESETB 上升沿 / POR 结束时锁存（Table 22：电源 > 80 % 后 25 ms）。`PUDC_B` = 高，PL 配置前 bank 64 高阻无上拉，不干扰 M0–M3；配置完成前 POR 早已结束。
- `AD9545` I/O 电源：SCL / SDA 绝对最大 VDDIOA + 0.5 V、M0–M4 为 VDDIOB + 0.5 V，而 I²C 上拉与 M0–M3 的 FPGA 端都在 1.8V_DIG，`1.8V_AD9545` 与它先后不定 → **VDDIOA / VDDIOB 改接 1.8V_DIG**，VDD 仍用 `1.8V_AD9545`。**10-08 核实**：手册无电源先后要求，脚表 p37 / p38 写明 1.8 V 时 VDDIOA / VDDIOB“可接 VDD 电源”；POR 在全部电源 > 80 % 后 25 ms 才释放，VDDIO 先上不影响启动。
- `AD9528`：REFB 旁路不贴时两脚各 0.1 µF 到地（不悬空）；SYSREF_IN（70/71）不用，同样处理；REF_SEL 10 kΩ 到地（选 REFA）。
- `AD9528` → 9009 `SYSREF_IN±` / `REF_CLK_IN±`：DC 耦合 LVDS（共模 0.955–1.545 V 在 9009 825–1675 mV 范围内），**不加外部 100 Ω**（9009 内部已有终端，外加成双终端）。
- `9FGV0241`：OE0# / OE1# 接 GND；vSADR/REF1.8 与 SMBus 脚按手册默认（REF 输出 25 MHz 不用则悬空）；`PS_MGTREFCLK` AC 电容 **10 nF**（DS925 Table 57）。
- `VCC1-H3D`：E/D 接 VDD（同 1.8V_DIG，同时上电，满足“E/D 不得先于 VDD”）。**10-10** Y0404 改 YXC `OT201633.3333MJBA4SL`：OE（脚 1）同样接 1.8V_DIG，OE 高 ≥ 70 % VDD 使能。
- VCXO `CVHD-950X`（3P3V_VCXO，3V6 PG 后即上电）→ `AD9528` VCXO_IN（3P3V_CLK1，`RF_EN` 后才上电）：`RF_EN` 之前 3.3 V CMOS 一直经 VCXO_IN ESD 倒灌未上电的 AD9528 → **3P3V_VCXO EN 改跟 1P3_RF PG**，与 3P3V_CLK1 同时上电（VCXO 无预热要求，只服务 AD9528）。
- JESD SERDES AC 电容 0.01 µF（ADI 样板）；GTH TX 摆幅寄存器限制在 9009 接收 ≤ 750 mV。

**06 / 11 / 12 页**
- `USB3320`：REFSEL[2:0] = **111**（三脚接 VDDIO，Table 5-10）；ID 悬空（B 设备）；CPEN、XO 悬空；ULPI 所在 bank 502 VCCO = 1.8V_DIG 与 VDDIO 同轨。
- QSPI ×2：CS# 10 kΩ 上拉、WP# / HOLD# 由 x4 模式占用不另上拉（以 `ps-mio-plan` 为准，`qspi-nor-selection` 旧值作废）。
- ZED-F9P 未用脚：EXTINT、TX_READY、UART2、I²C、USB（V_USB 接地）按集成手册悬空 / 接地；V_BCKP 加 **4.7 µF**（≥ 2 µF）。`RESET_N` / `SAFEBOOT_N` 栅极统一由 **HD 44**（与逐球表一致，MIO 方案作废）。
- `ISM330DHCX` SDx / SCx 接 GND（Table 1 p9）。传感器（SHT40、ISM330、TMP1075 ×3）供电统一 **1.8V_DIG**，与 I2C0 上拉同轨。
- `SK6805` DIN：B 侧 100 kΩ 下拉（3.3 V 未起时不悬空）。风扇 TACH：台达手册未给内部上拉，按开漏处理，若实测有 5 V 上拉则在 MCU 侧串 10 kΩ + 钳位。
- 屏：Q2 栅极 100 kΩ 下拉；接口模式见 §5。

## 5. 仍待外部输入 / 首板确认

| 项 | 依赖 | 处置 |
|---|---|---|
| ~~屏接口 QSPI 还是 4 线 SPI~~ | ✅ 10-08 闭合 | QSPI：D0 = RD_SDI、D1 = DCX_RS、D2 = DB0、D3 = DB1（`amoled-power-sgm3833` §3.1）；4 线 SPI 回退只改 IM 电阻。原“QSPI 时 DCX 接 VSSI”作废——QSPI 下 DCX_RS 就是 D1 |
| HP 64 → RM67162：V<sub>IH</sub> 0.8 × VDDI = 1.44 V vs LVCMOS18 V<sub>OH</sub> 保证值 1.35 V（8 mA 负载） | 实际 CMOS 负载 µA 级，V<sub>OH</sub> ≈ VCCO | 驱动强度设 4 mA；首板量 |
| `VCC1-H3D` 边沿（10-10 改 `OT201633.3333MJBA4SL`，YSO110TR 同为 ≤ 4 ns）：手册 ≤ 4 ns（15 pF），DS925 PS_REF_CLK ≤ 2.22 ns（20–80 %） | 实际负载 < 5 pF | 首板量 20–80 % 边沿；不达标换更快的 1.8 V 33.333 MHz 晶振 |
| FPGA LVDS → 9009 SYNCIN：最坏共模下低端 0.773 V < 0.825 V | ADI 参考设计同样直连 | 首板量；必要时 SYNC 改 AC 耦合 |
| `OT322524MJBA4SL`、`LIS2MDL`、ZED-F9P-15B 手册未入库 | 下载 | 入库后复核输出电平 / TIMEPULSE2 |

## 6. 已改文件与验证

- `power-sequence-2026-10-07.md`：P2、P3、`PG_PU` 阻值、TF / M.2 供电拆分、3P3V_VCXO 使能源。
- `pwr-stm6601-tps25947-2026-09-24.md`：P1 标注阻塞、PGTH 分压。
- `power-architecture-2026-09-22.md` §4：ch0 改 SYS。
- `supervisor-mcu-2026-10-08.md`：`MCU_INT` 开漏低有效、`VIN_SENSE` 阻值、I2C 从机门控。
- `small-parts-lock-2026-10-07.md`：天线馈电、`SN74LVC1T45` ×4（`PERST#`）。
- `sd-levelshift-gbe-2026-10-06.md`：TF 供电改 3.3V_DIG、MIO43 上拉。
- `m2-socket-2026-10-07.md` / `gtr-refclk-9fgv0241-2026-09-24.md`：卡侧 REFCLK、边带电平。
- `hardware/pinout/pascal_pl_pins.csv`：`pwr_status`、`gnss_ant_*` 注释改为保留。
- `firmware/hdl/ps8/ps8_config.tcl` / `ps8_bd.tcl` / `ps8_props.txt` / `README.md`：USB0 `Ref Clk2` → `Ref Clk0`。Vivado 2025.2 批处理重跑（输出在 `D:\pascal-build\ps8-refclk0\`）：`validate_bd_design` **通过**，回读 `PSU__USB0__REF_CLK_SEL` = `PSU__PCIE__REF_CLK_SEL` = `Ref Clk0`，均 100 MHz。
- `small-parts-lock` §6.2 / §6.3、`usb-ulpi-ss-protect`、`pl-bank-plan`、`schematic-readiness-2026-10-08`、`unlocked-items-audit`、索引（`specs/README`、`CATALOG`、`datasheet/README`）；`.pcba-workflow/sourcing-lock.csv`（`SN74LVC1T45` ×4）。
