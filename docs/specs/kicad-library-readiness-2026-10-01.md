# 原理图符号 / PCB 封装就绪度（2026-10-01）

对象：[`current-bom-min-system-map.md`](current-bom-min-system-map.md) §2 / §5 的全部上板器件（`MPM3860` + `TPS82085` ×7 核电方案）。
对照库：KiCad 10.0 自带库（22 860 个符号、15 455 个封装，`D:\Program Files\KiCad\10.0\share\kicad`）+ 仓库 `hardware/kicad/lib/`（目前只有 XAZU4EV 引脚 CSV，**无任何 `.kicad_sym` / `.pretty`**）。
封装尺寸逐个对照 `docs/datasheet/<器件>/` 的机械图（外形、引脚间距、裸焊盘 EP、球阵）。

> **2026-10-01 下午更新：项目库已建。** 23 个符号 + 13 个封装由脚本从手册数据生成，kicad-cli 解析 / ERC 冒烟通过，见 §8。下面 §0–§6 是建库前的审计原文，保留作对照；各档"要做的事"的当前状态以 §8 为准。
>
> **2026-10-01 晚更新：25 个符号 + 16 个封装。** ADRV9009 焊盘按 ADI 评估板 Gerber 改为 Ø0.3556 NSMD；SK6812 1515 定为 `SK6805-1515`（已核手册）；新增 VCXO `A0145`、PS_REF_CLK `VCC1-H3D-33M3333000`、拨码 `GDH04S04`。只剩 Type-C 座、SSMP 两种封装须向厂家要，见 §8.3。
> **2026-10-08 第二轮：34 个符号**（+`REF3425IDBVR`，`ADS7953` 外部基准）；铷钟巴伦 `ADT1-1+` 用官方 `Transformer:ADT1-1` + `RF_Mini-Circuits:Mini-Circuits_CD542_H2.84mm`（已核）。
>
> **2026-10-08 更新：33 个符号 + 22 个封装。** 新增 `TPS70918DBVR`、`TPS70930QDBVRQ1`、`TPS72012QDRVRQ1`、`TPS2552DBVR-1`、`TPS22918DBVR`、`TPS3808G01DBVR`、`NXS0506GU`、`TUSB1044RNQR` 符号，`Nexperia_SOT1161-1_XQFN-16`、`TI_RNQ0040A_WQFN-40` 封装；`74LVC2G17`、`SHT4x` 用官方符号（已核）。见 `pcb-readiness-audit-2026-10-08.md` §2。
>
> **2026-10-05 更新：25 个符号 + 18 个封装。** 板端射频座锁 Gwave `GPPO-JHD12`，封装已建；Type-C 座 `UT12113-1240H-7H` 封装按入库图纸（矢量 PDF，直接取坐标）建成。首版所需封装已全部就绪，只剩 C2 预留的 `TUSB1044` 未建。

## 0. 结论（建库前）

**没有就绪。** 仓库自有库为零；KiCad 自带库只能直接覆盖约四分之一的器件，主芯片全部要自建。

| 档 | 含义 | 颗数（种） |
|---|---|---|
| **A 现成可用** | 自带库符号 + 封装都有，封装已对照手册 | 14 |
| **B 封装现成，缺符号** | 封装已对照手册（多数要换成**非默认**的那个变体），符号要自建 | 13 |
| **C 有近似件，须改** | 栅格 / 外形对，但焊盘尺寸或脚序须改；或手册不在仓库无法核 | 10 |
| **D 符号 + 封装都要自建** | 自带库无任何匹配 | 11 |
| **E 料号未锁** | 无法建库 | ≈ 20 |

最关键的三点：

1. **主芯片全在 D 档**：`XAZU4EV`（SFVC784）、`ADRV9009`（BC-196-13，12 × 12 mm，0.8 mm）在自带库里**没有符号也没有封装**；最接近的 784 球 / 196 球封装尺寸都不对（见 §4），不得借用。
2. **自带库的默认封装有 3 处与手册冲突**，直接用会出错板：`TPS65400` 默认 `Texas_RGZ0048A`（EP 5.15）而手册 RGZ0048B 的 EP 是 **4.1**；`AD9545` 的 LFCSP-48 封装 EP 4.1 而手册 CP-48-13 是 **5.6**；`TPD2S300` 自带 DSBGA-9 是 0.5 mm 球距而手册 YFF 是 **0.4 mm**。
3. **两颗存储器的球阵对、焊盘不对**：D9WRW 球阵与 `BGA-200_10x14.5mm` 完全一致（L、M 两行与 6、7 两列空），但自带焊盘 0.27 mm，Micron 要求 **Ø0.35 SMD**；`MT25QU` TBGA24 栅格一致（A1 空），自带焊盘 0.32 mm，Micron 要求 **Ø0.40 SMD**。都要派生一份改焊盘的封装。

---

## 1. A 档：自带库现成可用（14）

