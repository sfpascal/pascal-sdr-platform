# 原理图开工就绪度（2026-09-24）

> **已被 [`schematic-readiness-2026-10-01.md`](schematic-readiness-2026-10-01.md) 取代。** 本页保留作历史；其中 5V_RF / 5V_CLK、`TPS82085` ×5、`NCV59748` ×N 等已过时。

对照：`handheld-terminal-min-system.md` §11/§13、`bom-audit-2026-09-23.md`、`current-bom-min-system-map.md`、`power-architecture-2026-09-22.md`、各选型文档、`hardware/kicad/` 状态。

## 总结论

| 问题 | 判定 |
|---|---|
| **器件是否全部就绪？** | **否**。核心岛约 20+ 项已锁 MPN；电源/时钟/接口仍有硬缺口；阻容感明细未建。 |
| **能否开始画原理图？** | **不能全面开画（BLOCKED）**。可建空工程 + 符号库；01/03/04/05 符号可画。**电流预算**仍挡电源页连线。不要细排布局。 |
| **最近的开工门槛** | ①–⑤ 主芯片/座/OCXO 脚位 ✅；⑥ **各轨电流预算 → `NCV59748` 数量**。 |

文档红线（§13）：**壳体 SMA 坐标未定前不要细排布局。** 板边 7+1 已冻；OCXO 脚号已冻；u-blox 已定为 `ZED-F9P-15B-00`。

`hardware/kicad/` 仍空（仅 `.gitkeep`）——尚无 designator 级 BOM。

---

## 1. 已锁 MPN（可进原理图符号 / 可采购询价）

