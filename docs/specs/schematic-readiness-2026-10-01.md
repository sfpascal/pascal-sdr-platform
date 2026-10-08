# 原理图开工就绪度（2026-10-01）

> **2026-10-08 已被 [`schematic-readiness-2026-10-08.md`](schematic-readiness-2026-10-08.md) 取代**（逐项回手册复评；3 个跨电压域缺陷 + 5 个定义缺口；04 / 09 页待改后开画）。本页仅作历史记录。

> **2026-10-07**：未锁定项已按最新状态汇总到 [`unlocked-items-audit-2026-10-07.md`](unlocked-items-audit-2026-10-07.md)，以该表为准。同日第二轮：§1.2 上电时序已出（[`power-sequence-2026-10-07.md`](power-sequence-2026-10-07.md)，`PS_POR_B` 监控器待议），§1.4–§1.8 的小器件与连接器已锁（[`small-parts-lock-2026-10-07.md`](small-parts-lock-2026-10-07.md)、[`connectors-fpc-b2b-fan-2026-10-07.md`](connectors-fpc-b2b-fan-2026-10-07.md)）。

取代 [`schematic-readiness-2026-09-24.md`](schematic-readiness-2026-09-24.md)。对照：09-25 的复盘、电流预算、预轨 / M.2 / 屏电源三项锁定，以及 `hardware/kicad/`、`.pcba-workflow/` 的实际状态。

## 0. 结论

| 问题 | 判定 |
|---|---|
| 器件 | **主芯片、电源主链、时钟、射频、USB、屏电源已锁**。剩下的是**小器件**（5 颗 LDO / 电平转换 / 比较器 / 晶体）和**连接器**。 |
| 能否开画 | **能开工程、建库、画符号与网名**。**全面连线仍 BLOCKED**，原因已从「缺芯片」变为**缺设计输入**：①MPSoC 引脚与 bank 规划，②上电时序与使能 / PG 链。~~③`LP87524-Q1` OTP 变体~~ 已于同日闭合（撤掉，改 TE0820 方案，见 1.3）。 |
| 工程实物 | **同日更新**：`hardware/kicad/pascal-sdr-min/` 已建 KiCad 10 骨架（根 + 14 子图，ERC 0 违规），子图为空。XAZU4EV 引脚文件已到（`docs/datasheet/MPSOC/xczu4evsfvc784pkg.txt` + Vivado 导出 CSV，逐脚一致）。**仍无符号库、无封装库**；`.pcba-workflow/` 为空，**无 `sourcing-lock.csv`**。 |

09-24 以来已闭合：电流预算、`NCV59748` ×6、`TPS62913` ×3（2.1 / 3.6 / 3.3 V）、`TPS82085` ×4（10-01 增至 ×7）、`TPS62916` 1 MHz、OCXO 供电（复盘 C3）、XOA 衰减实贴（C2）、GTH 40-bit / QPLL0（C1）、屏电源 `SGM3833B` + QSPI + 33P 直连、按键 `SKRTLAE010`、D9WRW 在产。

---

## 1. P0：挡全面连线

### 1.1 MPSoC 引脚 / bank 规划（缺，最大缺口）

现在只有 bank 级估算（手持文档 §3.3 MIO ≈ 71 / 78，§3.5 PL「余量 200+」），**没有一张逐脚表**。不定这张表，05 / 06 / 08 / 09 / 12 页的 MPSoC 侧都连不上线。

| 要定的 | 说明 |
|---|---|
| MIO 精确编号 | QSPI ×8（13 根）、SD1 TF、UART0 / UART1、I²C、ULPI（12 根）、启动前 GPIO（掉电握手、9009 复位、时钟 OE）。各外设 MIO 组固定，须在 Vivado PS 配置里选合法组合。GEM RGMII 14 根**已无用途**（网口不做），建议正式放弃 |
| PL bank VCCO | 每个 HP / HD bank 各定 1.8 V 还是 3.3 V（bank 编号以封装文件为准）。**1.8 V 必须有**：9009 SPI / GPIO、AD9528 SPI、屏 QSPI（IOVCC 1.8 V）、IMU、ADS7953；**PL SYSREF LVDS** 按框架 §4 进 HP bank。HD bank 是否要 3.3 V（风扇 / SK6812 免电平转换）是唯一需要拍板的点 |
| GTH Quad 224 | 4 lane ↔ 9009 SERDOUT/SERDIN 对应、极性翻转、MGTREFCLK0/1 用哪个，写成 08 页表格（`sdr-gates.md` `jesd_gth` 门要求） |
| PS-GTR 505 | GTR0/1 → M.2 PCIe ×2，GTR2 → USB3，参考钟脚（手持文档 §3.1 标「`[待定]` 以 Vivado 合法组合为准」） |
| 输出 | Vivado 2025.2 I/O 规划工程（放 **D:**）+ 草稿 `.xdc` + 引脚表，同步到框架 §14 固件契约 |