| 器件 | 符号 | 封装 | 核对 |
|---|---|---|---|
| `TPS25730DREFR` ×2 | `Interface_USB:TPS25730D` | `Texas_REF0038A_WQFN-38-2EP_6x4mm_P0.4` | REF0038A 一致 |
| `TPS62913RPUR` ×3 | `Regulator_Switching:TPS62913` | `Texas_RPU0010A_VQFN-HR-10_2x2mm_P0.5mm` | RPU0010A 一致 |
| `STM6601CM2DDM6F` | `Power_Management:STM6601` | `TDFN-12_2x3mm_P0.5mm` | 手册 TDFN12 2 × 3 |
| `TVS2200DRVR` ×2 | `Power_Protection:TVS2200DRV` | ~~`WSON-6-1EP_2x2mm`~~ → `pascal:TI_DRV0006A_WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm`（10-08 封装审计） | tvs2200 p19 焊盘 |
| `TPD2E2U06DRLR` ×2 | `Power_Protection:TPD2E2U06DRL` | `SOT-553` | |
| `TPD4E02B04DQAR` | `Power_Protection:TPD4E02B04DQA` | ~~`USON-10_2.5x1.0mm`~~ → `pascal:TI_DQA0010A_USON-10_2.5x1mm_P0.5mm`（10-08 封装审计：3/8 脚为宽 GND 焊盘） | tpd4e02b04 p24–25 |
| `ZED-F9P` | `RF_GPS:ZED-F9P` | `RF_GPS:ublox_ZED` | |
| `RV-3028-C7` | `Timer_RTC:RV-3028-C7` | ~~`MicroCrystal_C7_SON-8_1.5x3.2mm`~~ → `pascal:MicroCrystal_C7_SON-8_1.5x3.2mm_P0.9mm_MfrLand`（10-08） | 手册 p1 推荐焊盘 0.8 × 0.5 |
| `SHT40-AD1F-R2` | `Sensor_Humidity:SHT4x` | `Sensirion_DFN-4_1.5x1.5mm_..._NoCentralPad` | 带 PTFE 膜版同外形 |
| `TMP1075DSGR` ×3 | `Sensor_Temperature:TMP1075DSG` | `Texas_DSG0008A_WSON-8` | |
| `ISM330DHCXTR` | `Sensor_Motion:ISM330DHCX` | `LGA-14_3x2.5mm_P0.5mm` | |
| `LIS2MDLTR`（DNP） | `Sensor_Magnetic:LIS2MDL` | `LGA-12_2x2mm_P0.5mm` | |
| ALPS `SKRTLAE010` ×3 | `Switch:SW_Push` | `pascal:SW_Push_1P1T-MP_NO_Horizontal_Alps_SKRTLAE010_Keepout`（官方封装副本 + 手册禁铜区 rule area，10-08） | 同料号 |
| Molex `105314-1204` | `Connector_Generic:Conn_02x02_Odd_Even` | `pascal:Molex_Nano-Fit_105314-xx04_2x02_P2.50mm_Horizontal_SD105314`（官方件副本，10-08 按 SD-105314-100 H1 改定位孔：U 基准 Ø1.625 圆孔 + 1.625 × 1.80 长圆孔） | 同系列 |

另外，阻容、磁珠（`Device:R/C/L/FerriteBead`）、晶体符号用自带通用件，0201 / 0402 / 0603 / 1206 封装齐全。

## 2. B 档：封装现成（已对照手册），缺符号（13）

| 器件 | 手册封装 | **应选**的自带封装 | 备注 |
|---|---|---|---|
| `TPS82085SILR` ×7 | SIL0008C MicroSiP 2.8 × 3 | `Package_LGA:Texas_SIL0008C_MicroSiP-8-1EP_2.8x3mm` | 是 **C** 版，不是 D 版 |
| `TPS65400QRGZRQ1` | RGZ0048B，**EP 4.1** | `VQFN-48-1EP_7x7mm_P0.5mm_EP4.1x4.1mm` | **不要**用 `Texas_RGZ0048A`（EP 5.15） |
| `AD9545BCPZ` | CP-48-13，**EP 5.6** | `QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm` | **不要**用 `LFCSP-48-1EP_7x7mm_EP4.1` |
| `AD9528BCPZ` | CP-72-6，10 × 10 | `LFCSP-72-1EP_10x10mm_P0.5mm_EP?` | 自带有 EP 5.3 / 6.15 两种；手册只给 CP-72-6 代号，**EP 须下载 ADI CP-72-6 图纸确定** |
| `NCV59748MWADJTBG` ×6 | DFN10 Case 485C，EP 2.50 × 1.80 | `WDFN-10-1EP_3x3mm_P0.5mm_EP1.8x2.5mm` | 推荐焊盘 2.64 × 1.90，可接受 |
| `SGM3833BYTQ16G/TR` | TQFN-3×3-16L，推荐 EP 1.7 | `QFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm` | |
| `9FGV0241AKILFT` | NLG24P1，EP 2.45 | `VQFN-24-1EP_4x4mm_P0.5mm_EP2.45x2.45mm` | |
| `USB3320C-EZK-TR` | 32QFN 5 × 5，EP 3.30 | `QFN-32-1EP_5x5mm_P0.5mm_EP3.3x3.3mm` | 自带只有 `USB3300-EZK` 符号，脚序不同，**不能代用** |
| `ADS7953-Q1` | DBT0038A TSSOP-38 4.4 × 9.7 | `TSSOP-38_4.4x9.7mm_P0.5mm` | |
| `TPS70933DBVR` | SOT-23-5 | `SOT-23-5` | TPS709 / 709A / 709B 三种 DBV 脚序不同，符号按无后缀版画 |
| `HD3SS3212IRKSR` | RKS0020A 2.5 × 4.5，EP 1 × 3 | `WQFN-20-1EP_2.5x4.5mm_P0.5mm_EP1x2.9mm`（onsemi 510CD） | EP 差 0.1 mm，建议复制后按 TI 焊盘改成 1 × 3 |
| `MT25QU01GBBB8E12` ×2 | TBGA24 6 × 8，5 × 5，A1 空 | `BGA-24_6x8mm_Layout5x5_P1.0mm`（栅格对） | 焊盘见 §0 第 3 点；自带 `MT25QUxxxxxx1xW7` 符号是 8 脚 PDFN 编号，**须新画 BGA 球号符号** |
| D9WRW `MT53D512M32D2DS` | 200b WFBGA 10 × 14.5 | `BGA-200_10x14.5mm_Layout12x22_P0.8x0.65mm`（栅格对） | 焊盘见 §0 第 3 点；符号 200 球按 Micron Figure 5 生成 |

## 3. C 档：有近似件，须改或须补手册（10）

