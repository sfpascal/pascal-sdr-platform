# 原理图层次与模块接口约定（2026-10-09）

> **状态：现行。** 用户 10-09 要求"原理图模块化绘制，要有个总图，子图在总图各个模块下"。本文是 KiCad 工程 `hardware/kicad/pascal-sdr-min/` 的层次结构和跨页接口约定。分页内容沿用 [`schematic-readiness-2026-10-09.md`](schematic-readiness-2026-10-09.md)，并取代 [`schematic-readiness-2026-10-01.md`](schematic-readiness-2026-10-01.md) §5 的"根图直挂 01–14"结构。

## 1. 层次

三层结构：总图（A2）→ 模块图（A3）→ 页图（A3）。

```
pascal-sdr-min.kicad_sch        00 总图：6 个模块框 + 模块间总线 + 接口表 + 电源轨清单
├─ M1_power.kicad_sch           M1 电源        → 01 Type-C / PD / 口级 ESD，01b Nano-Fit / eFuse / 常电 / 开关机，01c 监管 MCU，02 数字中间轨 TPS65400，02b 核电 / GTH / 监测，03 射频 / 时钟电源
├─ M2_clock.kicad_sch           M2 时钟        → 04 时钟
├─ M3_mpsoc.kicad_sch           M3 MPSoC       → 05 电源球 / 配置，05b PL IO bank，06 PS MIO，07 LPDDR4，08 GTH / GTR
├─ M4_rf.kicad_sch              M4 射频        → 09 ADRV9009 数字，10 ADRV9009 射频
├─ M5_periph.kicad_sch          M5 外设        → 11 GNSS / 铷钟口，12 人机 / 传感，13 存储 / M.2 / B2B
└─ M6_mech.kicad_sch            M6 机械        → 14 机械
```

- **新增 05b 页**：XAZU4EV 的 PL IO 单元（HP 64/65/66、HD 43–46）单独成页。05 页只放电源球和配置，否则一张 A3 放不下。
- **01 页拆成 01 / 01b / 01c**（10-09 画图时）：两路 TPS25730 + 口级保护已占满一张 A3。01b = `01b_vin_efuse.kicad_sch`，01c = `01c_supervisor_mcu.kicad_sch`。
- **02 页拆成 02 / 02b**（10-09）：02 = `TPS65400` 四路中间轨；02b = `MPM3860` + `TPS82085` ×7 + `TPS72012` + `TPS22918` + `ADS7953`/`REF3425`。跨页 `PG_CORE.ENSW3` = PG#7 ∧ PG#4。
- **03 页**（10-09 起画）：`TPS62916` 1P3_RF + 9009 磁珠；`TPS62913` ×3；`NCV59744` ×6。
- 页号用字符串：`00`、`M1`–`M6`、`01`–`14`、`01b`、`01c`、`02b`、`05b`。
- 页图文件名保持不变（`01_power_entry.kicad_sch` …），旧链接不失效。

## 2. 连接规则

- **电源轨不走层次端口**：一律用全局电源符号（`3.3V_ALWAYS`、`1V8_AON`、`VCCINT` …），名称以 [`power-tree-and-sequence-2026-10-08.html`](power-tree-and-sequence-2026-10-08.html) 为准。总图只列清单，不画连线。
- **信号走层次总线**：每条总线在用到它的每个文件里都定义同名 `bus_alias`。端口和标签写成 `NAME{NAME}`，网络名为 `NAME.MEMBER`（例如 `PWRCTL.RF_EN`）。
- **页内接法**：在线上放本地标签 `NAME.MEMBER` 即可连到总线成员，不需要画总线入口（10-09 已用网表验证）。
- **单网络**（`SYS_PG`、`ILM`、`EN_SYS_N`、`GNSS_PPS`、`RB_10M`）直接用层次标签，不包成总线。
- **同模块内的跨页连接**也经过模块图，不用全局标签，保证每条跨页信号都能在总图上找到出处。
- **新增跨页信号**：先改 `hardware/kicad/tools/frame_data.py`，再重新生成框架，不要在图上手加层次端口。

## 3. 跨页总线表

由 `frame_data.py` 导出（共 31 条，方向是页内层次标签的类型）。各页实际用到哪些成员见 `frame_data.USES`，页上标签旁会注明。