| 功能 | MPN | 数量口径 | 风险 |
|---|---|---|---|
| MPSoC | `XAZU4EV-1SFVC784Q` | 1（焊盘可预留 5EV） | XA 长周期、零库存 |
| LPDDR4 | `MT53D512M32D2DS-053 AUT:D`（D9WRW） | 1 | IBIS 已到位（z11m） |
| QSPI NOR | `MT25QU01GBBB8E12-0AUT`（RW320） | **2** | 用户有料；dual-parallel = 256 MB |
| 射频收发 | `ADRV9009BBCZ` | 1 | ✅ 库存丝印已确认（[`adrv9009-silk-verify.md`](adrv9009-silk-verify.md)） |
| JESD 时钟 | `AD9528BCPZ` | 1 | 库存，核封装 |
| 系统时钟 | `AD9545` | 1 | 订货后缀未细化 |
| OCXO | Rakon `ROM1490X` @ 38.88 MHz，3.3 V，§7.0 CMOS 3.3 V，高 6.5 mm | 1 | 脚位已冻；**工厂订货号询 Rakon** |
| GNSS | `ZED-F9P-15B-00` | 1 | 周边器件未齐 |
| PD Sink | `TPS25730DREFR` | **2**（C1/C2） | strap 择优行为 `[待核]` |
| 入口 PMIC | `TPS65400QRGZRQ1` | 1 | 只做数字第一级；电感须重算 |
| 常电 3.3 V | `TPS70933DBVR` | 1 | STM6601；EN 悬空，勿接 VIN |
| GTR 参考钟 | `9FGV0241AKILFT` | 1 | USB3+PCIe 100 MHz；晶体未锁 |
| 射频巴伦 | `TCM1-83X+` | **4 实贴 + 2 ORx 焊盘** | 全频谱；π 值未填 |
| 核电 | `LP87524-Q1` | 1 | ≠ 库存 LP87525A |
| 点负载 / MGT | `TPS82085SILR` | **5** | VCU + MGTAVCC/AVTT + PS GTR；LCSC C465728 |
| 5V_RF / 5V_CLK | `TPS62913RPUR` | **2** | 低噪声 5.0 V |
| 1P3_RF | `TPS62916QRPYRQ1` | 1 | VIN 直降 1.3 V，6 A；**可获取** |
| VCXO 122.88 MHz | `A0145-O-002-3-122.88000MHz` | 1 | 交期 USER_REVIEW |
| ULPI PHY | `USB3320C-EZK-TR` | 1 | 评估/首版；只做 USB2 |
| C1 SS mux + ESD | `HD3SS3212IRKSR` + `TPD4E02B04DQAR` | 1+1 | SEL←`TPS25730` |
| RF/CLK LDO | `NCV59748MWADJTBG` | N `[待定]` | 3.3V_RF 余量紧 |
| 轨监测 ADC | `ADS7953-Q1` | **1** | 16 路用满；口级 VBUS 不进 ADC（2026-09-24） |
| 反接 MOSFET | `SQJ479EP` | **2** | 每口一套（2026-09-24） |
| Vgs/OVP | `BZB84-B16` | **2** | 随 SQJ（2026-09-24） |
| 测试口 OR-ing | ~~`V15P8HM3`~~ → `LTC4368-2` + `LM74700` + `SQJQ900E` + `WSL2726` + `SMAJ24CA` + `BZT52C15-7-F` | 1 套 | 10-08 换，见 `vin-protection-stock-eval-2026-10-08.md` |
| 测试电源座 | Molex `105314-1204` | 1 | |
| 温湿度 | `SHT40-AD1F-R2`（3.000.820） | 1 | 须原厂，禁兼容件 |
| 板温 | `TMP1075DSGR` | **3** | |
| IMU | `ISM330DHCXTR` | 1 | 9 轴 `LIS2MDLTR` 首版 DNP |
| PS_REF_CLK | `VCC1-A3B` 33.333 MHz | 1 | 库存 |
| 调试头 | Samtec `FTSH-105` | 1 | 库存 |
| 射频座 | **`JL-SSMP-JHD02B`** | **8** | 极连 SSMP 全擒纵；封装描官网图；跳线 MPN 未锁。否决 SMP `JL-SMP-JHD01B-L` |
| 状态灯 | 库存 `SK6812` 1515 5 V ×2 | 2 | 需 1.8→5 V 电平转换 |
| RTC | `RV-3028-C7` + `ML414H IV01E` | 1+1 | 仍须 3.0 V LDO + I²C 转换 |
| 开关机控制器 | `STM6601AQ2BDM6F` | 1 | 常电已锁 `TPS70933`；PSHOLD 转换未锁 |
| SYS 高侧 eFuse | `TPS259474LRPWR` | 1 | ILIM ≈ 5 A；OVLO 接地 |
| 口级 TVS（Type-C） | `TVS2200DRVR` + `TPD2S300YFFR` + `TPD2E2U06DRLR` | **2+2+2 焊盘** | C1 D± 实贴；SS 仍 `TPD4E02B04` ×1 |
| Type-C 座 | FIT `UT12113-1240H-7H` | **2** | 客户图 CH 2.42；封装按第 2 页 |

---

## 2. 库存可画但须先核实（半就绪）

| 项 | 状态 | 挡住什么 |
|---|---|---|
| Type-C `UT12113-1240H-7H` | 图纸已入库；按第 2 页建封装 | 勿套 `1250C` 焊盘 |
| 4 位拨码 `GDH04S04` | 可用 | BOOT |
| micro SD 槽 C1-0087 | CD 脚未核 | TF 页 |
| 轻触开关通用件 | 行程/防误触未核 | 人机页 |
| 磁珠 120 Ω | 未必满足 9009 七子域 | 射频电源页 |
| 电感 IHLP / DFE… | 按旧电源链选的 | **禁止照搬**，须按新 PMIC 重算 |

---

## 3. 硬缺口（电路不闭合 → 挡原理图）

### 3.1 完全未选型（优先）

