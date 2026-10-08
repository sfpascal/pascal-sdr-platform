# 硬件设计未锁定项总表（2026-10-07）

范围：`handheld-terminal-min-system.md` §11 / §13、[`schematic-readiness-2026-10-01.md`](schematic-readiness-2026-10-01.md)、[`kicad-library-readiness-2026-10-01.md`](kicad-library-readiness-2026-10-01.md) 与 10-01 之后各专题文档的 Gate 表，按 2026-10-07 实际状态重新核对。仓库现状：KiCad 15 页原理图**均为空页**；~~无 Vivado I/O 规划工程、无 XPE~~（10-07 已补，见 §1 #1 / #3）、~~无 `.pcba-workflow/sourcing-lock.csv`~~（10-07 已建，见 §4 / §6）、~~无上电时序文档~~（10-07 已补，见 §1 #2）。

> **10-08 第三轮（全芯片接口审计）**：D1 闭合（`SN74AXC4T774RSVR` ×2 + `74LVC1G125GW,125`）。新增阻塞项 **`STM6601` 订货码**（`AQ2B` 开机门限 3.30 V 不低于 3.3V_ALWAYS），**同日用户定 `STM6601CM2DDM6F`，已闭合**（嘉立创仅 1 片，代理采购客供）；其余 16 项缺陷改法已回写，见 [`io-interface-audit-2026-10-08.md`](io-interface-audit-2026-10-08.md)。`SN74LVC1T45` 数量 3 → 4（M.2 `PERST#`）。
>
> **10-08 原理图就绪度复评**（[`schematic-readiness-2026-10-08.md`](schematic-readiness-2026-10-08.md)）：逐项回手册核对后，发现 **3 个跨电压域缺陷**：D1 `AD9528` SPI / 控制脚 3.3 V 直连 HP 1.8 V；D2 PPS 3.3 V 直进 `AD9545` REF（绝对最大 2.3 V）；D3 铷钟输入幅度超 `AD9545` 工作范围。另有 **5 个定义缺口**：`ADS7953` 外部基准未选且通道表过时、时钟芯片 OUTn 分配、lane 数文档冲突、反馈电阻、屏 QSPI 脚位。04 / 09 页待 D1–D3 改完再画，其余页可开画。§2 中“铷钟输入口”“TIMEPULSE 缓冲”两行的 ✅ 因此降级。
>
> **10-08 第二轮**：D3 按用户选定的差分 + 巴伦方案闭合（`ADT1-1+`）；D2 分压写入锁料文档并定到 REFB；`ADS7953` 基准锁 `REF3425IDBVR`、通道表重排。04 页可开画（OUTn 分配边画边定）；剩 **D1**（`AD9528` 侧电平转换未锁料）挡 09 页。
>
> **10-07 第二轮更新**：§2 小器件全部闭合（[`small-parts-lock-2026-10-07.md`](small-parts-lock-2026-10-07.md)），§3 连接器闭合（[`connectors-fpc-b2b-fan-2026-10-07.md`](connectors-fpc-b2b-fan-2026-10-07.md)），上电时序已出（[`power-sequence-2026-10-07.md`](power-sequence-2026-10-07.md)）。`PS_POR_B` 监控器按用户指示留空待议；屏蔽罩 / 导热垫 / 散热片本轮不考虑。

## 0. 结论

| 类别 | 状态 |
|---|---|
| 主芯片、电源主链、时钟链、射频链、USB、启动、TF、按键、Type-C 座、射频座 | **已锁** |
| 挡全面连线的**设计输入**（引脚规划、上电时序、XPE） | **10-07 全部完成**；仅 `PS_POR_B` 监控器 MPN 待议 |
| 小器件（LDO / 电平转换 / 比较器 / 晶体 / MOSFET / 磁珠 / 电感） | ✅ **10-07 全部锁定**（比较器 / 分流放大器取消，改用 eFuse 内置保护） |
| 连接器 | ✅ M.2 TE `1-2199230-5`；屏 33P `FH26W-33S-0.3SHW(60)`；扩展 B2B `FX23L-60S-0.5SV` / `-60P-0.5SV12` ×2（左右各一，共 120 芯，12 mm，含 PS-GTR Lane3 高速口）；风扇座 `Molex 53261-0471`（台达 4 线 / PicoBlade 1.25 mm，5 V / 0.5 A） |
| 需用户拍板 | 6 项（§5；HD 电压、触摸已定） |
| 订货 / 库存确认 | 器件已选、订货号或库存待确认，约 10 项 |

