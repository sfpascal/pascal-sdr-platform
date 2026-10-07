# 硬件设计未锁定项总表（2026-10-07）

范围：`handheld-terminal-min-system.md` §11 / §13、[`schematic-readiness-2026-10-01.md`](schematic-readiness-2026-10-01.md)、[`kicad-library-readiness-2026-10-01.md`](kicad-library-readiness-2026-10-01.md) 与 10-01 之后各专题文档的 Gate 表，按 2026-10-07 实际状态重新核对。仓库现状：KiCad 15 页原理图**均为空页**；~~无 Vivado I/O 规划工程、无 XPE~~（10-07 已补，见 §1 #1 / #3）、**无** `.pcba-workflow/sourcing-lock.csv`、**无**上电时序文档。

## 0. 结论

| 类别 | 状态 |
|---|---|
| 主芯片、电源主链、时钟链、射频链、USB、启动、TF、按键、Type-C 座、射频座 | **已锁** |
| 挡全面连线的**设计输入**（引脚规划、上电时序、XPE） | 引脚规划（PL 逐球 + PS8 MIO）与功耗复核 **10-07 已完成**；**上电时序仍未做**，是当前最大缺口 |
| 小器件（LDO / 电平转换 / 比较器 / 晶体 / MOSFET / 磁珠 / 电感） | **约 20 项无料号** |
| 连接器 | ~~M.2 座~~（10-07 锁 TE `1-2199230-5`）；33P FPC 座、DF40、风扇座未锁；M.2 螺柱焊盘按 Würth `9774025243R` 预留（10-07） |
| 需用户拍板 | 7 项（§5） |
| 订货 / 库存确认 | 器件已选、订货号或库存待确认，约 10 项 |

## 1. P0：挡原理图全面连线（设计输入，不是选料）

| # | 项 | 现状 | 输出 |
|---|---|---|---|
| 1 | **MPSoC 逐脚 / bank 规划** | **PL bank 级已定**（[`pl-bank-plan-2026-10-07.md`](pl-bank-plan-2026-10-07.md)：65 = 9009/AD9528，64 = 屏/IMU/AD9545，66 + 45 = DF40，44 = 板载 3.3 V）；**PL 逐球 v1 已出**（`hardware/pinout/`，Vivado DRC 0 违例 / SSN 通过）；**MIO 表**见 [`ps-mio-plan-2026-10-07.md`](ps-mio-plan-2026-10-07.md)，✅ PS8 已 validate（10-07，`firmware/hdl/ps8/`）；✅ PS8 + 全部 PL 引脚 + GTH 布线通过（[`pl-build-power-2026-10-07.md`](pl-build-power-2026-10-07.md)） | — |
| 1a | ↳ ~~HD bank 是否设 3.3 V~~ | ✅ **3.3 V 已锁（10-07）**；HP = 1.8 V | 风扇省转换；F9P UART 仍需转换（F9P VCC 3.0 V）；SK6805 仍需 → 5 V |
| 1b | ↳ GTH Quad 224 ↔ 9009 lane / 极性 / REFCLK | 未定 | 08 页表格 |
| 1c | ↳ PS-GTR：GTR0/1 → M.2、GTR2 → USB3、参考钟脚 | `[待定]` 以 Vivado 合法组合为准 | 同上 |
| 1d | ↳ 扩展 B2B 的 RGMII（G2：EMIO → PL GMII-to-RGMII）所在 HP bank | ✅ **bank 66**（RXC 进 GC 对，10-07） | 引脚表 |
| 2 | **上电 / 掉电时序 + EN / PG 链** | 无整板时序图（约 20 颗电源器件） | `power-sequence-2026-xx.md` |
| 2a | ↳ `PS_POR_B` 监控器 | **MPN 未锁**（仍写“TPS3106 类”） | 随时序文档锁 |
| 3 | ~~**XPE 复核**~~ | ✅ **10-07 用 Vivado `report_power` 复核**（routed，`-1Q`，50 °C）：片上 4.15 / 4.78 W；PSINTFP + DDR 最坏 1.97 A < 2.7 A → `TPS82085` #5 不改；VCU 0.30 A、MGTAVTT 0.45 A、PSPLL 0.10 A 上调。完整 PL HDL 后复跑 | [`pl-build-power-2026-10-07.md`](pl-build-power-2026-10-07.md) |