| # | 缺口 | 为何挡画图 |
|---|---|---|
| 1 | ~~5V_RF 独立 buck~~ | ✅ `TPS62913RPUR` @5.0 V |
| 2 | ~~5V_CLK 独立 buck~~ | ✅ `TPS62913RPUR` @5.0 V（OCXO/AD9545） |
| 3 | ~~122.88 MHz VCXO~~ | ✅ Taitien A0145 + MABA；5V_CLK → LDO（样板原方案） |
| 4 | ~~**MGTAVCC 0.9 V**~~ | ✅ `TPS82085SILR` @0.90 V（2026-09-24） |
| 5 | ~~**屏幕 4 组电源**~~ | ✅ `SGM3833B`（ELVDD/ELVSS，SWIRE），3.3V_DIG 输入；屏接口改 QSPI、33P FPC 直连（2026-09-25，见 [`amoled-power-sgm3833-2026-09-25.md`](amoled-power-sgm3833-2026-09-25.md)） |
| 6 | ~~**ULPI PHY**~~ | ✅ 评估：`USB3320C-EZK-TR` |
| 7 | ~~**按键开关机控制器**~~ | ✅ `STM6601AQ2BDM6F`；仍须常电 3.3 V LDO 与 `PSHOLD` 转换符号 |
| 8 | ~~**外置 I²C RTC + 电芯**~~ | ✅ `RV-3028-C7` + `ML414H IV01E`；仍须 3.0 V LDO 与 I²C 转换符号 |
| 9 | ~~**GTR 参考时钟**~~ | ✅ `9FGV0241AKILFT`；仍须 25 MHz 晶体符号 |
| 10 | ~~**巴伦 ×4（+ORx）**~~ | ✅ `TCM1-83X+`；π 匹配值仍待 s1p，不挡符号 |
| 11 | ~~**ESD/TVS 阵列**~~ | ✅ Type-C 套件已锁（`TVS2200` / `TPD2S300` / `TPD2E2U06`）。按键/TF/RF 座推荐未锁，不挡 01 页 |
| 12 | **SK6812 电平转换** | 5 V 灯不能直驱 |
| 13 | ~~Type-C SS MUX~~ | ✅ C1 `HD3SS3212IRKSR` + `TPD4E02B04`；C2 预留 `TUSB1044` |
| 14 | ~~高侧负载开关~~ / OVP·UVLO·OCP 比较器 | ✅ SYS = `TPS259474LRPWR`；共用 OVP/UVLO/OCP 比较器仍未锁 |
| 15 | 分流放大器 + 采样电阻 | ADS7953 ch15 |
| 16 | TF 座最终 MPN（或核库存 CD） | |
| 17 | 屏 FPC 座 + 面板订货号 | |
| 18 | M.2 2230 座（SSD 型号可后锁） | NVMe 已定要做 |
| 19 | 风扇 4P 座 + PWM 电平转换 | 风扇型号可延后 |
| 20 | GNSS Bias-T / 备份电芯 / 电平转换周边 | F9P 不能光焊模组 |

### 3.2 架构已定、数量/细节未定（画电源页会返工）

- ~~双 Type-C：`TPS25730D` / `SQJ479EP` / TVS 是否各 ×2~~ ✅ **已定 ×2**（2026-09-24）；口级 TVS 随两口各一套
- `NCV59748` 数量（**电流预算前置**）；~~`TPS82085`~~ ✅ **×5**；~~`ADS7953` 片数~~ ✅ **×1**
- `TPS25730D` 范围模式是否自动取最高 PDO（可能换 MPN）

### 3.3 阻容感

匹配网络、9009/LPDDR4 去耦、电源电感电容——**无规格数量表**，不影响「先锁 IC」，但挡面积/成本与电源页细节。

---

## 4. 按原理图分页的开工建议

假设分页大致：01 入口/PD → 02 电源树 → 03 MPSoC/DDR/NOR → 04 时钟 → 05 射频 → …