## 1. P0：挡原理图全面连线（设计输入，不是选料）

| # | 项 | 现状 | 输出 |
|---|---|---|---|
| 1 | **MPSoC 逐脚 / bank 规划** | **PL bank 级已定**（[`pl-bank-plan-2026-10-07.md`](pl-bank-plan-2026-10-07.md)：65 = 9009/AD9528，64 = 屏/IMU/AD9545，66 → J1301、45 + 46（L1–L6）→ J1302，44 = 板载 3.3 V）；**PL 逐球 v3 已出**（`hardware/pinout/`，Vivado DRC 0 违例 / SSN 通过）；**MIO 表**见 [`ps-mio-plan-2026-10-07.md`](ps-mio-plan-2026-10-07.md)，✅ PS8 已 validate（10-07，`firmware/hdl/ps8/`）；✅ PS8 + 全部 PL 引脚 + GTH 布线通过（[`pl-build-power-2026-10-07.md`](pl-build-power-2026-10-07.md)） | — |
| 1a | ↳ ~~HD bank 是否设 3.3 V~~ | ✅ **3.3 V 已锁（10-07）**；HP = 1.8 V | 风扇省转换；F9P UART 仍需转换（F9P VCC 3.0 V）；SK6805 仍需 → 5 V |
| 1b | ↳ GTH Quad 224 ↔ 9009 lane / 极性 / REFCLK | ✅ 默认 RX0–3 ← SERDOUT A–D、TX0–3 → SERDIN A–D、`MGTREFCLK0` 接 AD9528（`pl-bank-plan` §7.1；lane 顺序与极性允许布线时调换） | 08 页表格 |
| 1c | ↳ PS-GTR：GTR0/1 → M.2、GTR2 → USB3、参考钟脚 | ✅ PS8 已 validate（Ref Clk0 / Ref Clk2 = 100 MHz）；**GTR3 → 扩展 B2B J1302**（10-07，[`connectors`](connectors-fpc-b2b-fan-2026-10-07.md) §2.4） | 同上 |
| 1d | ↳ 扩展 B2B 的 RGMII（G2：EMIO → PL GMII-to-RGMII）所在 HP bank | ✅ **bank 66**（RXC 进 GC 对，10-07） | 引脚表 |
| 2 | ~~**上电 / 掉电时序 + EN / PG 链**~~ | ✅ **10-07**：纯硬件 EN / PG 链，不依赖 `TPS65400` PMBus；PG 统一上拉到 5V_DIG 分压的 `PG_PU` 3.0 V（`MPM3860` PG ≤ 4 V、ENSW ≤ VDDD） | [`power-sequence-2026-10-07.md`](power-sequence-2026-10-07.md) |
| 2a | ↳ ~~`PS_POR_B` 监控器~~ | ✅ **10-08 锁 `TPS3808G01DBVR`**（测 1.1 V，MR 接监管 MCU） | [`supervisor-mcu-2026-10-08.md`](supervisor-mcu-2026-10-08.md) §5.1 |
| 3 | ~~**XPE 复核**~~ | ✅ **10-07 用 Vivado `report_power` 复核**（routed，`-1Q`，50 °C）：片上 4.15 / 4.78 W；PSINTFP + DDR 最坏 1.97 A < 2.7 A → `TPS82085` #5 不改；VCU 0.30 A、MGTAVTT 0.45 A、PSPLL 0.10 A 上调。完整 PL HDL 后复跑 | [`pl-build-power-2026-10-07.md`](pl-build-power-2026-10-07.md) |