| 器件 | 近似件 | 要做的事 |
|---|---|---|
| `TPD2S300YFFR` ×2 | `WLCSP-9_1.21x1.22mm_Layout3x3_P0.4mm` | 球距 0.4 对；体 1.36 mm 方，改丝印 / 禁布框；符号新画（球号 A1–C3） |
| `SK6812` 1515 ×2 | `LED:SK6812` + `LED_SK6812_EC15_1.5x1.5mm` | 符号 1 = VSS / 2 = DIN / 3 = VDD / 4 = DOUT，**须对照 1515 规格书核焊盘编号**（仓库无手册） |
| `TCM1-83X+` ×6 | `RF_Mini-Circuits:Mini-Circuits_DB1627` | 外壳 DB1627 对；核 PL-395 推荐焊盘；符号用通用变压器须按手册 1–6 脚映射 |
| `SQJ479EP` ×2 | `Transistor_FET:SQJ409EP`（PowerPAK SO-8L） | 同封装 P 沟道，**仓库无手册**，下载后核脚序再改值 |
| `BZB84-B16` ×2 | `Device:D_Zener_Dual_CommonAnode_KKA` 等 + `SOT-23` | 自带有 AKK / KAK / KKA 三种脚序，下载手册后选对；仓库无手册 |
| ~~`V15P8HM3`~~（10-08 撤） | `Device:D_Schottky` + `TO-277A` | 核 SMPC = TO-277A 脚序；仓库无手册 |
| Samtec `FTSH-105-01-x-DV-K` | `Conn_ARM_JTAG_SWD_10` + 1.27 mm 2 × 5 SMD 排针 | 自带无 FTSH 专用封装，按 Samtec 图纸加定位柱 |
| `VCC1-A3B` 33.333 MHz | 7 × 5 四焊盘振荡器系列 | 仓库无手册，下载后挑焊盘一致者 |
| `GDH04S04` 4 位 1.27 mm 拨码 | `SW_DIP_SPSTx04_..._P1.27mm`（Copal / KingTek） | 仓库无手册，大概率要自建 |
| Type-C 座 `UT12113-1240H-7H` ×2 | 符号 `Connector:USB_C_Receptacle`（24P） | 封装自带无 FIT 件，按 PDF 图纸自建（PDF 为图片，须人工读尺寸） |

## 4. D 档：符号 + 封装都要自建（11）

| 器件 | 依据 | 说明 |
|---|---|---|
| **`XAZU4EV-1SFVC784Q`** | 符号：`hardware/kicad/lib/src/xazu4ev-sfvc784-vivado2025.2-pins.csv`；封装：**AMD UG1075** | 自带 `Microchip_FCVG784` 只是同为 23 × 23 / 0.8 mm，球径、阻焊开窗不同，**禁止借用**（`hdi_bga_fanout` 门）。符号按 bank 拆单元 |
| **`ADRV9009BBCZ`** | 手册 p127 BC-196-13：12 × 12，14 × 14，0.8 mm，球径 0.40–0.50 | 自带 196 球只有 15 × 15 / 1.0 与 11 × 11 / 0.75，**都不对**。满阵可按图纸参数生成 |
| `MPM3860GQW-Z` | 手册 p19 QFN-24 4 × 6 × 1.6 推荐焊盘 | 多块异形功率焊盘，图纸为图片，须手工建 |
| `TPS62916QRPYRQ1` | RPY0014A VQFN-HR 14，2.5 × 3.0 | 异形焊盘，按 TI 图纸建 |
| `TPS259474LRPWR` | RPW0010A VQFN-HR 10，2 × 2 | 与 RPU0010A 不同，不能代用 |
| `JL-SSMP-JHD02B` ×8 | ~~仓库无手册~~ **更正**：仓库有 `JL-SSMP-JHD02B-drawing.jpg` | 图上 PCB 布局只给最小焊接区（5 × 6.1 min、内 3.2 × 4.2、信号 1.3 / 焊盘 0.4），无板边基准，不足以出封装，见 §8.3 |
| OCXO `ROM1490X` | 手册 p7 外形 14.2 × 9.2 | |
| VCXO `A0145-O-002-3` | 仓库**无手册** | 先下载 |
| `ML414H IV01E` | 手册：Ø4.8 × 1.4，带焊片 | 焊片尺寸见手册图 |
| `TUSB1044`（C2 预留） | 仓库**无手册** | 不贴可后补 |
| 屏蔽罩 / 机械孔 / 测试点 | 板框与壳体 | 不挡原理图 |

## 5. E 档：料号未锁，无法建库

> **2026-10-07 第二轮**：本档除 `PS_POR_B` 监控器、TF 座外均已锁料（[`small-parts-lock-2026-10-07.md`](small-parts-lock-2026-10-07.md)、[`connectors-fpc-b2b-fan-2026-10-07.md`](connectors-fpc-b2b-fan-2026-10-07.md)）。比较器 / 分流放大器取消。屏 FPC 座与风扇测试点用 KiCad 官方封装；`FX23L-60S-0.5SV` 已自建为 `pascal:Hirose_FX23L-60S-0.5SV`（Hirose STEP 不可再分发，仅本地）。其余为 SOT-23 / SC-70 / DRV 等标准封装，画原理图时逐个核。

`VCC_PSPLL` 1.2 V LDO ｜ F9P 3.0 V LDO ｜ RTC 3.0 V LDO + I²C 电平转换 ｜ ~~`PSHOLD` 1.8→3.3 V~~（10-07 取消）｜ `SK6812` 1.8→5 V ｜ 风扇 PWM / TACH 电平转换 ｜ F9P UART 转换 ｜ `SGM3833B` 的 Q1 / Q2 ｜ OVP / UVLO / OCP 比较器 ｜ 总电流分流放大器 + 采样电阻 ｜ `PS_POR_B` 监控器 ｜ 25 MHz（`9FGV0241`）与 24 MHz（`USB3320`）晶体 ｜ 新电源链全部电感 ｜ 9009 子域磁珠 ｜ TF 座 ｜ M.2 2230 M-key 座（10-07 锁 TE `1-2199230-5`，二供 Foxconn 同焊盘；封装 `pascal:TE_M.2_1-2199230-x_M-Key_Socket_H4.2mm` + TE STEP 已建（10-07）；自带 `Connector_PCBEdge:M.2_*` 是**卡侧金手指**，不是座子）｜ 屏 33P FPC 座 ｜ 风扇 4P 座 ｜ DF40（是否保留未定）｜ 按键 / TF / 射频口 ESD。

