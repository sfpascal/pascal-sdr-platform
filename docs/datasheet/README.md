# 器件 datasheet

按 **器件型号** 分子目录，本层不放 PDF；不属于单一器件的 ADI 技术文章放 [`ADI-articles/`](ADI-articles/)。版权属原厂，仅作设计对照。

手册随仓入库，`*.pdf` / `*.zip` 走 Git LFS（与 ADRV9009、AD9528 等已有目录一致）。本页同时记录版本与来源，便于换版核对。

| 路径 | 内容 |
|------|------|
| [ADRV9009/](ADRV9009/) | ADRV9009 数据手册、UG-1295、API/Profile 包、调试说明 |
| [AD9528/](AD9528/) | JESD204B/C 时钟发生器（本平台推荐，给 9009 供 DEV_CLK/SYSREF） |
| [AD9250/](AD9250/) | 双通道 14-bit ADC（不是时钟芯片，仅作对照） |
| [MPSOC/](MPSOC/) | Zynq UltraScale+ 平台级手册，见下表 |
| [RV-3028-C7/](RV-3028-C7/) | 外置 I²C RTC；本板 `TA-QC` |
| [ABS07/](ABS07/) | PS RTC 32.768 kHz 晶体 Y0501（3.2 × 1.5，p4 推荐焊盘） |
| [ML414H/](ML414H/) | RTC 备份电芯（可回流 LMR） |
| [STM6601/](STM6601/) | 开关机控制器 |
| [TPS25947/](TPS25947/) | SYS 高侧 eFuse |
| [TPS70933/](TPS70933/) | STM6601 常电 3.3 V LDO |
| [9FGV0241/](9FGV0241/) | PS-GTR 100 MHz 双路参考钟 |
| [TPS65400-Q1/](TPS65400-Q1/) | 数字域入口 PMIC |
| [TCM1-83X/](TCM1-83X/) | 全频谱射频巴伦（本板锁） |
| [TCM1-63AX/](TCM1-63AX/) | 同封装 6 GHz 备选 |
| [TVS2200/](TVS2200/) | Type-C VBUS Flat-Clamp |
| [TPD2S300/](TPD2S300/) | Type-C CC 短路 + ESD |
| [TPD2E2U06/](TPD2E2U06/) | USB2 D± ESD |
| [TPD4E02B04/](TPD4E02B04/) | USB3 SS ESD（C1） |
| [USB-TYPE-C/](USB-TYPE-C/) | Type-C 座 `UT12113-1240H-7H` 客户图 |
| [ROM1490X/](ROM1490X/) | AD9545 系统时钟 OCXO（Issue D） |
| [JL-SSMP-JHD02B/](JL-SSMP-JHD02B/) | 板端射频座（第二货源；主料 `GPPO-JHD12`，见 `GPPO-JHD/`） |
| [JL-SMP-JHD01B-L/](JL-SMP-JHD01B-L/) | 对照用 SMP，本板不装 |
| [D9WRW/](D9WRW/) | Micron 200b 汽车级 LPDDR4/4X（`MT53D512M32D2DS-053`）完整手册，IDD 表 p.28。同目录 3 页 `MT53D512M32D2DS053AUTD-datasheet.pdf`（10-10 由 `datasheet/` 根目录移入）是分销商摘要，勿作依据（其「Obsolete」标注不采信，用户 2026-09-25 确认 `AUT:D` 在产） |
| [AD9545/](AD9545/) | 数字 PLL / 授时（OCXO → AD9528 REFA）；核电 **1.8 V** |
| [LP87524-Q1/](LP87524-Q1/) | ~~MPSoC 核电~~（**2026-10-01 撤**）。留手册 + 五份 OTP 变体 TRM（SNVU606A / 663A / 798 / 912 / 913）作否决证据 |
| [MPM3860/](MPM3860/) | 6 A 电源模块，`VCCINT` 0.85 V（同 TE0820 U5），2.75–7 V 输入，非车规 |
| [TPS82085/](TPS82085/) | 3 A MicroSiP 点负载 |
| [TPS62913/](TPS62913/) | 低噪 buck（射频/时钟预轨、SSD 3.3 V） |
| [TPS62916-Q1/](TPS62916-Q1/) | 6 A 低噪 buck（9009 1.3 V） |
| [NCV59748/](NCV59748/) | 双轨 1.5 A LDO（VIN + VBIAS） |
| [LTC4368/](LTC4368/) | 库存 `LTC4368-2`（丝印 LTGTJ）过压 / 欠压 / 反压断路控制器，Nano-Fit 口保护评估见 `specs/vin-protection-stock-eval-2026-10-08.md` |
| [LM74700-Q1/](LM74700-Q1/) | 库存理想二极管控制器（丝印 M747），同上评估 |
| [SQJQ900E/](SQJQ900E/) | 库存 40 V 双 N 沟道 MOSFET（PowerPAK 8 × 8L），同上评估 |
| [SH8K26/](SH8K26/) | 库存双 N 沟道 MOSFET，V<sub>GSS</sub> ±12 V，不能配上述控制器（NRND） |
| [WSL2726/](WSL2726/) | 库存 3 mΩ 四端子采样电阻，同上评估 |
| [BZT52C15/](BZT52C15/) | Diodes BZT52C 系列 SOD-123 稳压管手册；`BZT52C15-7-F` 作 Nano-Fit 保护 Q1 栅源钳位，同上评估 |
| [SMAJ24CA/](SMAJ24CA/) | Littelfuse SMAJ 系列 400 W TVS 手册；`SMAJ24CA` 双向，作 Nano-Fit 入口 TVS，同上评估 |
| [NCV59744/](NCV59744/) | 双轨 3 A VLDO（车规仅 QFN20 5×5；附 NCP59744 工业级手册对照）。库存件，替换评估见 `specs/ncv59744-eval-2026-10-08.md` |
| [TPS25730/](TPS25730/) | USB-C PD sink 控制器 |
| [ADS7953-Q1/](ADS7953-Q1/) | 16 路监测 ADC |
| [USB3320/](USB3320/) | ULPI USB2 PHY |
| [HD3SS3212/](HD3SS3212/) | USB3 SS 翻转 mux |
| [ZED-F9P/](ZED-F9P/) | GNSS RTK 模块 |
| [MT25QU01G/](MT25QU01G/) | 1.8 V 1 Gb QSPI NOR（丝印 `RW320`） |
| [ISM330DHCX/](ISM330DHCX/) · [SHT40/](SHT40/) · [TMP1075/](TMP1075/) | IMU、温湿度、板温传感器 |
| [amoled/](amoled/) | 1.91" AMOLED：`HD191001C33` 面板 / FPC、`QT18-1D91B-20P` 模组规格（p.10 应用电路）、RM67162、QT17 转接板 Gerber |
| [SGM3833/](SGM3833/) | AMOLED ELVDD / ELVSS 电源（SWIRE）。A/B 两版均 **NRND**，本屏需 B 版（ELVSS −4.9 V） |
| [SKRTLAE010/](SKRTLAE010/) | ALPS SKRT 侧按轻触开关，4.5 × 3.4 × 3.3 mm（本板 3 颗按键） |
| [SQJ479EP/](SQJ479EP/) | Vishay P 沟道 MOSFET（PowerPAK SO-8L）。~~电源入口反接~~，2026-10-08 撤（`specs/surge-protection-review-2026-10-08.md`），仅作历史 |
| [V15P8HM3/](V15P8HM3/) | Vishay 15 A 80 V TMBS 肖特基，TO-277A（SMPC） |
| [BZB84/](BZB84/) | BZB84 系列双稳压管（`BZB84-B16`，SOT-23 KKA）。2026-10-08 随 SQJ479EP 撤，仅作历史 |
| [SS34/](SS34/) | MDD `SS32`–`SS3200` 系列 3 A SMA 肖特基（本板 `SS34`，LCSC C8678）：Type-C VBUS 对地浪涌旁路 || [TUSB1044/](TUSB1044/) | Type-C C2 预留 redriver（首版不贴） |
| [VCC1/](VCC1/) | Microchip VCC1 系列振荡器规格书 + PCN GBNG-08SJPK200（受影响料号表，证明 `VCC1-H3D-33M3333000` / `VCC1-B3D-33M3330000` 是真实料号）。BOM 的 `VCC1-A3B` 是 5 V 料，PS_REF_CLK 改用 `VCC1-H3D-33M3333000`，见库就绪度文档 §8.3 |
| [VTEM/](VTEM/) | Taitien VT-M 型 7×5 mm VCXO（内部倍频）：CMOS 规格书 XO-0052、LVPECL/LVDS 规格书 XO-0048、VCXO 编码规则 XO-0131。评估 `VTEMALJANF` / `VTEMDLJANF-122.880000` 用，见 `specs/vcxo-taitien-vtem-2026-10-06.md`；~~2026-10-06 上午锁 `VTEMALJANF-122.880000`~~，当日下午改 Crystek `CVHD-950X-122.880` |
| [Taitien-OY/](Taitien-OY/) | Taitien OY 型 2.5×2.0 固定频率 XO（无 VC 脚，不是 VCXO），2026-10-05 用户提供，仅作对照 |
| [Crystek-VCXO/](Crystek-VCXO/) | Crystek VCXO 规格书：CVHD-950（AD9528 手册基准件，122.88 MHz 选型首选推荐）、CVPD-922、CVHD-037X、CVPD-037X、CVPD-920。2026-10-06 选型用，见 `specs/vcxo-crystek-cdi-2026-10-06.md`；**2026-10-06 锁 `CVHD-950X-122.880`**（本板 VCXO） |
| [Taitien-VL/](Taitien-VL/) | Taitien VL 系列 14×9 低相噪 VCXO：VLEU（3.3 V CMOS，`VLEUWLJTNF-122.880000` 备选）、VLCU（5 V 正弦，对照）。2026-10-06 从 CDI 下载 |
| [SK6805-1515/](SK6805-1515/) | Normand `SK6805-1515`（EC15）规格书 SPC/EC15 Rev 02：p3 脚位与焊盘。**本板 SK6812 1515 的实际订货型号** |
| [SK6812/](SK6812/) | `SK68XX-EC15` 1.5 × 1.5 系列文档（REV06），仅作对照；以 `SK6805-1515/` 为准 |
| [GDH04S04/](GDH04S04/) | TE GDH 系列目录页（Catalogue 8-1773450-9，p A11 含 PCB 布局）。2026-10-06 起拨码改 `CVS-04TB`，本目录只作历史 |
| [CVS-04TB/](CVS-04TB/) | Nidec CVS 系列 1 mm 节距贴片拨码目录（p3 推荐焊盘）；**2026-10-06 锁 `CVS-04TB`**（`PS_MODE[3:0]`），见 `specs/boot-mode-bank503-2026-10-06.md` |
| [NXS0506/](NXS0506/) | Nexperia SD 3.0 自动方向电平转换器规格书 Rev 4.1 + SOT1161-1 焊盘图 + AN90037（**10-06 锁 `NXS0506GU`**，TF 卡 SD1-LS），见 `specs/sd-levelshift-gbe-2026-10-06.md` |
| [STM32G071/](STM32G071/) | 10-08 入库：监管 MCU `STM32G071EBY6TR`（DS12232 Rev 5） |
| [TPS3808/](TPS3808/) · [TPS70930/](TPS70930/) | 10-08 入库：`PS_POR_B` 监控 `TPS3808G01DBVR`、RTC 3.0 V LDO `TPS70930QDBVRQ1`（`tps709-q1`） |
| [REF3425/](REF3425/) · [REF5025/](REF5025/) | 10-08 入库：`ADS7953` 外部 2.5 V 基准 `REF3425IDBVR`（选用）；`REF5025AIDR` 仅缺货备选 |
| [ADT1-1/](ADT1-1/) · [ADT1-1WT/](ADT1-1WT/) | 10-08 入库：铷钟输入 1:1 巴伦 `ADT1-1+`（50 Ω，选用）；`ADT1-1WT+`（75 Ω）同封装备选 |
| [TPS2116/](TPS2116/) | TI 电源多路器（TF 卡 VCCB 3.3/1.8 V 切换，推荐 `TPS2116DRLR`） |
| [TPS22918/](TPS22918/) | TI 负载开关（TF 卡 VDD 可断电，推荐 `TPS22918DBVR`） |
| [DM3AT/](DM3AT/) | Hirose microSD 卡座 2D 图纸（推荐焊盘、禁布区、回流曲线）+ PCN 430-19009；**10-06 锁 `DM3AT-SF-PEJM5`**，KiCad 官方封装已核对 |
| [FTSH/](FTSH/) | Samtec `FTSH-1xx-DV` 推荐焊盘图（Rev H） |
| [FX23L/](FX23L/) | Hirose FX23 / FX23L 浮动 B2B 目录 + 60 芯插座 / 插针 2D 图、规格书、设计指南（**10-07 锁扩展 B2B `FX23L-60S-0.5SV` / `-60P-0.5SV12` ×2**） |
| [FH26W/](FH26W/) | Hirose FH26W 0.3 mm 卧式 FPC 座（10-07 曾锁，**10-11 屏座改立式，不再使用**） |
| [FXZT/](FXZT/) | JST FXZT 0.3 mm 立式顶插 FPC 座（**10-11 屏座 `33FXZT-SM1-GAN-TF`**，目录；客户 2D 图未下到） |
| [TPS72012/](TPS72012/) · [LP5907/](LP5907/) | 10-07 锁的 LDO：`VCC_PSPLL` 1.2 V、ZED-F9P 3.0 V |
| [PCA9306/](PCA9306/) · [SN74LVC1T45/](SN74LVC1T45/) · [SN74LVC2G17/](SN74LVC2G17/) | 10-07 锁的电平转换 / 缓冲（RTC I²C、F9P UART、SK6805、TIMEPULSE） |
| [SN74AXC4T774/](SN74AXC4T774/) · [74LVC1G125/](74LVC1G125/) | 10-08 D1：`AD9528` 3.3 V ↔ 1.8 V 控制 / SPI 电平转换（逐位 DIR）与 SDO 三态缓冲 |
| [Si2302CDS/](Si2302CDS/) · [SI2301CDS/](SI2301CDS/) | 10-07 锁的 N / P 沟道小 MOSFET |
| [TPS2552/](TPS2552/) · [TPD1E10B06/](TPD1E10B06/) · [PESD5V0F1BL/](PESD5V0F1BL/) | GNSS 天线馈电限流开关、按键 ESD、GNSS 射频座 ESD（10-07） |
| [XGL4020/](XGL4020/) · [DFE322520F/](DFE322520F/) · [LQH3NP/](LQH3NP/) · [IHLP-2525CZ-01/](IHLP-2525CZ-01/) · [74438356022/](74438356022/) | 功率电感推荐焊盘（10-08 封装审计） |
| [74438357100/](74438357100/) · [DFE201610E/](DFE201610E/) · [PMEG4030ER/](PMEG4030ER/) | 10-10 缩小选型：L0203 / L0204 WE-MAPI 4030、L1203 2016 电感、D0103 / D0104 / D0116 SOD-123W 肖特基 |
| [BLM31KN121SN1L/](BLM31KN121SN1L/) · [BLM18KG471SN1D/](BLM18KG471SN1D/) · [FBMJ2125HS420/](FBMJ2125HS420/) | 磁珠规格与推荐焊盘；FBMJ 焊盘在太阳诱电 FB M 目录 p109（10-08） |
| [S3225000081040/](S3225000081040/) · [OT322524MJBA4SL/](OT322524MJBA4SL/) | 9FGV0241 25 MHz 晶体、USB3320 24 MHz 有源晶振（10-08）；同一 YSO110TR 手册含 Y0404 2016 版焊盘（10-10） |
| [BAT54J/](BAT54J/) · [BAT54S/](BAT54S/) · [LIS2MDL/](LIS2MDL/) | 肖特基二极管、磁力计（DNP）（10-08） |
| [53261-0471/](53261-0471/) · [TC2050-IDC-NL/](TC2050-IDC-NL/) | PicoBlade 图纸留档（10-11 起风扇座改为 ACES 50207，不再用这颗）；Tag-Connect TC2050 焊盘图（10-08） |
| [105314-1204/](105314-1204/) | Molex Nano-Fit 12 V 测试电源座 SD-105314-100 图纸与 PS-105300-100（10-08） |