## 2. 无料号的小器件

> ✅ **10-07 全部闭合**，料号、嘉立创编号与计算见 [`small-parts-lock-2026-10-07.md`](small-parts-lock-2026-10-07.md)。下表保留原条目，右列为结论。

| 页 | 器件 | 备注 |
|---|---|---|
| 01 | ~~汇流后 OVP / UVLO / OCP 比较器~~ | ✅ 取消：`TPS259474L` OVLO（2.49 MΩ / 196 kΩ → 16.4 V）+ EN/UVLO（1.00 MΩ / 174 kΩ → 8.1 V）+ 内部限流 |
| 01 | ~~总电流分流放大器 + 采样电阻（ADS7953 ch15）~~ | ✅ 取消：`ILM` 182 µA/A 经 1 kΩ 直接进 ch15（0.121 V/A） |
| 01 | ~~`PSHOLD` 1.8 → 3.3 V 非反相转换~~ | **取消（10-07）**：STM6601 `PSHOLD` VIH ≥ 1.05 V，MIO22 直驱 |
| 01 | **监管 MCU（10-08 新增）** | **10-08 锁定** `STM32G071EBY6TR`（WLCSP-25）+ `TPS70918DBVR`；已取代 `CVS-04TB` 拨码；10-08 引脚核验完成，`PS_POR_B` 监控器锁 `TPS3808G01DBVR`。剩余：固件。布线就绪度见 [`pcb-readiness-audit-2026-10-08.md`](pcb-readiness-audit-2026-10-08.md)（[`supervisor-mcu-2026-10-08.md`](supervisor-mcu-2026-10-08.md)） |
| 01 | `TPS25730D` 范围模式“取最高功率 PDO”行为 + strap 码值 | ✅ **10-07 已核**：取共同最高功率合约，MPN 不换；strap 1/5/3/1；27 脚接 GND 兼容 `TPS25730A`；新增 `CAP_MIS` ×2 → PS GPIO（[`tps25730-strap-eval-2026-10-07.md`](tps25730-strap-eval-2026-10-07.md)） |
| 02 | `VCC_PSPLL` 1.2 V 低噪 LDO（Vivado 0.069 A → 额定 ≥ 150 mA） | ✅ `TPS72012QDRVRQ1`（IN 1.8V_DIG，BIAS 5V_DIG） |
| 02/03 | 新电源链全部电感 / 输出电容 | ✅ 电容口径见 [`passive-cap-policy-2026-10-07.md`](passive-cap-policy-2026-10-07.md)；电感 10-07 锁：`TPS65400` SW1/2 `IHLP2525CZER6R8M01`、SW3/4 `IHLP2525CZER100M01`（f<sub>SW</sub> 改 **400 kHz**，t<sub>ON(min)</sub> 限制）；`TPS62913` `74438356022`（2V1 改 1 MHz）；`TPS62916` `XGL4020-102MEC`；`SGM3833` `DFE322520FD-4R7M` ×2 + `LQH3NPN100MMEL` |
| 全板 | 0402 阻容具体料号 | 待 `$qualify-pcba-sourcing` 按嘉立创基础库批量锁 |
| 02 | ~~`VCCINT_VCU` 是否接地~~（UG583：VCU 不用可接地减漏电） | ✅ **用户 10-07 定：维持独立供电**，`TPS82085` #1 保留 |
| 03 | 9009 七个子域铁氧体（阻抗 / DCR）+ 去耦配方 | ✅ 按 ADI 样板 BOM + 网表映射：DIG / ANLG `BLM31KN121SN1L`，SER `FBMJ2125HS420-T`，VDDA_3P3 `BLM18KG471SN1D`，其余 0 Ω |
| 04 | `9FGV0241` 25 MHz 晶体、`USB3320` 24 MHz 晶体 | ✅ `S3225000081040`；USB3320 改 24 MHz 有源晶振 `OT322524MJBA4SL` |
| 04 | `AD9545` 订货后缀；30.72 MHz 输出格式（no-OS 默认 REFA 差分） | ✅ `AD9545BCPZ` |
| 04 | OCXO → XOA 衰减阻容值（约 4:1） | ✅ 1.50 kΩ / 560 Ω + 0.1 µF（0.83 V p-p） |
| 04 | 铷钟输入口过压钳位 + AC 耦合 | ✅ **10-08 改定（用户选差分 + 巴伦）**：3 dB π 衰减（294 / 17.4 / 294 Ω）→ `ADT1-1+`（C2683432）→ 49.9 Ω 0603 差分端接 → 每腿 0.1 µF + 100 Ω + `BAT54S,215` → `AD9545` REFA / REFAA 差分交流耦合；0～+13 dBm 对应引脚 0.43–1.94 V p-p，落在 350–2100 mV p-p 窗口（[`small-parts-lock`](small-parts-lock-2026-10-07.md) §5，D3 闭合） |
| 02 | **`ADS7953` 外部 2.5 V 基准（10-08 新增）** | ✅ **10-08 锁 `REF3425IDBVR`**（C187836，±0.05 %，C<sub>L</sub> 0.1–10 µF 匹配 `ADS7953` 要求的 10 µF）；通道表按现行电源树重排（[`power-architecture`](power-architecture-2026-09-22.md) §4） |
| 11 | ZED-F9P 3.0 V 低噪 LDO（0.25 A，无磁珠） | ✅ `LP5907MFX-3.0/NOPB` |
| 11 | F9P UART 1.8 ↔ 3.0 V 转换（留 MIO）；TIMEPULSE 缓冲（带 Ioff，输出进 HD 44 HDGC）；`RESET_N` / `SAFEBOOT_N` 开漏 MOSFET | ✅ `SN74LVC1T45DBVR` ×2、`SN74LVC2G17DCKR`、`Si2302CDS` ×2；⚠ **10-08**：`SN74LVC2G17` 3.3 V 输出进 `AD9545` REF 超绝对最大（VDD + 0.5 = 2.3 V），该支路须加 1.00 k / 820 Ω 分压（[`schematic-readiness-2026-10-08`](schematic-readiness-2026-10-08.md) D2）；**10-08 已写入 `small-parts-lock` §4**：分压后接 `AD9545` REFB（单端 1.8 V CMOS），REFBB 悬空 |
| 11 | GNSS 有源天线馈电（电感 / LDO + 限流 + 短路检测） | ✅ `TPS2552DBVR-1`（RILIM 210 kΩ）+ `PESD5V0F1BL` |
| 11 | F9P 专用备份电芯（与 RTC 电芯分开） | ✅ 第二颗 `ML414H IV01E`（客供），`BAT54J` + 1 kΩ 充电 |
| 11 | GNSS 前端 SAW 预留位 | ✅ 改为 π 型预留位（0 Ω + 两颗 DNP） |
| 12 | RTC 3.0 V LDO + I²C 1.8 ↔ 3.0 V 转换 | ✅ `TPS70930QDBVRQ1` + `PCA9306DCUR` |
| 12 | `SK6805-1515` 数据线 3.3 → 5 V 转换（HD 44；灯 VDD 3.5–5.5 V，无 3.3 V 版本） | ✅ `SN74LVC1T45DBVR` |
| 12 | 风扇：PWM 开漏 N-MOSFET + TACH 上拉 3.3 V / 串阻（HD 44 直连，免转换）+ 可选断电开关 | ✅ `Si2302CDS` + `TPS22918`；见 [`connectors-fpc-b2b-fan-2026-10-07.md`](connectors-fpc-b2b-fan-2026-10-07.md) §3 |
| 05 | `VCCO_HD_3V3` 负载开关（复用 `TPS22918DBVR`，按 DS925 在 VCCAUX 后上电） | ✅ ON ← 1.8V_DIG（`power-sequence` §3） |
| 12 | `SGM3833B` 外围 Q1（P-MOS）/ Q2（N-MOS，VGS(th) ≤ 1.2 V） | ✅ Q1 `SI2301CDS`，Q2 `Si2302CDS` |
| 多页 | 按键 / TF / 射频座 ESD | ✅ 按键 `TPD1E10B06DPYR` ×3；TF 不加（`NXS0506` 自带）；GNSS 座 `PESD5V0F1BL`；主射频不加 |