| 总线 | 成员 | 页（方向） | 模块 |
|---|---|---|---|
| `I2C0` | 2：`SCL` `SDA` | 06（双向）、01c（双向）、04（双向）、12（双向） | M3 / M1 / M2 / M5 |
| `PWRCTL` | 11：`PSHOLD` `PB_INT_N` `MCU_INT` `POR_MR_N` `SSD_PWR_EN` `OCXO_EN` `RF_EN` `PS_MODE0` `PS_MODE1` `PS_MODE2` `PS_MODE3` | 01b（双向，`PSHOLD` `PB_INT_N`）、01c（双向，`MCU_INT` `POR_MR_N` `PS_MODE0–3`）、03（入）、05（双向）、05b（出）、06（双向） | M1 / M3 |
| `PD_I2C` | 4：`C1_SCL` `C1_SDA` `C2_SCL` `C2_SDA` | 01（双向）、01c（双向） | M1 |
| `EN_SYS_N` | 单网络 | 01c（出）、01b（入） | M1 |
| `ADC_SPI` | 4：`CSN` `SCLK` `SDI` `SDO` | 02（双向）、05b（双向） | M1 / M3 |
| `USB_C1` | 12：`DP` `DN` `VBUS` `SSTX1_P` `SSTX1_N` `SSRX1_P` `SSRX1_N` `SSTX2_P` `SSTX2_N` `SSRX2_P` `SSRX2_N` `PLUG_FLIP` | 01（双向）、06（双向）、08（双向） | M1 / M3 |
| ~~`USB_C2`~~ | 10-09 删除：rev A 的 C2 SS 脚 NC，`TUSB1044` 岛 DNP 且不接线；启用 C2 USB3 时再恢复 | — | — |
| `SUPV` | 3：`FAN_PWM` `FAN_TACH` `PWR_KEY` | 01b（入，`PWR_KEY`）、01c（双向）、12（双向） | M1 / M5 |
| `ADRV_SPI` | 5：`SCLK` `MOSI` `MISO` `CS_ADRV` `CS_9528` | 05b（双向）、09（双向）、04（双向） | M3 / M4 / M2 |
| `CLK_CTL` | 8：`AD9528_RESET_B` `AD9528_SYSREF_REQ` `AD9528_STATUS0` `AD9528_STATUS1` `AD9545_M0` `AD9545_M1` `AD9545_M2` `AD9545_M3` | 05b（双向）、04（双向） | M3 / M2 |
| `REFCLK` | 9：`GTH0_P` `GTH0_N` `GTH1_P` `GTH1_N` `FSYSREF_P` `FSYSREF_N` `PS_REF_CLK` `GTR0_P` `GTR0_N` | 04（出）、08（入）、05b（入）、05（入） | M2 / M3 |
| `DEVCLK` | 4：`DEV_CLK_P` `DEV_CLK_N` `SYSREF_P` `SYSREF_N` | 04（出）、09（入） | M2 / M4 |
| `JESD` | 16：`TX0_P` … `TX3_N`、`RX0_P` … `RX3_N` | 08（双向）、09（双向） | M3 / M4 |
| `JSYNC` | 8：`TX_SYNC_P` `TX_SYNC_N` `TX_SYNC1_P` `TX_SYNC1_N` `RX_SYNC_P` `RX_SYNC_N` `ORX_SYNC_P` `ORX_SYNC_N` | 05b（双向）、09（双向） | M3 / M4 |
| `ADRV_CTL` | 7：`RESET_B` `GPINT` `TEST` `TX1_EN` `TX2_EN` `RX1_EN` `RX2_EN` | 05b（双向）、09（双向） | M3 / M4 |
| `ADRV_GPIO` | 19：`GPIO00` … `GPIO18` | 05b（双向）、09（双向） | M3 / M4 |
| `GNSS` | 5：`UART_TX` `UART_RX` `RESET_N` `SAFEBOOT_N` `TIMEPULSE2`（10-09 删 `ANT_*`：天线监控留在 F9P↔TPS2552 本地，PL 侧 NC，见 io-interface-audit §3 #11；`RESET_N` / `SAFEBOOT_N` 为 PL 高有效驱动，经 Si2302 拉低 F9P） | 06（双向）、05b（双向）、11（双向） | M3 / M5 |
| `UART0` | 2：`TX` `RX`（10-09 新增，取代 05/06 页同名全局标签） | 05（双向）、06（双向） | M3 |
| `GNSS_PPS` | 单网络 | 11（出）、04（入）、05b（入） | M5 / M2 / M3 |
| `RB_10M` | 单网络 | 11（出）、04（入） | M5 / M2 |
| `LCD` | 10：`SCLK` `CSN` `D0` `D1` `D2` `D3` `RESET_N` `TE` `SWIRE` `OL_EN` | 05b（双向）、12（双向） | M3 / M5 |
| `IMU` | 6：`CSN` `SCK` `SDI` `SDO` `INT1` `INT2` | 05b（双向）、12（双向） | M3 / M5 |
| `HMI_IO` | 5：`LED_DIN` `USER_KEY_N` `RST_KEY_N` `TEMP_ALERT_N` `RTC_INT_N` | 12（双向）、05b（双向）、06（双向）、05（双向） | M5 / M3 |
| `PCIE` | 8：`TX0_P` `TX0_N` `TX1_P` `TX1_N` `RX0_P` `RX0_N` `RX1_P` `RX1_N` | 08（双向）、13（双向） | M3 / M5 |
| `M2` | 4：`PERST_N` `REFCLK_P` `REFCLK_N` `REFCLK_OE_N`（10-09 去掉 `CLKREQ_N`，改为 13 页本地上拉；10-10 加 `REFCLK_OE_N`：06 页 MIO30 → 04 页 9FGV OE1#） | 06（双向）、04（双向）、13（双向） | M3 / M2 / M5 |
| `B2B_HP66` | 28：`L1P` `L1N` … `L12N`、`L16P` `L16N` `L17P` `L17N` | 05b（双向）、13（双向） | M3 / M5 |
| `B2B_HD45` | 24：`L1P` `L1N` … `L12N` | 05b（双向）、13（双向） | M3 / M5 |
| `B2B_HD46` | 12：`L1P` `L1N` … `L6N` | 05b（双向）、13（双向） | M3 / M5 |
| `RGMII` | 14：`RXC` `RX_CTL` `RXD0`–`RXD3` `TXC` `TX_CTL` `TXD0`–`TXD3` `MDC` `MDIO` | 05b（双向）、13（双向） | M3 / M5 |
| `GTR3` | 6：`TX_P` `TX_N` `RX_P` `RX_N` `REFCLK_P` `REFCLK_N` | 08（双向）、13（双向） | M3 / M5 |
| `SYS_PG` | 单网络 | 01b（出）、02（入）、03（入）、12（入）（10-09 去掉 02b：该页不用） | M1 / M5 |
| `ILM` | 单网络 | 01b（出）、02b（入，ADS7953 ch15） | M1 |
| `PG_CORE` | 1：`ENSW3` | 02b（出，PG#7 ∧ PG#4）、02（入 → TPS65400 ENSW3） | M1 |
| `ADC_SPI` | 4：`CSN` `SCLK` `SDI` `SDO` | 02b（双向）、05b（双向） | M1 / M3 |