前置（**已到**）：AMD 不单独发 XA 版引脚文件（`xazu4evsfvc784pkg.txt` 链接 404），用商用版 `xczu4evsfvc784pkg.txt`（Rev 1.1），并用 Vivado 2025.2 对 `xazu4ev-sfvc784` 导出全部 784 脚核对：脚号、功能、bank 全一致（仅名称后缀写法不同）。Vivado 器件名 **`xazu4ev-sfvc784-1Q-q`**。bank：HP 64/65/66，HD 43/44/45/46，GTH 224，PS 500–505。

### 1.2 上电时序与使能 / PG 链（缺）

各页只有零散描述（`mpsoc-te0820-tps82085` §85 一句「先核电，再 1.8 V，再 MGT」），**没有一张整板时序图**。Zynq UltraScale+ 有三域时序要求（PS LP → PS FP → PL，MGT 在 VCCINT 之后，`VCCO` 最后），本板电源分散在 `TPS65400` / `MPM3860` / `TPS82085` ×7 / `TPS62913` ×3 / `TPS62916` / `NCV59748` ×6 / `SGM3833B` 共 20 颗（另有 `VCC_PSPLL` 等小 LDO）。核电四颗的 EN / PG 接口见 [`mpsoc-core-power-2026-10-01.md`](mpsoc-core-power-2026-10-01.md) §5。

要出：

- 每颗 EN 接谁、PG 接谁、RC 延时值；`TPS65400` 四路的 SEQ 设置
- `PS_POR_B` 监控器 **MPN 未锁**（文档写的是「`TPS3106` 类」，旧电源链遗留）
- 9009 `RESETB` 晚于 AD9528 锁定；OCXO 预热先于射频；`9FGV0241` 先于 GTR 初始化
- 掉电顺序与 `STM6601` / `PSHOLD` 的配合
- 输出：`power-sequence-2026-xx.md`，作为 02 / 03 / 05 页的直接依据

### 1.3 `LP87524-Q1` OTP 订货变体（**已闭合 2026-10-01**）

> 五份 TRM 查完，**没有一颗默认 0.85 V**（多为 TI 雷达配套电压），上电前也没人能写 I²C。用户选定照 TE0820：`VCCINT` = `MPM3860GQW-Z`，PSINTFP / PSINTLP / VCCINT_IO+BRAM 各一颗 `TPS82085`。详见 [`mpsoc-core-power-2026-10-01.md`](mpsoc-core-power-2026-10-01.md)。下面保留原始问题描述。

手册订货表只有 `LP875241JRNFRQ1` / `LP875241MRNFRQ1` / `LP875241SRNFRQ1` / `LP875241URNFRQ1` / `LP87524TRNFRQ1`，**默认输出电压、启动顺序、限流、I²C 地址都写在各自的 TRM 里**。VCCINT / PSINTFP / PSINTLP 必须在 PS 起来**之前**就以正确电压上电，所以不能指望 I²C 事后改。文档里至今只写「`LP87524-Q1`」，没有后缀。

要做：下载各变体 TRM，选默认 ≈ 0.85 V、顺序可接受的一颗；都不合适就要改方案（换 PMIC，或加一颗小 MCU 上电前配置）。同时用 **XPE** 复核 VCCINT 3.0 A（> 3.4 A 换 `LP87523-Q1` 双相）。

### 1.4 入口与保护（01 页）

| 项 | 状态 |
|---|---|
| `TPS25730D` 范围模式「取最高功率 PDO」行为 + strap 码值 | `[待核]`（`power-architecture` L43）。不支持则换 `TPS25730S` / `TPS25751`，01 页重画 |
| 汇流后 OVP / UVLO / OCP 比较器 | 未选型 |
| 总电流分流放大器 + 采样电阻（ADS7953 ch15） | 未选型 |
| 5 V 维护模式（复盘 C8） | 未拍板；默认不做。做的话 01 页多一条 5 V 辅路 |

### 1.5 小电源与电平转换（都没有 MPN）

| 器件 | 用途 | 所在页 |
|---|---|---|
| `VCC_PSPLL` 1.2 V LDO | ≈ 60 mA，低噪，从 1.8V_DIG | 02 |
| ZED-F9P 3.0 V LDO | 0.25 A，无磁珠低噪 | 11 |
| RTC 3.0 V LDO + I²C 1.8↔3.0 转换 | `RV-3028` | 12 |
| ~~`PSHOLD` 1.8→3.3 V~~ | 10-07 取消：STM6601 门限 1.05 V，MIO22 直驱 | 01 |
| `SK6812` 1.8→5 V | 灯 ×2 | 12 |
| 风扇 PWM 1.8→3.3 V + TACH | | 12 |
| F9P UART 1.8↔3.3 V | | 11 |
| `SGM3833B` 的 Q1 / Q2 | P-MOS / N-MOS（Q2 VGS(th) ≤ 1.2 V） | 12 |