## 2. 无料号的小器件

| 页 | 器件 | 备注 |
|---|---|---|
| 01 | 汇流后 OVP / UVLO / OCP 比较器 | 未选型 |
| 01 | 总电流分流放大器 + 采样电阻（ADS7953 ch15） | 未选型 |
| 01 | ~~`PSHOLD` 1.8 → 3.3 V 非反相转换~~ | **取消（10-07）**：STM6601 `PSHOLD` VIH ≥ 1.05 V，MIO22 直驱 |
| 01 | `TPS25730D` 范围模式“取最高功率 PDO”行为 + strap 码值 | `[待核]`；不支持则换 `TPS25730S` / `TPS25751`，01 页重画 |
| 02 | `VCC_PSPLL` 1.2 V 低噪 LDO（Vivado 0.069 A → 额定 ≥ 150 mA） | 未选型 |
| 02/03 | 新电源链全部电感 / 输出电容 | 须按 `TPS65400` ×4、`TPS62913` ×3、`TPS62916`、`SGM3833` ×3 重算，库存件不可照搬。**10-07 电容口径已定**：主电源 1210 组三颗料号、库存钽分配（VCCINT / PSINTFP / 5V_DIG）、阻容最小 0402，见 [`passive-cap-policy-2026-10-07.md`](passive-cap-policy-2026-10-07.md)；电感仍未选 |
| 全板 | 0402 阻容具体料号 | 待 `$qualify-pcba-sourcing` 按嘉立创基础库批量锁 |
| 02 | ~~`VCCINT_VCU` 是否接地~~（UG583：VCU 不用可接地减漏电） | ✅ **用户 10-07 定：维持独立供电**，`TPS82085` #1 保留 |
| 03 | 9009 七个子域铁氧体（阻抗 / DCR）+ 去耦配方 | 框架 §7 `[待办]` |
| 04 | `9FGV0241` 25 MHz 晶体、`USB3320` 24 MHz 晶体 | 未锁订货号 |
| 04 | `AD9545` 订货后缀；30.72 MHz 输出格式（no-OS 默认 REFA 差分） | 未细化 |
| 04 | OCXO → XOA 衰减阻容值（约 4:1） | 未算 |
| 04 | 铷钟输入口过压钳位 + AC 耦合 | 未选型 |
| 11 | ZED-F9P 3.0 V 低噪 LDO（0.25 A，无磁珠） | 未选型 |
| 11 | F9P UART 1.8 ↔ 3.0 V 转换（留 MIO）；TIMEPULSE 缓冲（带 Ioff，输出进 HD 44 HDGC）；`RESET_N` / `SAFEBOOT_N` 开漏 MOSFET | 未选型（10-07 核：HD 3.3 V **不能**省 UART 转换，F9P 输入上限 = VCC 3.0 V） |
| 11 | GNSS 有源天线馈电（电感 / LDO + 限流 + 短路检测） | 未选型 |
| 11 | F9P 专用备份电芯（与 RTC 电芯分开） | 未选型 |
| 11 | GNSS 前端 SAW 预留位 | 未选型 |
| 12 | RTC 3.0 V LDO + I²C 1.8 ↔ 3.0 V 转换 | 未选型 |
| 12 | `SK6805-1515` 数据线 3.3 → 5 V 转换（HD 44；灯 VDD 3.5–5.5 V，无 3.3 V 版本） | 候选 `SN74LVC1T45DBVR`，未锁 |
| 12 | 风扇：PWM 开漏 N-MOSFET + TACH 上拉 3.3 V / 串阻（HD 44 直连，免转换）+ 可选断电开关 | MOSFET 未选型 |
| 05 | `VCCO_HD_3V3` 负载开关（复用 `TPS22918DBVR`，按 DS925 在 VCCAUX 后上电） | 10-07 新增，随时序文档定 EN |
| 12 | `SGM3833B` 外围 Q1（P-MOS）/ Q2（N-MOS，VGS(th) ≤ 1.2 V） | 未选型 |
| 多页 | 按键 / TF / 射频座 ESD | `port-tvs` §6 只有推荐，未锁 |