- `SUPV` 不含 `FAN_EN`：10-09 风扇开关 `TPS22918` 的 ON 改接 `SYS_PG`（所以 `SYS_PG` 要到 12 页），PA2 改作状态灯（[`supervisor-mcu-2026-10-08.md`](supervisor-mcu-2026-10-08.md) §3.1）。
- `B2B_*` 成员名沿用逐球表里的 `df40_*` 端口编号（连接器已从 DF40 换成 FX23L）。

## 4. 生成与自检

工具在 `hardware/kicad/tools/`，用法见 [`hardware/kicad/README.md`](../../hardware/kicad/README.md)。

- `gen_frame.py --out hardware/kicad/pascal-sdr-min`：生成总图、模块图和页框（标题、待画清单、层次标签），并更新 `.kicad_pro` 的图纸列表。**页图里一旦放了符号就拒绝覆盖**，除非加 `--force`；例外是 `tools/pages/` 生成的页（标题栏注释带生成标记），每次都重新生成。
- `selftest.py <临时目录>`：在每个总线成员上挂测试电阻，导出网表，检查每个成员是否恰好连通预期的页。10-09 结果：245 个跨页网络，0 问题；拆页后 250 个，0 问题。
- ERC：空页阶段有约 29 个 `label_dangling` 和 11 个 `unconnected_wire_endpoint`，都是页内标签还没接器件造成的，画图后应清零。

## 5. 未决

- ~~`RF_EN` 球位未分配~~ **10-09 用户确认**：`RF_EN` = W12（`IO_L11P_AD9P_44`，原备用 `pwr_status0`，HD 3.3 V，`DRIVE 8`、`SLEW SLOW`）。已回写 `gen_io_plan.py`、`pascal_pl_pins.csv` / `.xdc`，并重新生成 `firmware/hdl/pl/pascal_top.v`（之后 inout 口的 EMIO 编号后移一位，只影响点灯验证工程）。`PUDC_B` 高电平，PL 配置前 HD 脚高阻无上拉，由 03 页 TPS62916 EN 的 100 kΩ 下拉保持关断；`VCCO_HD_3V3` 断电时 EN 为低，不会倒灌 bank 44。
- ~~01 页 Option A 控制脚~~ 10-09 已画（01b 页：RETRY 22 nF、SHDN 100k 接输入、FAULT 悬空、LM74700 EN 接 ANODE）。~~`AD9528` OUTn~~ 10-09 已定（OUT0/5/6/12，见 04 页）。21 路反馈电阻仍属首板标定项，见 `schematic-readiness-2026-10-09` §3。