## 3. 连接器与机械件

| 项 | 现状 |
|---|---|
| M.2 2230 M-key 座 + 固定螺柱 | ✅ **座子锁 TE `1-2199230-5`（C590854，4.2 mm，模组底面 2.48 mm，支持双面盘）；第二货源 Foxconn `AS0BC21-S40BM-7H`**，见 [`m2-socket-2026-10-07.md`](m2-socket-2026-10-07.md)；螺柱中心 (0, +28.25)（M.2 规范 Fig 18/51），焊盘预留 Würth `9774025243R`（C22431115，2.5 mm），高度首板实测后锁；封装 `pascal:TE_M.2_1-2199230-x_M-Key_Socket_H4.2mm` + TE STEP 已建（10-07，模组朝偶数排 +y 侧） |
| 屏 33P FPC 座 | ✅ **Hirose `FH26W-33S-0.3SHW(60)`**（C424654，0.3 mm 交错双排，0.2 mm FPC，面板 FPC 宽 10.2 mm 与手册一致）；KiCad 官方封装 + STEP |
| ~~DF40~~ **扩展 B2B** | ✅ **Hirose FX23L 浮动式**（用户 10-07 指定广濑浮动 0.5 mm）：主板 `FX23L-60S-0.5SV`（C598071）×2，扩展板 `FX23L-60P-0.5SV12`（C6563523，12 mm）×2，板宽边左右各一、同向；2 × 60 信号（J1301 bank 66 42 I/O；J1302 bank 45/46 36 I/O + **PS-GTR Lane3 + REFCLK3 高速口**；+ 2 VCCO + 34 GND）+ 2 × 4 电源触点（每座 SYS ×2 / 3.3V_DIG / 5V_DIG，3 A/触点）；5 × M2 12 mm 铜柱（四角 + 两座之间，角孔偏 3 mm 防呆）；封装 `pascal:Hirose_FX23L-60S-0.5SV` 已建 |
| 风扇 + 4P 座 | ✅ **10-08**：接口锁台达 4 线 / PicoBlade **1.25 mm**（俗称 1.27 mm），板端 **`Molex 53261-0471`**（C696092）；脚位 GND / FAN_5V / TACH / PWM；5 V / 0.5 A；风扇本体与散热器归结构，板上只管接口 |
| UART / JTAG 座 | ✅ **10-07 用户确认合用一个 TC2050**（KiCad 官方 `Tag-Connect_TC2050-IDC-NL_2x05_P1.27mm_Vertical_with_bottom_clip`，主板无料）；取消 `FTSH-105` 与 JST GH 3P；脚位见 `handheld-terminal-min-system` §4.7 |
| ~~多腔屏蔽罩、9009 导热垫、MPSoC / 9009 散热片~~ | 用户 10-07：**本轮不考虑** |
| SSMP → SMA 跳线 | 用现有转接线，不挡原理图 |