若 1.1 把一个 HD bank 定成 3.3 V，风扇和 F9P UART 的转换可以省掉。

### 1.6 时钟周边

- `9FGV0241` 的 25 MHz 晶体、`USB3320` 的 24 MHz 晶体：未锁
- `AD9545` 订货后缀未细化
- OCXO → XOA 衰减的具体阻容值：已定「约 4:1、实贴」，数值未算

### 1.7 9009 电源子域

框架 §7 `[待办]`：9009 七个子域的铁氧体阻抗 / DCR 与去耦配方。库存 120 Ω 磁珠不一定合适。挡 03 / 10 页。

### 1.8 连接器（挡封装）

| 连接器 | 状态 |
|---|---|
| TF 座 | **10-06 已解决**：锁 `DM3AT-SF-PEJM5`（KiCad 官方库）；UHS-I 切换已定（NXS0506GU + TPS2116 + TPS22918），见 `sd-levelshift-gbe-2026-10-06.md` |
| M.2 2230 M-key 座 + 固定螺柱 | 座子 ✅ TE `1-2199230-5`，二供 Foxconn `AS0BC21-S40BM-7H`（10-07，[`m2-socket`](m2-socket-2026-10-07.md)）；螺柱未锁 |
| 屏 33P FPC 座 | 间距待从面板图 / QT17 Gerber 读出 |
| 风扇 4P、UART、JTAG（TC2050 / FTSH） | 未锁 / 库存可用；**10-07：UART0 + JTAG 合用一个 TC2050**，FTSH 与 JST GH 取消 |
| DF40 扩展座 | **10-06 起必须保留**：网口定 G2（EMIO → PL RGMII → B2B）；pin 数 / 堆叠高度未定 |
| SSMP→SMA 跳线 | 不挡原理图 |

---

## 2. P1：可边画边补

- **KiCad 库**：XAZU4EV SFVC784、ADRV9009 BGA196、D9WRW 200b、MT25QU TBGA24、AD9528 / AD9545 LFCSP、`TPS65400` / `MPM3860` / `TPS82085` / `TPS6291x` / `NCV59748` / `SGM3833` QFN/DFN/MicroSiP、`UT12113`、`JL-SSMP-JHD02B`、`SKRTLAE010` —— ~~全部未建~~ **2026-10-01 下午已建项目库 `pascal`**（23 符号 / 13 封装，见库就绪度文档 §8）；~~仍缺 `UT12113` Type-C 座、`JL-SSMP-JHD02B`、VCXO `A0145`、`GDH04S04` 的封装（等厂家资料），`VCC1-A3B` 是 5 V 料须换~~ **2026-10-01 晚：25 符号 / 16 封装**，A0145、`GDH04S04`、`SK6805-1515` 已建，PS_REF_CLK 改 `VCC1-H3D-33M3333000`（1.8 V），ADRV9009 焊盘按评估板改 Ø0.3556；~~仍缺 `UT12113` Type-C 座、`JL-SSMP-JHD02B` 封装（须向厂家要）~~ **2026-10-05：射频座改锁 `GPPO-JHD12`、Type-C `UT12113-1240H-7H` 按入库图纸建库，共 18 封装，首版封装已齐**。**逐颗核对见 [`kicad-library-readiness-2026-10-01.md`](kicad-library-readiness-2026-10-01.md)**：自带库现成 14 种、封装现成缺符号 13 种、须改 10 种、全自建 11 种；`TPS65400` / `AD9545` / `TPD2S300` 的自带默认封装与手册冲突。BGA 类必须从原厂封装文件生成，放 `hardware/kicad/lib/`（`sdr-gates.md` `hdi_bga_fanout` 门禁止临时焊盘）
- **`sourcing-lock.csv`**：全 MPN + LCSC 号 + 库存快照 + 生命周期；重点锁 NRND 的 `SGM3833B`、零库存的 XAZU4EV
- **电感 / 电容按新电源链重算**：`TPS65400` ×4、`TPS62913` ×3、`TPS62916`、`SGM3833` ×3（库存 IHLP / DFE 是旧链选的，禁止照搬）
- 9009 π 匹配值（等 s1p）、Rakon OCXO 工厂订货号、`9FGV0241` 电流补核（VCXO 已改 `CVHD-950X-122.880`，≤ 25 mA 有规格书；无 E/D 脚，原理图删 `VCXO_EN`）
- GNSS 前端 SAW 预留位（复盘 C7）

---

## 3. 文档漂移（本次已修）