| 页 | 能否现在画 | 条件 |
|---|---|---|
| 空工程 + 库符号预建 | ✅ 可以 | 不连线也算开工准备 |
| 01 入口 / PD / OR-ing | ⚠ 可起符号 | 双口保护 ×2 + **SYS eFuse / STM6601** + **口级 TVS** + **座 `UT12113-1240H`** 已定；封装按客户图第 2 页；strap 仍 `[待核]` |
| 02 电源树 | ⚠ 可起 RF/CLK/1P3/MGT buck 符号 | MGTAVCC 已锁；仍缺电感 WEBENCH、LDO 数量 |
| 03 MPSoC + LPDDR4 + NOR | ⚠ 符号可画 | 板边 7+1 已冻；布局细排仍等壳体 SMA 坐标 |
| 04 时钟（AD9545/AD9528） | ⚠ 可画 | VCXO + OCXO 脚位均已锁；BOM 订货号写询 Rakon |
| 05 射频（9009） | ⚠ 符号可画 | 丝印+巴伦已锁；π 值未填，磁珠未定，勿当匹配完成 |
| 06 USB / NVMe / TF | ⚠ ULPI+SS 保护 + GTR 钟可画 | TF 座仍缺；25 MHz 晶体未锁 |
| 07 人机 / 传感器 | ⚠ 局部可 | SHT40/TMP1075/IMU/**RTC**/**开关机** 已锁；灯电平转换未锁 |
| 08 GNSS | ⚠ 模组可占位 | 周边供电/Bias-T/电芯未齐 |
| 布局 | ❌ | 壳体 SMA 坐标 + 近正方形板框毫米数 |

---

## 5. 建议闭合顺序（最短路径到「可画 01–03」）

1. ~~拆一片库存 ADRV9009 读丝印~~ ✅ **已闭合**（2026-09-24，`ADRV9009BBCZ`）。
2. ~~拍板：双口保护器件 ×1 还是 ×2~~ ✅ **已定 ×2**（2026-09-24）。剩：`TPS25730D` strap 行为是否够用。
3. **选型冲刺（`$qualify-pcba-sourcing`）**  
   一批锁定：~~5V_RF / 5V_CLK / VCXO~~ ✅、~~MGTAVCC / VCU / GTR 电源~~ ✅、~~ULPI / C1 SS 保护~~ ✅、~~RTC~~ ✅、~~开关机 / SYS eFuse / TPS70933~~ ✅、~~GTR 参考钟~~ ✅、~~巴伦族~~ ✅、~~口级 TVS~~ ✅、~~Type-C 座~~ ✅、~~OCXO 脚位~~ ✅、SK6812 电平转换。
4. **做各轨电流预算** → 冻结 `NCV59748` 数量与 LP87524 通道分配（~~`TPS82085`~~ ✅ ×5；~~ADS7953~~ ✅ ×1）。
5. ~~确认 OCXO 脚位~~ ✅ **已冻**（2026-09-24）。剩向 Rakon 要工厂订货号。**壳体射频口**：评法见 [`enclosure-rf-ports-eval-2026-09-24.md`](enclosure-rf-ports-eval-2026-09-24.md)；交带坐标的 2D 草图即可评，未交则勿布局。
6. 建 `sourcing-lock.csv` + KiCad 工程，再开画 **01→02→03**。

---

## 6. 门禁状态（PCBA 工作流口径）

| 门 | 状态 | 说明 |
|---|---|---|
| 产品架构 / 已决表 | **USER_REVIEW**（细节）/ 架构大体 PASS | 仍有 §13 未决 1–9 |
| 器件 sourcing lock | **BLOCKED** | 无 `sourcing-lock.csv`；硬缺口未消 |
| 电路可画性 | **BLOCKED** | 时钟脚位已闭合；电源树仍缺电流预算（`NCV59748` 数量） |
| 原理图 | **未开始** | `hardware/kicad/` 空 |
| 布局 / 打样 | **BLOCKED** | 依赖上游 |

**一句话：主芯片与射频座已够「认料」；全面连线还差电流预算和一批周边电源/转换。壳体口坐标只挡布局，不挡原理图符号。**