`AD9528/cp_72_6-package.pdf` 是 ADI CP-72-6 封装图（EP 5.30 SQ 标称）；`MPSOC/ug1075-zynq-ultrascale-pkg-pinout-v1.13.pdf` 是 SFVC784 封装与 PCB 焊盘依据（Fig 5-9 p254、Table 9-1 p297）。

（2026-10-06：VCXO 由无公开规格书的 `A0145-O-002-3` 先改 `VTEMALJANF-122.880000`，当日再改 Crystek `CVHD-950X-122.880`，规格书见 `Crystek-VCXO/`。）（2026-10-05：射频座改锁 `GPPO-JHD12`、FIT `UT12113-1240H-7H` 均已按图纸建封装；1240H 图纸是矢量 PDF，坐标可直接取。）

时钟选型见 [`docs/specs/ad9528-vs-ad9250.md`](../specs/ad9528-vs-ad9250.md)。**后续下载的芯片手册一律放 `docs/datasheet/<器件名称>/`，不要摊在这一层。**

## MPSOC/

| 文件 | 版本 | 用途 | 来源 |
|------|------|------|------|
| `ug583-ultrascale-pcb-design.pdf` | **v1.29，2025-12-23，381 页** | UltraScale+ PCB 设计指南；本仓 LPDDR4 走线规则的唯一依据 | <https://docs.amd.com/r/en-US/ug583-ultrascale-pcb-design/> |
| `xczu4evsfvc784pkg.txt` | Rev 1.1，2017-10-26 | ZU4EV SFVC784 全 784 脚（脚号 / 名称 / bank / I/O 类型）。XA 版无单独文件；已与 Vivado 2025.2 `xazu4ev-sfvc784` 导出逐脚核对一致（导出见 `hardware/kicad/lib/src/`） | <https://www.xilinx.com/support/packagefiles/zuppackages/xczu4evsfvc784pkg.txt> |
| `ug1075-zynq-ultrascale-pkg-pinout-v1.13.pdf` | v1.13 | 封装外形与 PCB 焊盘：SFVC784 Fig 5-9 p254；0.8 mm 球距焊盘 0.40 NSMD / 阻焊 0.50 / 钢网 0.50（Table 9-1 p297） | <https://docs.amd.com/r/en-US/ug1075-zynq-ultrascale-pkg-pinout> |
| `ds925-zynq-ultrascale-plus.pdf` | v1.17（2020-03，镜像；AMD 直链下载被拒） | DC/AC 特性：Table 2 供电电压、Table 9/10 静态与上电电流、Table 30 DDR 速率、Table 97 GTH 线速与数据路径宽度。本仓引用的 GTH/供电数值已按在线 v1.23/v1.30 复核 | <https://docs.amd.com/r/en-US/ds925-zynq-ultrascale-plus> |

UG583 常用章节页码：

| 章节 | 页 |
|------|----|
| Transceiver PCB Routing Guidelines（GTH/GTY） | 11 |
| Reference Stackup | 23 |
| General Memory Routing Guidelines | 26 |
| Adjusting for Different Stack-Ups | 39 |
| PCB Guidelines for LPDDR4 Memories without ECC (PS) | 69 |
| PCB Guidelines for LPDDR4 Memories with ECC (PS) | 78 |
| PCB Routing Guidelines for LPDDR4 in High-Density Interconnect Boards | 92 |
| PS 接口（eMMC / SD / USB / PCIe / DisplayPort 等） | 205+ |

摘录与本板对照见 [`docs/specs/lpddr4-routing-rules-ug583.md`](../specs/lpddr4-routing-rules-ug583.md)。

相关：AMD 板级手册镜像在 [`hardware/imports/amd-docs/`](../../hardware/imports/amd-docs/)；ZCU10x 的 Allegro/Gerber 因账号出口合规校验失败无法下载。