| 位置 | 旧 | 改为 |
|---|---|---|
| `handheld-terminal-min-system.md` §13 已决表 | `TPS62913` 5.0 V ×2（5V_RF / 5V_CLK）；`TPS82085` ×5 含 `PS_MGTRAVTT` 1.2 V；VCXO「5V_CLK→LDO」 | 2.1 / 3.6 / 3.3 V ×3；`TPS82085` ×4；`3V6_PRE`→`NCV59748` |
| `current-bom-min-system-map.md` §5.2 / §5.3 | `NCV59748` ×N；VCXO 5V_CLK | ×6；补列 3 颗未锁 LDO |
| `minimum-system-hardware-framework.md` §12 | 09-16 旧分页（LP87525 / ADP5056 / MAX8902B / ETH PHY / SMA） | 加作废框，指向本页 §5 |
| `schematic-readiness-2026-09-24.md` | — | 加「已被取代」框 |

---

## 4. 闭合顺序（建议）

1. ~~建 KiCad 工程 + 拿 AMD 封装文件~~（10-01 完成）→ **Vivado I/O 规划**（1.1，工程放 D:）+ 由 CSV 生成 XAZU4EV 符号 + 按 UG1075 建 SFVC784 封装
2. ~~`LP87524` 选变体~~（10-01 撤）→ **XPE**（`-1Q-q`）复核 VCCINT 3.0 A / PSINTFP 2.5 A（> 2.7 A 则 PSINTFP 改第二颗 `MPM3860`）
3. **上电时序文档**（1.2），顺带锁 POR 监控器
4. **`TPS25730D` strap 复核 + 保护链选型**（1.4）
5. **小器件批量选型**（1.5 / 1.6），用 `$qualify-pcba-sourcing` 一次出 `sourcing-lock.csv`
6. 连接器（1.8）与 9009 子域磁珠（1.7）可在画对应页时闭合

---

## 5. 现行分页与每页就绪度

| 页 | 内容 | 现在能画 | 还差 |
|---|---|---|---|
| 00 | 封面、框图、电源树索引、BOOT 表 | ✅ | — |
| 01 | Type-C ×2、PD ×2、口级保护、OR-ing、Nano-Fit、eFuse、`STM6601`、`TPS70933` | ⚠ 符号 | 1.4（`PSHOLD` 转换 10-07 取消） |
| 02 | 数字电源：`TPS65400`、`MPM3860`、`TPS82085` ×7、`VCC_PSPLL` LDO、`ADS7953` | ⚠ 符号 | 1.2、电感、PSPLL LDO |
| 03 | 射频 / 时钟电源：`TPS62916`、`TPS62913` ×3、`NCV59748` ×6、子域铁氧体 | ⚠ 大部分可连 | 1.2、1.7、电感 |
| 04 | 时钟：OCXO、`AD9545`、`AD9528`、VCXO、`9FGV0241`、PS_REF_CLK | ⚠ 大部分可连 | 1.6 |
| 05 | MPSoC 电源球、去耦、配置、POR、JTAG、拨码 | ❌ | 库、1.2 |
| 06 | PS MIO：QSPI ×2、TF、UART、I²C、ULPI | ❌ | 1.1、TF 座 |
| 07 | LPDDR4（Bank 504 专用脚） | ⚠ 只等库 | 封装文件 |
| 08 | GTH ↔ JESD、PS-GTR → USB3 / M.2 | ❌ | 1.1 |
| 09 | 9009 数字：SPI、GPIO、SYSREF、SERDES | ⚠ 9009 侧可画 | 1.1（MPSoC 侧） |
| 10 | 9009 射频：巴伦 ×6、匹配、SSMP ×6 | ✅ 拓扑可画 | π 值（不挡） |
| 11 | GNSS `ZED-F9P` + 铷钟口 | ⚠ | 3.0 V LDO、UART 转换、SAW 位 |
| 12 | 人机：33P 屏 + `SGM3833B`、按键 ×3、`SK6812`、风扇、传感器、IMU、RTC | ⚠ | 1.5、33P 座 |
| 13 | 存储：M.2 2230 + `3V3_SSD` | ⚠ | M.2 座 |
| 14 | 机械孔、屏蔽罩、测试点 | ⚠ | 板框毫米数（不挡原理图） |

## 6. 门禁

| 门 | 状态 |
|---|---|
| 产品架构 | PASS（§13 剩余项不改架构） |
| 器件 sourcing lock | **BLOCKED**：无 `sourcing-lock.csv`；1.5 / 1.6 / 1.8 未锁 |
| 电路可画性 | **BLOCKED**：1.1 / 1.2 |
| 原理图 | 工程骨架已建（15 页空图），未画 |
| 布局 | BLOCKED：上游 + 壳体射频口坐标 + 板框 |