见 [`schematic-readiness-2026-10-01.md`](schematic-readiness-2026-10-01.md) 1.5 / 1.6 / 1.8。

## 6. 建库顺序（建议）

1. **项目库骨架**：`hardware/kicad/lib/pascal.kicad_sym` + `pascal.pretty/`，登记到工程 `sym-lib-table` / `fp-lib-table`。所有改过的派生封装放这里，不改 KiCad 自带库。
2. **主芯片**：XAZU4EV 符号（由 CSV 脚本生成，按 bank 拆单元）；SFVC784 封装（UG1075）；ADRV9009 符号 + BC-196-13 封装；D9WRW 符号 + 改焊盘封装。这一组决定 05 / 07 / 09 / 10 页。
3. **电源**：`TPS65400`、`MPM3860`、`TPS82085`、`NCV59748`、`TPS62916`、`TPS259474L`、`TPS70933`、`SGM3833B` 符号与两颗异形封装（02 / 03 页）。
4. **时钟**：`AD9528`（先补 CP-72-6 图纸）、`AD9545`、`9FGV0241`、OCXO、VCXO（04 页）。
5. **接口与人机**：`USB3320C`、`HD3SS3212`、`TPD2S300`、`ADS7953`、`MT25QU` BGA、Type-C 座、SSMP（06 / 08 / 12 页）。
6. 补下载缺失手册：`SQJ479EP`、`BZB84-B16`、`V15P8HM3`、`JL-SSMP-JHD02B`、Taitien `A0145`、Vectron `VCC1`、`SK6812` 1515、`GDH04S04`、Samtec `FTSH-105`、`TUSB1044`、ADI CP-72-6 图纸。

## 7. 复核方法（可重跑）