## 4. 已选器件、订货 / 供货待确认

| 器件 | 待确认 |
|---|---|
| Rakon `ROM1490X` 38.88 MHz | 工厂订货号、样件属开发 / 预产 |
| Crystek `CVHD-950X-122.880` | Kv 最小 / 最大值、编带料号；5.3 mm 高度与壳体 |
| FIT `UT12113-1240H-7H` | 交期；无 STEP |
| `TPD2S300YFFR`（DSBGA-9） | 嘉立创装配等级 |
| `XAZU4EV` | 分销零库存 |
| `SGM3833B` | NRND |
| Nidec `CVS-04TB`、TI `TPS2116DRLR`、`TPS22918DBVR` | 分销库存 |
| NVMe 2230 SSD | ~~型号~~ 10-07 用户定 Kingston NV3 2230 `SNV3SM3/*`（单面，0–70 °C 消费级）；持续写 / 高温降速待实测 |

以上应由 `$qualify-pcba-sourcing` 一次性写入 `sourcing-lock.csv`。**10-07 已建 [`.pcba-workflow/sourcing-lock.csv`](../../.pcba-workflow/sourcing-lock.csv)**，先收录本轮新料 29 行（按 10 套装配、嘉立创实时库存 / 阶梯价）；本表其余器件与主芯片尚未写入。