## 3. 连接器与机械件

| 项 | 现状 |
|---|---|
| M.2 2230 M-key 座 + 固定螺柱 | ✅ **座子锁 TE `1-2199230-5`（C590854，4.2 mm，模组底面 2.48 mm，支持双面盘）；第二货源 Foxconn `AS0BC21-S40BM-7H`**，见 [`m2-socket-2026-10-07.md`](m2-socket-2026-10-07.md)；螺柱中心 (0, +28.25)（M.2 规范 Fig 18/51），焊盘预留 Würth `9774025243R`（C22431115，2.5 mm），高度首板实测后锁；封装 `pascal:TE_M.2_1-2199230-x_M-Key_Socket_H4.2mm` + TE STEP 已建（10-07，模组朝偶数排 +y 侧） |
| 屏 33P FPC 座 | 间距待从面板图 / QT17 Gerber 读出；翻盖方向未定 |
| **DF40 扩展座** | 10-06 网口定 G2 后**必须保留**（RGMII 12 + MDIO 2 + PL I/O 经它引出）；pin 数、堆叠高度未定 |
| 风扇 + 4P 座 | 有意延后到板框确定后；首版用库存 AAVID 5 V |
| UART / JTAG 座（TC2050 / FTSH） | 未锁 / 库存可用 |
| 多腔屏蔽罩、9009 导热垫、MPSoC / 9009 散热片 | 未选型 |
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

以上应由 `$qualify-pcba-sourcing` 一次性写入 `sourcing-lock.csv`（当前不存在）。

## 5. 需用户拍板（`handheld` §13 剩余 + 本次核出）

| # | 决策 | 影响 |
|---|---|---|
| 1 | **壳体射频口坐标**（主射频 / GNSS / 铷钟） | **布局 BLOCKED** 的首要条件 |
| 2 | 主射频外接天线频段与型号 | 匹配网络、壳体转接口 |
| 3 | GNSS L1+L5 测量型天线型号 | 馈电电流、限流值 |
| 4 | ~~HD bank 是否设 3.3 V~~ | ✅ **3.3 V（2026-10-07 用户确认）** |
| 5 | 触摸加不加 | FPC 与 I²C |
| 6 | USB 复合设备形态（数据端点 + 虚拟网卡） | 固件契约，不挡硬件 |
| 7 | holdover 验收门限 | 只影响验收写法 |
| 8 | 5 V 维护模式（默认不做） | 做则 01 页加辅路 |

## 6. 库与工具链

| 项 | 现状 |
|---|---|
| `NXS0506GU`（XQFN16 SOT1161-1）、`TPS2116`（DRL）、`TPS22918`（DBV，可用自带 SOT-23-6） | 符号 / 封装未建 |
| `SKRTLAE010` 自带封装 | 未按手册焊盘与禁止走线区逐项核对 |
| §2 各小器件 | 选型后再建 |
| `sourcing-lock.csv` | 不存在 |

## 7. 只能首板验证（现在无法锁）

- ROM 在 SD1-LS 启动时是否拉高 MIO43（已预留 DNP 上拉退路）。
- SDR104 是否稳定（首版先 HS 50 MHz）。
- PLL1 环路参数（ADIsimCLK 仿真后再实测）、9009 π 匹配（等 s1p）。

## 8. 建议闭合顺序

1. ~~用户先定 §5 #4（HD bank 电压）~~ ✅ 10-07 定 3.3 V；~~Vivado I/O 规划~~ ✅ 10-07 完成（PL 逐球 + PS8 + 布线验证）。
2. ~~XPE~~ ✅ 10-07（Vivado `report_power`）→ **上电时序文档**，顺带锁 `PS_POR_B` 监控器（§1.2）。
3. `TPS25730D` strap 复核 + 01 页保护链选型。
4. §2 小器件批量选型 → `$qualify-pcba-sourcing` 出 `sourcing-lock.csv`（含 §4）。
5. 连接器（M.2 / 33P / DF40）与 9009 磁珠在画对应页时闭合。
6. 壳体射频口坐标到位后才开始布局细排。