D: 构建树 `D:\pascal-build\kicad-check\`：`idx.py` 生成自带库符号 / 封装索引（`symidx.txt` / `fpidx.txt`），`pkg.py` / `pages.py` 抽手册封装段，`render.py` 渲染图纸页。不入库。

---

## 8. 建库结果（2026-10-01 下午）

### 8.1 库与工具

| 路径 | 内容 |
|---|---|
| `hardware/kicad/lib/pascal.kicad_sym` | 34 个符号（生成物，勿手改） |
| `hardware/kicad/lib/pascal.pretty/` | 22 个封装（生成物，勿手改） |
| `hardware/kicad/lib/src/pins/*.csv` | 每颗器件的引脚表：`number,name,type,side[,unit]`，`-` 行 = 符号上空一格；均从手册引脚表逐脚录入 |
| `hardware/kicad/lib/src/land/TI_*.json` | TI 推荐焊盘 / 钢网矢量（mm），由 `extract_ti_land.py` 从手册 PDF 抽取 |
| `hardware/kicad/lib/tools/gen_pascal_lib.py` | 生成器：CSV + JSON + AMD `xczu4evsfvc784pkg.txt` → 符号库 + 封装库 |
| `hardware/kicad/lib/tools/extract_ti_land.py` | TI 焊盘矢量抽取：按已知脚距逐页标定比例（TI 标的 "SCALE nnX" 不可信），再按页面上的脚号文字核对编号 |
| `hardware/kicad/lib/tools/lib_smoke_test.py` | 把全部符号的全部单元摆到一张临时图上跑 ERC（临时工程放 D:，不入库） |

工程 `pascal-sdr-min/sym-lib-table`、`fp-lib-table` 已登记 `pascal` 库（`${KIPRJMOD}/../lib/...`）。

符号约定：
- 2.54 mm 栅格；BGA 器件引脚长 5.08 mm（球号放得下），其余 2.54 mm。
- 同一单元内同名的电源 / 地 / 开关节点引脚叠放：第一只保留真实电气类型，其余为**隐藏 passive**，避免隐藏 power_in 生成隐式全局网络。
- NC / DNC / DNU 引脚不叠放。
- 器件名用 BOM 映射表里的订货号，没写订货号的（`AD9545`、`ROM1490X`、`SK6805-1515`）只用型号，不自编后缀。

### 8.2 器件清单

| 器件 | 符号 | 封装 | 依据 |
|---|---|---|---|
| `XAZU4EV-1SFVC784Q` | `pascal:` 11 单元：HP 64 / 65 / 66、HD 43+44、HD 45+46、PS MIO 500–502、PS 配置 503 + bank 0 + SYSMON、PS DDR 504、GTH 224、PS-GTR 505、核电 + GND | `pascal:Xilinx_SFVC784_…_Pad0.4mm_NSMD` | AMD pkg.txt（784 脚全部分配，脚本断言）；UG1075 v1.13 Fig 5-9 p254 外形 + Table 9-1 p297：焊盘 0.40 NSMD / 阻焊 0.50；p298 钢网 0.50 |
| `ADRV9009BBCZ` | `pascal:` 3 单元：RF 模拟 / JESD+SPI+GPIO / 电源地 | `pascal:ADI_BC-196-13_…_Pad0.3556mm_NSMD` | 手册 Table 5 p17–22（196 球）；p127 外形。**焊盘取自 ADRV9009-W/PCBZ Rev B 的 U101**：铜 Ø0.014 in（0.3556）、阻焊 Ø0.019 in（单边 +0.0635，NSMD）、钢网 Ø0.014 in（1:1），`l1_primary` / `mask_prm` / `paste_prm` 各 196 个闪光点；评估板 U101 网络名与本库引脚表逐球比对，地 / 非地 0 处不符 |
| `MT53D512M32D2DS-053`（D9WRW） | `pascal:` 3 单元：通道 A / 通道 B / 电源+ZQ+RESET | `pascal:Micron_WFBGA-200_…_Pad0.35mm` | Micron Figure 6 p22 x32 球图；p25 外形。球位与自带 `BGA-200_10x14.5mm` 逐球一致，仅焊盘 0.27 → 0.35 |
| `MT25QU01GBBB8E12-0AUT` | `pascal:` | `pascal:Micron_TBGA-24_…_Pad0.4mm` | Fig 4 p9（A1 空） |
| `TPS65400QRGZRQ1` | `pascal:` | `pascal:TI_RGZ0048B_VQFN-48-1EP_7x7mm_P0.5mm_EP4.1x4.1mm`（10-08 按 p75 焊盘 / p76 钢网重建） | p4–5；EP 49 = PGND |
| `AD9545` | `pascal:` | 自带 `QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm` | p37–40 |
| `AD9528BCPZ` | `pascal:` | 自带 `LFCSP-72-1EP_10x10mm_P0.5mm_EP5.3x5.3mm` | p17–19；**CP-72-6 图纸 EP 5.15 / 5.30 / 5.45 SQ**（§3 的 "EP?" 已关闭） |
| ~~`NCV59748MWADJTBG`~~（10-08 停用，库件保留） | `pascal:` | `pascal:onsemi_485C_DFN-10-1EP_3x3mm_P0.5mm_EP1.9x2.64mm`（10-08 按 p12 推荐焊盘） | EP 11 与 GND 叠放 |
| **`NCV59744MNADJTBG`** ×6（10-08） | `pascal:NCV59744MNADJTBG`（`src/pins/NCV59744.csv`，手册 p2 引脚表） | `pascal:onsemi_485DB_QFN-20-1EP_5x5mm_P0.65mm_EP3.3x3.3mm`（p11：20 × 0.40 × 0.78 @ 0.65，外跨 5.30，EP 3.30，钢网 9 × 0.90 ≈ 67 %） | IN 5–8 / OUT 1、18–20 / FB 16 / SS 15 / EN 11 / GND 12 + EP 21 / BIAS 10 / PG 9 / NC 2–4、13、14、17（passive，可接 GND） |
| `SGM3833BYTQ16G` | `pascal:` | `pascal:SGMicro_TQFN-16-1EP_3x3mm_P0.5mm_EP1.7x1.7mm`（10-08 按 p12） | EP 17 与 AGND 叠放 |
| `9FGV0241AKILFT` | `pascal:` | `pascal:Renesas_NLG24P1_VFQFPN-24-1EP_4x4mm_P0.5mm_EP2.45x2.45mm`（10-08 按 p14） | EP 25 = GND |
| `USB3320C-EZK-TR` | `pascal:` | `pascal:Microchip_32QFN-5x5B_QFN-32-1EP_5x5mm_P0.5mm_EP3.3x3.3mm`（10-08 按 p65 焊盘 / 钢网表） | Table 2-1；VDD18 为外部 1.8 V 输入；VDD33 按与 VBAT 并接外部 3.3 V 标 power_in |
| `ADS7953-Q1` | `pascal:` | 自带 `TSSOP-38_4.4x9.7mm_P0.5mm` | |
| `TPS70933DBVR` | `pascal:` | `pascal:TI_DBV0005A_SOT-23-5`（10-08；全部 TI DBV 器件改用 TI 焊盘 1.1 × 0.6、跨距 2.6） | 无后缀版脚序 |
| `HD3SS3212IRKSR` | `pascal:` | `pascal:TI_RKS0020A_VQFN-20-1EP_2.5x4.5mm_P0.5mm_EP1x3mm` | p20 外形、p21 焊盘、p22 钢网（EP 两窗 0.95 × 1.31 @ y ±0.76，83 %） |
| `TPS82085SILR` | `pascal:` | `pascal:TI_SIL0008C_MicroSiP-8-1EP_2.8x3mm_P0.65mm_EP1.1x1.9mm_SMD`（EP = 9；10-08 改为 p21 阻焊定义焊盘 + p22 钢网） | |
| `MPM3860GQW-Z` | `pascal:` | `pascal:MPS_MPM3860_QFN-24_4x6mm` | p19 推荐焊盘（坐标值，图不按比例）；多脚合并焊盘：第一脚号带完整铜皮，其余脚号为仅 F.Cu 的小连接焊盘 |
| `TPS62916QRPYRQ1` | `pascal:` | `pascal:TI_RPY0014A_VQFN-HR-14_3x2.5mm` | p36 焊盘 + p37 钢网矢量；脚 10 为阻焊定义（SMD） |
| `TPS259474LRPWR` | `pascal:` | `pascal:TI_RPW0010A_VQFN-HR-10_2x2mm` | p73 焊盘 + p74 钢网矢量（脚 5/6 各两窗） |
| `TPD2S300YFFR` | `pascal:` | `pascal:TI_YFF0009_DSBGA-9_…_P0.4mm` | 0.23 NSMD，钢网 0.25 方 R0.05 |
| `SK6805-1515`（BOM 写 `SK6812` 1515） | `pascal:` | `pascal:LED_SK6805-1515_1.5x1.5mm` | Normand SPC/EC15 Rev 02 p3：1 DIN / 2 VDD / 3 DOUT / 4 GND；焊盘 0.5 × 0.5、间隙 0.4（中心 ±0.45）；俯视 4 左上、3 右上、1 左下、2 右下。自带 `LED_SK6812_EC15` 焊盘尺寸相同但脚号是另一种（1 = VSS），不用 |
| MCU 状态灯 `APHB1608CGKSURKC`（2026-10-09） | 自带 `Device:LED_Dual_KAKA`（1 K1 / 2 A1 / 3 K2 / 4 A2） | `pascal:LED_Kingbright_APHB1608_1.6x0.8mm` | Kingbright DSAK6423 V.14A p1：两颗独立管芯，绿 K/A = 1/2、红 K/A = 3/4，与 KAKA 符号脚号一致；推荐焊盘 0.5 × 0.4、外廓 1.7 × 1.1（中心 ±0.6 / ±0.35）；俯视 4 左上、3 右上、2 左下、1 右下。自带库只有 `APHBM2012`（2.0 × 1.25），不能借用。3D：10-10 起用外形盒 1.6 × 0.8 × 0.65 |
| OCXO `ROM1490X` | `pascal:` | `pascal:OCXO_ROM1490X_14.2x9.2mm` | p7（6.5 mm 高版本） |
| VCXO Crystek **`CVHD-950X-122.880`**（2026-10-06 改锁） | `pascal:`：1 VC / 2 GND / 3 OUT / 4 VDD | `pascal:Oscillator_Crystek_CVHD-950_14.2x9.14mm` | CVHD-950 Rev Z p3 建议焊盘：1.27 × 2.28、列距 5.08、行距 7.11（均为中心距，已用矢量坐标核对）；俯视 1/2 下排、4/3 上排。外形 14.2 × 9.14 × 5.3 mm max；无 E/D 脚 |
| ~~VCXO Taitien `A0145-O-002-3`~~（2026-10-06 已从库移除） | ~~1 VC / 2 EN / 3 GND / 4 OUT+ / 5 OUT− / 6 VDD~~ | ~~`Oscillator_Taitien_A0145_7.0x5.0mm`~~ | 无公开规格书。ADRV9009-W/PCBZ Rev B 的 Y401 就是这颗（BOM 第 124 行，`PECL/LVDS OSCILLATOR VT TYPE`，ADI 封装名 `YSML276W197H71`）：焊盘 0.071 × 0.079 in（沿 2.54 脚距方向 1.80），两排中心距 4.0，阻焊 +0.0635，钢网 1:1；脚功能取自评估板网络名，VDD 为 3.3 V。**输出电平（LVPECL / LVDS）与 EN 极性仍须向 Taitien 要规格书确认** |
| PS_REF_CLK `VCC1-H3D-33M3333000` | `pascal:`：1 E/D / 2 GND / 3 OUT / 4 VDD | `pascal:Oscillator_Microchip_VCC1_LDFN-4_7.0x5.0mm` | DS20007124A p10 脚表、p13 推荐焊盘 1.8 × 2.0、5.08 × 4.0。料号见 §8.3 |
| 拨码 **Nidec `CVS-04TB`**（**10-08 起本板不用**，封装保留在库；2026-10-06 改锁，~~TE `GDH04S04`~~ 封装已删） | 自带 `Switch:SW_DIP_x04` | `pascal:SW_DIP_SPSTx04_Nidec_CVS-04TB_5.0x6.1mm_P1.0mm` | Nidec CVS 目录 p3：信号焊盘 0.5 × 1.2、节距 1.0、两排内缘 4.7（中心 ±2.95）；接地脚 0.7 × 0.7 ×4（中心 ±2.45, ±2.15，编号 `MP`，接 GND）；已用矢量坐标核对。开关 n 接脚 n 与 9−n，ON 朝 5–8 脚一侧。本体 5.0 × 4.7（含脚 6.1）× 1.45 |
| `TCM1-83X+` | `pascal:` | 自带 `RF_Mini-Circuits:Mini-Circuits_DB1627`（与 PL-395 一致） | 3 一次侧同名端、2 一次侧（地）、5/4 二次侧、1/6 不用 |
| ~~`V15P8HM3`~~（10-08 撤，符号留库） | `pascal:`（A, A, K） | 自带 `TO-277A`（与 Vishay 推荐焊盘一致） | 1/2 = 阳极，片 = 阴极 |
| `LTC4368-2`（LTGTJ，10-08 加） | `pascal:LTC4368IMS-2` | `pascal:ADI_MS10_MSOP-10_3x3mm_P0.5mm`（新建：p19 推荐焊盘 10 × 0.889 × 0.305，内距 3.20–3.45 取 3.325） | p7 脚表：1 VIN / 2 UV / 3 OV / 4 RETRY / 5 GND / 6 SHDN / 7 FAULT / 8 VOUT / 9 SENSE / 10 GATE |
| `LM74700QDBVRQ1`（M747，10-08 加） | `pascal:LM74700QDBVRQ1` | `pascal:TI_DBV0006A_SOT-23-6`（与 p34 焊盘一致） | 1 VCAP / 2 GND / 3 EN / 4 CATHODE / 5 GATE / 6 ANODE |
| `SQJQ900E`（10-08 加） | `pascal:SQJQ900E`（2 单元） | `pascal:Vishay_PowerPAK_8x8L_Dual`（新建：p9 焊盘图；漏极 D1 = 5 左、D2 = 6 右；每块漏极 4 窗钢网约 66 %） | p1：1 G1 / 2 S1 / 3 S2 / 4 G2（引脚距 2.00，p8 e）；Vishay STEP 有授权限制，未挂 3D |
| `WSL2726` 3 mΩ（10-08 加） | `pascal:WSL2726`（I1 / I2 / S1 / S2） | `pascal:R_Vishay_WSL2726_Kelvin`（新建：p2 a 5.71 / b 2.69 / c 0.89 / d 0.89 / w 7.62） | 1/2 电流、3/4 检测；高 2.79 ±0.2 mm，超 2.7 mm 限高，须放 Nano-Fit 局部高区；未挂 3D |
| `SMAJ24CA` / `BZT52C15-7-F`（10-08 加） | 自带 `Device:D_TVS` / `Device:D_Zener` | 自带 `Diode_SMD:D_SMA` / `Diode_SMD:D_SOD-123` | 手册 `docs/datasheet/{SMAJ24CA,BZT52C15}/` |
| `ML414H IV01E` | 自带 `Device:Battery_Cell` | `pascal:Battery_ML414H_IV01E` | p13 焊片布局（相对电芯中心） |
| Samtec `FTSH-105-01-x-DV-K` | 自带 `Conn_ARM_JTAG_SWD_10` | `pascal:Samtec_FTSH-105-01-x-DV-K_2x05_P1.27mm` | Rev H Fig 1：焊盘 0.74 × 2.79，外缘 6.86；-K 无定位柱。**10-07 起本板不用**（改 TC2050，封装保留在库） |
| Tag-Connect TC2050（JTAG + UART0 合一，10-07） | 自建 10 脚符号或 `Conn_02x05_Odd_Even` | `pascal:Tag-Connect_TC2050-IDC-NL_2x05_P1.27mm_Vertical_with_bottom_clip_NoTracks`（官方副本，两排间 keepout 改为禁走线，按 FP 图 Note 1；10-08） | 无料焊盘；脚位见 `handheld-terminal-min-system` §4.7 |
| ~~`SQJ479EP`~~（10-08 撤，封装留库） | 自带 `Transistor_FET:SQJ409EP` 改值 | `pascal:Vishay_PowerPAK_SO-8L_Single_MinPad`（10-08 按 p9 推荐最小焊盘重建） | 手册已下载核对：1–3 S / 4 G / 5 D |
| ~~`BZB84-B16`~~（10-08 撤） | 自带 `Device:D_Zener_Dual_CommonAnode_KKA` | 自带 `SOT-23` | 1 K1 / 2 K2 / 3 公共阳极 |
| `SS34`（10-08 加） | 自带 `Device:D_Schottky` | 自带 `Diode_SMD:D_SMA` | 色环 = 阴极 = 脚 1；手册 `docs/datasheet/SS34/` |
| Type-C 座 `UT12113-1240H-7H` ×2 | 自带 `Connector:USB_C_Receptacle`（外壳 `SH`） | `pascal:USB_C_Receptacle_FIT_UT12113-1240H-7H` | DWG 327-0000-3928 第 2 页（矢量，坐标直接取自图形路径并与标注核对）：24 × 0.27 × 0.90 两排错位 0.25，定位孔 Ø0.70 圆 + 0.85 × 0.70 长圆，8 条金属化外壳槽（L 形用两条长圆叠成）。推荐板厚 1.2，本板 1.55（用户已接受）；0.50 金属化槽嘉立创可做。见 [`typec-foxconn-ut12113-2026-09-24.md`](typec-foxconn-ut12113-2026-09-24.md) §6 |
| 板端射频座 `GPPO-JHD12` ×8（第二货源 `JL-SSMP-JHD02B`） | 自带 `Connector:Conn_Coaxial`（1 中心针 / 2 外壳） | `pascal:RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm` | Gwave JHD12 图：板边槽 3.15 × 4.2、信号焊盘 0.4、净空 1.3；地焊接区 5 × 6.1 取自同外形的极连图。槽画在 Edge.Cuts，两侧 L 形地焊盘每块同时挂 F+B 并标 castellated（槽壁金属化），信号焊盘下 In1.Cu 禁布。摆位时板框要在槽口处断开接上。`J1102`（180°）板上地焊盘只留 F，见 [`rf-connector-gppo-jhd-eval-2026-10-05.md`](rf-connector-gppo-jhd-eval-2026-10-05.md) §6 |

### 8.3 仍未解决（不能自己补）

| 器件 | 卡点 | 下一步 |
|---|---|---|
| `TUSB1044`（C2 预留） | **10-08 已建**符号 + RNQ0040A 封装 | 首版不贴，PCB 留岛 |

已关闭（2026-10-06）：
- **VCXO 改锁 `CVHD-950X-122.880`**（当日下午，替代上午的 `VTEMALJANF`）：按 Crystek CVHD-950 Rev Z 建符号与封装；A0145 与 VTEM 的符号、封装、脚表均已删除。见 [`vcxo-crystek-cdi-2026-10-06.md`](vcxo-crystek-cdi-2026-10-06.md)。

已关闭（2026-10-05）：
- **板端射频座 ×8**：用户锁 Gwave **`GPPO-JHD12`**（极连 `JL-SSMP-JHD02B` 同外形，作第二货源）。按 JHD12 图纸（槽 3.15 × 4.2、信号 0.4 / 1.3）加极连同款图的焊接区（5 × 6.1）建 `pascal:RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm`，详见 [`rf-connector-gppo-jhd-eval-2026-10-05.md`](rf-connector-gppo-jhd-eval-2026-10-05.md) §6。同日用户确认 JHD12 为全擒纵、嘉立创可做板边缺口槽壁镀覆。
- **Type-C 座 `UT12113-1240H-7H`**：之前说"客户图为图片、读数风险高"不对，入库 PDF 是矢量图，坐标可直接取。按第 2 页建库（§8.2）。用户另给的 `UT12113-11601/11602-7H` 图是别的料，没用。之前写的"沉板式"也不对，图注为板上安装。

已关闭（2026-10-01 晚）：
- **ADRV9009 焊盘**：原先按惯例取 Ø0.40 NSMD，现按 ADI 评估板 Gerber 改为 **Ø0.3556 NSMD / 阻焊 Ø0.4826 / 钢网 1:1**（§8.2）。0.8 mm 球距下焊盘间隙由 0.40 增到 0.444，扇出更宽松。
- **`SK6812` 1515** → 订货型号 `SK6805-1515`（Normand），手册 `docs/datasheet/SK6805-1515/`。VDD 3.5–5.5 V（典型 5.2 V），VIH = 0.7 VDD，**1.8 → 5 V 电平转换仍然要**。
- **VCXO `A0145`**：用评估板 Y401 数据建库（§8.2），只剩输出电平 / EN 极性待规格书。
- **`GDH04S04`**：用 TE 目录页焊盘建库（§8.2）。
- **`VCC1-A3B` 5 V 料** → 改用 **`VCC1-H3D-33M3333000`**（1.8 V、15 pF、三态、±50 ppm、−40~85 °C、33.3333 MHz），前提是 bank 503 `VCCO_PSIO3` = 1.8 V（与 MIO 三个 bank 统一）。该料号出现在 Microchip PCN GBNG-08SJPK200 受影响料号表里（`docs/datasheet/VCC1/`），分销商有货。若 bank 503 改 3.3 V，则用 **`VCC1-B3D-33M3330000`**（3.3 V，同表，Digi-Key / Mouser 有货），焊盘相同。同表另有 1.8 V 的 `VCC1-H3R-33M3330000`（−55~125 °C）、`VCC1-H3F-33M3333333`（±25 ppm）。33.3333 MHz 与 33.333 MHz 对 PS 无实质区别，Vivado PS 输入时钟按实际值填。

### 8.4 校验

| 项 | 结果 |
|---|---|
| 引脚 / 球数对账 | XAZU4EV 784、ADRV9009 196、D9WRW 200、MT25QU 24，符号与封装逐一相等（生成器断言 + 回读计数）；全库 1 620 只引脚 |
| `kicad-cli sym upgrade --force` / `fp upgrade --force` | 全部解析并按 KiCad 10 格式回写，符号 25 / 封装 18（2026-10-05 加 GPPO-JHD12、UT12113-1240H；castellated 属性与 In1.Cu 禁布区回写后保留），焊盘数不变 |
| SVG 目检 | MPM3860 与 p19 推荐焊盘逐块一致；RPY / RPW / RKS 形状与 TI 图一致；XAZU4EV HP bank 按字节组分列 |
| ERC 冒烟（39 个单元同图，不连线） | 只有预期类型：pin_not_connected 1118、pin_not_driven 193、power_pin_not_driven 138、lib_symbol_issues 39（临时图无工程文件）；**无 pin_to_pin、无重复脚、无叠脚冲突** |
| 2026-10-07 M.2 座 | 新增 `TE_M.2_1-2199230-x_M-Key_Socket_H4.2mm`（封装 19）：fp upgrade 通过、71 焊盘；首个挂 3D 的项目封装（`pascal.3dshapes/TE_1-2199230-5.step`），kicad-cli 3D 渲染对位通过，见 `m2-socket-2026-10-07.md` §3 |
| 未做 | 其余项目封装 3D 未挂；封装未在 PCB 里做 DRC（须等布局） |

### 8.5 大器件拆单元（2026-10-08）

判据：单个单元画出来超过约 35 行（A4 竖向约 60 行、A3 约 90 行），或可见引脚超过约 50 根，就按功能拆分。同名引脚已经叠成一根，所以按行数判断，不按引脚数。

| 器件 | 拆分前 | 拆分后（行数 / 可见脚） |
|---|---|---|
| `XAZU4EV` PS MIO | 1 单元 44 行 / 81 | 3 单元：bank 500 / 501 / 502 各 15 行 / 27（每个 bank 带自己的 VCCO，三个 bank 电压可以不同） |
| `XAZU4EV` PS DDR | 1 单元 85 行 / 137 | 3 单元：字节通道 0–3（DQ0–31 + VCCO）25 / 45；字节通道 4–8（DQ32–71，x32 LPDDR4 不用，整页打不连接标记）35 / 55；命令 / 地址 22 / 37 |
| `ADRV9009` 数字 | 1 单元 46 行 / 70 | 2 单元：JESD204B / 时钟 18 / 28；SPI / 控制 / GPIO 24 / 42 |
| `AD9528` | 1 单元 38 行 / 69 | 2 单元：PLL / 参考 / 控制 22 / 27；OUT0–13 + 各自 VDDn（Table 21：VDDn = Output n 驱动 / 分频电源，与输出对齐画）28 / 42 |
| `TPS65400` | 1 单元 29 行 / 45 | 5 单元：控制 / 偏置 19 行；Buck 1–4 各 5 行（PVINn、ENSWn、PGNDn、SW、CB、VFB、COMP、SS/PG），每路可以和自己的电感、反馈电阻画在一起 |

`XAZU4EV` 由 11 个单元变为 15 个，`ADRV9009` 由 3 个变为 4 个（电源 / 地变为第 4 单元）。其余符号最大不超过 30 行，保持不拆：`AD9545` 25 行、`USB3320` 26 行、`TUSB1044` 22 行、`ADS7953` 21 行、`MT25QU` 20 行；`XAZU4EV` 的 HP / HD bank、配置、GTH / GTR、核心电源单元都不超过 30 行；`D9WRW` 每个单元不超过 24 行。官方库的 `ZED-F9P` 隐藏了 GND / Reserved 引脚，只有 23 行；`TPS25730D` 34 脚，也不拆。

同时修正生成器：多单元符号的 Reference / Value 改按所有单元的最大外框摆放（原来按单元 1 摆放，比单元 1 高的单元上文字会压住符号主体）；`ADRV9009` 封装的焊盘按行列排序输出，不再随 CSV 行序变化。

校验：全库 35 个符号的「引脚号 → 引脚名 / 电气类型」映射与拆分前逐脚一致（含叠脚的隐藏引脚）；BC-196 的 196 个焊盘坐标不变；`lib_smoke_test.py` ERC（59 个单元同图）只有 pin_not_connected / pin_not_driven / power_pin_not_driven / lib_symbol_issues 这些预期类型，无 pin_to_pin、无重复脚。

重跑：

```
py -3 hardware/kicad/lib/tools/extract_ti_land.py      # 需 PyMuPDF + LFS 手册
py -3 hardware/kicad/lib/tools/gen_pascal_lib.py
py -3 hardware/kicad/lib/tools/lib_smoke_test.py --out D:\pascal-build\kicad-check\erc
```