## 5. 需用户拍板（`handheld` §13 剩余 + 本次核出）

| # | 决策 | 影响 |
|---|---|---|
| 1 | **壳体射频口坐标**（主射频 / GNSS / 铷钟） | **布局 BLOCKED** 的首要条件 |
| 2 | 主射频外接天线频段与型号 | 匹配网络、壳体转接口 |
| 3 | GNSS L1+L5 测量型天线型号 | 馈电电流、限流值 |
| 4 | ~~HD bank 是否设 3.3 V~~ | ✅ **3.3 V（2026-10-07 用户确认）** |
| 5 | ~~触摸加不加~~ | ✅ **本版不加（10-07 用户确认）**：由主机上位机控制；不留触摸 FPC 座与 I²C 引脚 |
| 6 | USB 复合设备形态（数据端点 + 虚拟网卡） | 固件契约，不挡硬件 |
| 7 | holdover 验收门限 | 只影响验收写法 |
| 8 | 5 V 维护模式（默认不做） | 做则 01 页加辅路 |

## 6. 库与工具链

| 项 | 现状 |
|---|---|
| `NXS0506GU`（XQFN16 SOT1161-1）、`TPS2116`（DRL）、`TPS22918`（DBV，可用自带 SOT-23-6） | ~~符号 / 封装未建~~ → 10-08 `NXS0506GU`、`TPS22918DBVR` 已建；`TPS2116` 用官方 `TPS2116DRL` |
| `SKRTLAE010` 自带封装 | 未按手册焊盘与禁止走线区逐项核对 |
| §2 各小器件 | 10-07 已选型；多数为 SOT-23 / SOT-23-5 / SC-70 / DRV 标准封装，KiCad 官方库可覆盖，画原理图时逐个核 |
| `FX23L-60S-0.5SV` | ✅ 已按 EDC-358066 新建 `pascal:Hirose_FX23L-60S-0.5SV`；3D 仅本地（Hirose 授权） |
| `sourcing-lock.csv` | ✅ 10-07 建立（本轮新料 29 行）；校验 BLOCKED：符号 / 引脚未核（原理图未画），AD9545（嘉立创仅 2 片）、FX23L（无货）、F9P 备份电芯（客供数量待确认）缺货 |

## 7. 只能首板验证（现在无法锁）

- ROM 在 SD1-LS 启动时是否拉高 MIO43（已预留 DNP 上拉退路）。
- SDR104 是否稳定（首版先 HS 50 MHz）。
- PLL1 环路参数（ADIsimCLK 仿真后再实测）、9009 π 匹配（等 s1p）。

## 8. 建议闭合顺序

1. ~~用户先定 §5 #4（HD bank 电压）~~ ✅ 10-07 定 3.3 V；~~Vivado I/O 规划~~ ✅ 10-07 完成（PL 逐球 + PS8 + 布线验证）。
2. ~~XPE~~ ✅ 10-07 → ~~上电时序文档~~ ✅ 10-07；`PS_POR_B` 监控器待议（§1 #2a）。
3. ~~`TPS25730D` strap 复核~~ ✅ 10-07（`CAP_MIS` ×2 待分配 GPIO）；~~01 页保护链选型~~ ✅ 10-07（eFuse 内置）。
4. ~~§2 小器件批量选型~~ ✅ 10-07 → `$qualify-pcba-sourcing` 出 `sourcing-lock.csv`（含 §4 与新料）。
5. ~~连接器（M.2 / 33P / DF40）与 9009 磁珠~~ ✅ 10-07；FX23L 封装画 13/14 页时建。
6. 壳体射频口坐标到位后才开始布局细排。
