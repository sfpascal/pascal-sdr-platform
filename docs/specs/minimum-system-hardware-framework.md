# 最小系统硬件设计框架

能独立上电、配置 ADRV9009、打通 JESD204B 的最小产品板。不是评估卡堆叠，也不包含 PA/LNA/外壳量产件。

EDA：KiCad 10，工程放 `hardware/kicad/`。

**本板冻结基线（2026-09-19，内存于 2026-09-21 改定）**：[`xazu4ev-min-system-feasibility.md`](xazu4ev-min-system-feasibility.md) —— **XAZU4EV / 4 GTH(2TX+2RX) / 1×D9WRW / 10 层**。下文分页与电源树仍有效；主控与 GTH 以可行性分析为准。

> **2026-09-20 草案在审**：产品定位改为手持终端，见 [`handheld-terminal-min-system.md`](handheld-terminal-min-system.md)。射频链路、内存、JESD lane 表不变。草案未冻结前，两份文档冲突时以草案 §13 的已决/未决表为准，不要按本文直接画板。
>
> **本文在手持形态下已被取代的部分**（2026-09-23 补全）：
>
> | 本文内容 | 手持终端定案 |
> |---|---|
> | 12 V 桶座入口 | **双 Type-C PD 9–15 V** + Nano-Fit `105314-1204` 测试口（09-21/09-22） |
> | 电源树（`ADP5056` / `LTM` / `LP87525A-Q1`） | **`TPS65400-Q1` + `MPM3860` + `TPS82085` ×7 + ~~`NCV59748`~~ `NCV59744`（10-08 换库存件）**（[`power-architecture-2026-09-22.md`](power-architecture-2026-09-22.md)；`LP87524-Q1` 于 2026-10-01 撤，见 [`mpsoc-core-power-2026-10-01.md`](mpsoc-core-power-2026-10-01.md)） |
> | **调试网口 / RGMII 千兆 PHY**（§1、§3、§8、§12 各处） | **网口不做**（09-20）。GEM RGMII 只引到扩展 B2B 留后路，**板上不放 PHY、不放磁座**；`BCM5396` 禁用 |
> | SMA 板端座 | **Gwave `GPPO-JHD12` ×8**（10-05 改锁；09-25 的极连 `JL-SSMP-JHD02B` 同外形，作第二货源），壳体端 SMA；板框近正方形 95–105 mm |
> | 风扇、板框描述 | 见草案 §4.14 / §14 |
> | QSPI 单片 | **`RW320` ×2 dual-parallel = 256 MB**，QSPI32，占 13 根 MIO（09-24 改定） |
>
> 库存抽料以 [`current-bom-min-system-map.md`](current-bom-min-system-map.md)（2026-09-23 按手持架构重写）为准；BOM 缺漏与确认点见 [`bom-audit-2026-09-23.md`](bom-audit-2026-09-23.md)。

对照：

- 可行性（冻结）：[`xazu4ev-min-system-feasibility.md`](xazu4ev-min-system-feasibility.md)
- 数字岛参考：[`te0820-xazu4ev-lpddr4-reference.md`](te0820-xazu4ev-lpddr4-reference.md)
- 内存：[`mpsoc-memory-selection-2026-09-16.md`](mpsoc-memory-selection-2026-09-16.md)
- 时钟：[`adrv9009-clock-chip-selection.md`](adrv9009-clock-chip-selection.md)
- 周边库存：[`current-bom-min-system-map.md`](current-bom-min-system-map.md)（源表 [`current_bom.xlsx`](current_bom.xlsx)）
- 另一产品线（8 GTH / SFVD784）：[`adrv9009-full-duplex-200mhz-mpsoc.md`](adrv9009-full-duplex-200mhz-mpsoc.md)

## 1. 范围

**必须有（否则不算最小系统）**

| 子系统 | 最小配置 |
|--------|----------|
| 处理 | 1 × `XAZU4EV-SFVC784`，**4 个 PL GTH（2 TX + 2 RX）** |
| 内存 | PS LPDDR4 ×32 **单 rank**（1 × D9WRW，共 2 GB） |
| PCB | **10 层**（叠层见可行性分析 §6） |
| 射频 | 1 × ADRV9009，TX1/TX2、RX1/RX2 出 SMA |
| 时钟 | AD9528 + 122.88 MHz VCXO（DEV_CLK **245.76 MHz**） |
| 启动 | QSPI + JTAG + UART |
| 电源 | 单路 12 V 输入，含独立 `VCCINT_VCU` |
| 调试网口 | 1 × RGMII 千兆（不走 PS-GTR） |

**明确不做（留给下一版）**

- 第二片 9009、HMC7044 多板同步
- ORx 与 RX **并发** JESD；FDD 外部 DPD（ORx SMA 只打盘，TDD 链路共享可后续做）
- 片外 PA / LNA / 环行器
- USB3 / PCIe / DisplayPort（PS-GTR 空着）
- eMMC、HDMI、用户按键矩阵
- 结构件量产散热模组（只预留螺柱与导热垫）

8 GTH / SFVD784 满配（含并发 ORx、TX 400 MHz 档）是**另一条产品线**，见 [`adrv9009-full-duplex-200mhz-mpsoc.md`](adrv9009-full-duplex-200mhz-mpsoc.md)。数字岛对照见第 16 节与 TE0820 参考。

## 2. 冻结器件

| 功能 | 订货 | 备注 |
|------|------|------|
| MPSoC | `XAZU4EV-1SFVC784Q` | 焊盘可预留换 `XAZU5EV-SFVC784`；GTH 仍 4 |
| DRAM | **1 × `MT53D512M32D2DS-053 AUT:D`（D9WRW）** | PS LPDDR4 **×32 单 rank，共 2 GB**；`:D` 取 1.10 V VDDQ（非 4X）；ZQ0 240 Ω→VDDQ（本料无 ZQ1） |
| 射频 | `ADRV9009BBCZ` | 196 球 CSP_BGA |
| 时钟 | `AD9528BCPZ` + 122.88 MHz VCXO | LVDS DEV_CLK / SYSREF |
| 启动闪存 | **Micron `MT25QU01GBBB8E12-0AUT`（丝印 `RW320`）× 2**，1.8 V，1 Gbit/片 | QSPI **dual-parallel x8 = 256 MB**，**QSPI32**；FSBL 用 `mt25qu01g` |
| 以太网 PHY | RGMII 千兆 PHY + 带灯磁座 | GEM，不占用 GTH |

ZU4EV **必须**接 `VCCINT_VCU`（即使不用 VCU）。

9009、AD9528 及电源/接插件/去耦从库存抽，见 [`current-bom-min-system-map.md`](current-bom-min-system-map.md)。MPSoC、LPDDR4、122.88 MHz VCXO、RGMII PHY、板端巴伦仍外购。库存里的 AD936、SI5345、LPDDR2/DDR3、ZU15EG 不进本板。

## 3. 框图

```mermaid
flowchart LR
  subgraph pwr [12 V 电源树]
    DC[12 V 输入]
  end

  subgraph ps [Zynq US+ PS]
    MP[XAZU4EV SFVC784]
    DDR[LPDDR4 x32 2GB]
    QSPI[QSPI]
    UART[USB-UART]
    ETH[RGMII PHY]
    MP --- DDR
    MP --- QSPI
    MP --- UART
    MP --- ETH
  end

  subgraph clk [时钟]
    VCXO[122.88 MHz VCXO]
    C9528[AD9528]
    VCXO --> C9528
  end

  subgraph rf [射频]
    T9[ADRV9009]
    SMA_TX[TX SMA x2]
    SMA_RX[RX SMA x2]
    SMA_OR[ORx SMA x2 可空贴]
    T9 --- SMA_TX
    T9 --- SMA_RX
    T9 --- SMA_OR
  end

  DC --> MP
  DC --> C9528
  DC --> T9
  C9528 -->|DEV_CLK SYSREF| T9
  C9528 -->|GTH REF SYSREF| MP
  MP -->|SPI GPIO RESETB| T9
  MP -->|SPI| C9528
  MP -->|4x GTH 2TX+2RX| T9
```

单板两区：数字（MPSoC / DDR / 电源 / 连接器）与射频（9009 / AD9528 / 模拟）。中间禁止分割地平面，用一颗星形连接点加密过孔，不要用磁珠把数字地和射频地割成两块孤岛。

## 4. 时钟树（最小四路）

| AD9528 输出 | 负载 | 电平 | 备注 |
|-------------|------|------|------|
| OUT_A | 9009 `DEV_CLK` | LVDS | 122.88 或 245.76 MHz |
| OUT_B | 9009 `SYSREF` | LVDS | N-shot，与 DEV_CLK 同源 |
| OUT_C | GTH `MGTREFCLK` | LVDS，AC 耦合 | 与 JESD lane 成整数比 |
| OUT_D | PL `SYSREF` | LVDS | 进 HP bank，JESD204 IP |

上电：12 V → 时钟电源 → VCXO 起振 → PS 用 QSPI 启动 → SPI 配 AD9528 锁相 → 再释放 9009 `RESETB`。DEV_CLK 不稳就做 Talise CLKPLL 校准会失败。

VCXO 贴近 AD9528；四对 LVDS 等长、参考同一地平面，SYSREF 对 DEV_CLK 的 skew 按 UG-1295 / 数据手册窗口设计。

## 5. JESD / GTH

本板冻结 **4 lane（2 TX + 2 RX）**。官方 200 MHz profile 默认 TX L=4；本板将 TX 重打包为 **L=2 @ ~9.83 Gb/s**，RX 保持 L=2。论证见 [`xazu4ev-min-system-feasibility.md`](xazu4ev-min-system-feasibility.md) §4。

| 方向 | Lane | 典型线速 |
|------|------|----------|
| TX（FPGA → 9009） | **2** | ~9.83 Gb/s |
| RX | **2** | ~9.83 Gb/s |
| ORx | **0**（独立） | TDD 与 RX 链路共享；SMA 打盘 |

- 只用 **PL GTH Quad 224**，PS-GTR 禁止接到 SERDES。
- 4 对差分走在内层（建议 L3），参考完整地；过孔成对、少换层。
- 耦合电容靠近接收端；GTH 参考钟走 MGTREFCLK 专用球。
- `-1` 速度档对 9.83 Gb/s 够用（SFVC784 GTH 上限 12.5 Gb/s）。
- 固件须改 Talise lane 使能与 ADI HDL 例化数，**板级建链实测**。
- 电路对照 ADI ADRV9009-ZU11EG（Rev F 原理图 + HDL），见 [`adrv9009-zu11eg-jesd-reference.md`](adrv9009-zu11eg-jesd-reference.md)。只抄 SERDES/SYSREF/SPI 电气，不抄 `FFVF1517` 球位。

## 6. 控制与复位

| 信号 | 主人 | 最小要求 |
|------|------|----------|
| 9009 SPI（4 线，15-bit 地址） | PS SPI 或 PL AXI SPI | 与 AD9528 **分片选**，可共时钟/数据 |
| AD9528 SPI 或 I²C | 同上 | 9009 初始化前必须先配完时钟 |
| `RESETB` | PS MIO GPIO | 开漏或推挽，按数据手册释放顺序 |
| `TX_ENABLE` / `RX_ENABLE` 等 | MIO 或 EMIO | 至少引出评估板同名关键脚 |
| GPIO 模拟 3.3 V 组 | 可选 | 最小系统可只打测试点 |
| 9009 `TEST` / 多片 SYNC | 可空 | 单片不接 |

不要用“直接写 9009 寄存器”代替 Talise API；硬件只要把 SPI/复位/时钟接到能跑 HAL 的程度。

## 7. 电源树

输入：**12 V**（库存 PJ-002 系 DC 座 + 反接保护 + 缓启动）。板上再分数字 / 射频两组转换器，避免开关噪声直接进 9009 模拟脚。核电与多轨 PMIC 用库存，不要把 48 V 砖（BMR/RBQ）画进最小系统。

```mermaid
flowchart TB
  VIN[12 V DC 座]
  VIN --> D5[数字：LP87525 或 LTM4630 / TPSM846C23]
  VIN --> RF5[射频 5 V 隔离]
  D5 --> PSINT[核电 VCCINT / PSINT]
  D5 --> AUX[ADP5056：1.8 V AUX IO QSPI]
  D5 --> MGT[GTH 0.9 / 1.2 / 1.8 后再 LDO]
  D5 --> LPDDR[1.1 V VDD2/VDDQ + 1.8 V VDD1]
  D5 --> VCCO[ADP5056 / FAN53541：bank 1.8 / 3.3]
  RF5 --> LDO13[MAX8902B：1.3 V 9009]
  RF5 --> LDO18[MAX8902B：1.8 V 9009]
  RF5 --> C33[LP3981：3.3 V AD9528 / 模拟 GPIO]
  AUX --> POR[TPS3106 POR_B]
```

约束：

- 电流、时序、监控抄 UG1085（MPSoC）和 ADRV9009 数据手册，本表只定拓扑。
- 9009 的 1.3 V / 1.8 V **分轨 LDO**，不要和 MPSoC 核电共用一颗大电流开关电源直接喂模拟脚。

### 7.1 ADRV9009 供电球实测分轨（2026-09-22 补）

从 ADI 样板 ADRV9009-W/PCBZ Rev B 的 IPC-356 网表实测（详见 [`adrv9009-w-pcbz-sample-circuit-analysis.md`](adrv9009-w-pcbz-sample-circuit-analysis.md) §10.5）：**196 球里 94 球是电源/地**（AGND 80），而 **1.3 V 在球级就被切成 7 条独立轨**：

| 轨 | 球数 | 域 |
|---|---|---|
| `VDDA1P3_SER` | 2 | JESD 串行器 |
| `VDDA1P3_DES` | 2 | JESD 解串器 |
| `VDD1P3_DIG` | 2 | 数字 |
| `VDDA1P3_RX_TX` | 1 | 收发模拟 |
| `VDDA1P3_RX_RF` | 1 | 接收射频 |
| `VDDA1P3_RF_LO` | 1 | 本振 |
| `VDDA1P3_BB` | 1 | 基带 |
| `VDDA1P8_TX` / `VDDA1P8_BB` | 1 / 1 | 1.8 V 发射 / 基带 |
| `VDDA_3P3` | 1 | 3.3 V 模拟 |
| `VDD_INTERFACE` | 1 | 1.8 V 数字接口（SPI / JESD 参考） |

**因此上面框图里的「MAX8902B：1.3 V 9009」单条轨不成立**，必须按域拆开。样板的做法是：一颗 buck 出 1.3 V 主轨（`1P3_BUCK_OUT`），再用**铁氧体磁珠**分给各子域（样板用 120 Ω / 470 Ω / 30 Ω 三种），并为 `VDD_INTERFACE` 留了 LDO 后级位（`ADP125`，DNI）。

`[待办]` 按 ADRV9009 数据手册核每条子轨的电流与纹波要求，再决定哪几条可以合并、哪几条必须独立 LDO；去耦按样板配方（每域 0.1 µF 成组 + 1 µF；样板 0.1 µF 用 0201，**本板一律 0402**，见 [`passive-cap-policy-2026-10-07.md`](passive-cap-policy-2026-10-07.md)）。
- GTH 的 `MGTAVCC` / `MGTAVTT` / `MGTVCCAUX` 独立滤波。
- 上电复位：PMIC 或 supervisor 产生 `POR_B`；9009 复位晚于 DEV_CLK 锁定。
- 预留电流感测电阻或电源测试座，方便第一版量功耗。

量级（设计余量，不是规格）：数字侧约 10–15 W，射频侧约 5–10 W，适配器按 **30 W** 起步。

## 8. PS 最小外设

| 外设 | 最小 | 说明 |
|------|------|------|
| LPDDR4 | 必须，外购 **1 × D9WRW** | ×32 单 rank 2 GB；库存无 LPDDR4，LPDDR2/DDR3 禁用 |
| QSPI | 必须，**2 × `MT25QU01GBBB8E12-0AUT`（`RW320`）** | 1.8 V，1 Gbit/片，dual-parallel = 256 MB；用户有料 |
| PS_REF_CLK | 必须 | ~~库存 33.333 MHz VCC1-A3B~~（5 V 料）→ **`VCC1-H3D-33M3333000`**（1.8 V，2026-10-01 改） |
| JTAG | 必须 | 库存 FTSH-105 + TC2030；或 J-Trace 头 |
| UART0 | 必须 | 第一版库存 FT232RQ Type-C 模块；板上预留焊盘 |
| GEM + RGMII PHY | 必须，外购 | 库存无 PHY；BCM5396 不用 |
| SD | 可选 | 库存矿机 micro SD 座 |
| BOOT 拨码 | 必须 | ~~库存 4 位 1.27 mm 拨码~~ → ~~Nidec `CVS-04TB`（2026-10-06）~~ **10-08 取消拨码**：`PS_MODE[3:0]` 由 4.7 kΩ 默认 QSPI32，监管 MCU 可覆盖（[`supervisor-mcu-2026-10-08.md`](supervisor-mcu-2026-10-08.md) §4） |

## 9. 射频最小模拟

目标：实验室用 SMA 接信号源 / 频谱仪，验证收发与 JESD，不追求整机灵敏度。

- TX1、TX2、RX1、RX2：巴伦 + 一阶匹配 + SMA。第一版 BOM **已锁 `TCM1-83X+`**（与 W/PCBZ 同颗，全频谱），走线对称。ORx 同焊盘可 DNP。
- ORX1、ORX2：焊盘和 SMA 在板上，器件 DNP。
- 本振全在 9009 片内，板级不另做 RF PLL。
- 巴伦已按全频段锁 **`TCM1-83X+`**。75 MHz–6 GHz **单副天线 + 一组 π 值**仍做不到最优；匹配按调试频段填 π 位，换频改阻容、不换巴伦。
- RF 区禁数字开关电源、禁止分割回波地。SMA 外壳就近多过孔接地。

## 10. 连接器与结构预留

| 接口 | 最小 | 库存 |
|------|------|------|
| 12 V DC | 必须 | PJ-002 系 |
| SMA ×4（TX/RX） | 必须 | 板端 SMA 外购；转接头用 C1-0042 |
| SMA ×2（ORx） | 打盘 | 同上 |
| 以太网 | 必须 | PHY 外购 |
| USB-UART | 必须 | FT232 模块 + Type-C 座 |
| JTAG | 必须 | FTSH-105 |
| 复位/指示 | 必须 | 轻触开关 + 普通 RGB LED |
| 风扇 | 两针焊盘 | AAVID 5 V 风扇，经 3.3/5 V 转换 |
| 屏蔽罩 | 射频区围框焊盘 | — |

板框先按能装进后续 `enclosure/` 的矩形，四周 3 mm 工艺边和四个安装孔。MPSoC、9009 背面开窗或导热垫到壳体。

## 11. PCB 工艺（第一版）

| 项 | 建议 |
|----|------|
| 层数 | **10 层**（冻结；12 层更稳；**不要** 8 层单板集成） |
| 打样厂 | 嘉立创 **HDI 盲埋孔板**（不是无阻抗标准板）。勾选原文 [`docs/manuals/嘉立创PCB工艺信息.txt`](../manuals/嘉立创PCB工艺信息.txt)，对照 [`jlcpcb-hdi-prototype-process.md`](jlcpcb-hdi-prototype-process.md) |
| 阻抗 | 100 Ω 差分（JESD、LVDS、LPDDR4），50 Ω 单端 RF；客户指定叠层，板厂计算回填 |
| 叠层 | 功能层见可行性 §6.2；打样介质生益 **S1000-2M** TG170，1.6 mm，内外 1 oz |
| 孔 | **一阶盲孔 + 盘中孔 + 塞树脂**。机械通孔最小 0.25/0.3 mm；激光微孔另查 HDI 表 |
| 表面 | 沉金 1 µin；绿阻焊白字符 |
| 板框 | 按能装进 `enclosure/` 的矩形 + 3 mm 工艺边。**不要**用工艺单上的 70 mm × 50 mm 当整机轮廓 |
| 丝印 | 电源测试点、BOOT 拨码、GTH 通道号与 9009 lane 对照表 |

JESD 与 LPDDR4 禁止跨分割；时钟四对与 SERDES 交叉时垂直换层并补回流过孔。

## 12. KiCad 原理图分页

> **2026-10-01：下表为 09-16 旧电源链（LP87525 / LTM / ADP5056 / MAX8902B / ETH PHY / SMA），已作废。** 现行分页见 [`schematic-readiness-2026-10-01.md`](schematic-readiness-2026-10-01.md) §5。

工程名：`hardware/kicad/pascal-sdr-min/`

| 页 | 内容 |
|----|------|
| 00 | 框图、版本、BOOT 表、电源树索引 |
| 01 | 12 V 输入、LP87525 / LTM、ADP5056 |
| 02 | 射频 MAX8902B / LP3981、TPS3106 时序 |
| 03 | MPSoC 电源与配置球 |
| 04 | MPSoC Bank / MIO |
| 05 | LPDDR4 |
| 06 | QSPI、UART 焊盘、ETH PHY、FTSH JTAG、拨码 |
| 07 | GTH Quad 224：4 lane（2TX+2RX）与 JESD（含 AC 电容） |
| 08 | AD9528（库存）+ **外购** 122.88 MHz VCXO |
| 09 | ADRV9009 数字（SPI、复位、时钟、SERDES） |
| 10 | ADRV9009 模拟与 SMA |
| 11 | 机械孔、屏蔽罩、测试点、散热片轮廓 |

库：MPSoC / 9009 / AD9528 的封装单独放 `hardware/kicad/lib/`，不要用临时画的焊盘直接铺板。

## 13. 上电与验收顺序

1. 空板：12 V 短路、各 LDO 空载电压与时序。
2. 只贴电源 + MPSoC + 闪存 + UART：JTAG 认到器件，下载 FSBL，UART 出字。
3. 贴 LPDDR4：PS 内存测试。
4. 贴 AD9528 + VCXO：SPI 读 ID，锁 PLL，示波器看四路钟。
5. 贴 9009（可先不贴 balun）：Talise 初始化、CLKPLL 锁定。
6. 通 GTH：CPLL/QPLL 锁定，JESD 建链。
7. 贴 RF 匹配：单音 TX、RX 环回（电缆或耦合器）。

任一步失败不要跳步贴下一颗贵器件。

## 14. 与固件的接口契约

硬件冻结后，固件按下表对接，避免原理图改球软件不知道：

| 项 | 约定 |
|----|------|
| 9009 SPI | 控制器号、片选、SCLK 上限 |
| AD9528 | 总线、片选、OUT 号 ↔ 负载表（第 4 节） |
| GTH quad / lane ↔ 9009 SERDOUT/SERDIN | 必须在 07 页表格化 |
| `RESETB`、UART、GEM PHY 复位 | MIO 编号 |
| DEV_CLK 频率 | 与 Talise profile 一致（122.88 或 245.76 MHz） |

裸机路径：`firmware/no-OS` Talise + AD9528 驱动。Linux 后置。

## 15. 设计输出清单（第一版发板）

- 原理图 PDF + KiCad 工程
- 第 4、7、14 节三张连接表（时钟、JESD lane、GPIO）
- 叠层与阻抗报告
- BOM（库存料写盒号 C1-xxxx；外购料单独一页）
- [`current-bom-min-system-map.md`](current-bom-min-system-map.md) 中的外购缺口已买齐
- 上电时序示波器点位
- 不发外壳、不发 PA 板

## 16. XAZU4EV SFVC784 实验室板与 TE0820

减配实验室板（`XAZU4EV-SFVC784`，4 GTH，2TX+2RX）的 **MPSoC 数字岛** 以 Trenz TE0820-05-4DI81MA 公开原理图/装配图为对照，内存仍用本节冻结的 **1 × D9WRW LPDDR4**，不要抄 SoM 的 DDR4 VTT 和 B2B。详见 [`te0820-xazu4ev-lpddr4-reference.md`](te0820-xazu4ev-lpddr4-reference.md)。该板 **不能** 当作 200 MHz 双工产品最小系统。

## 17. ADRV9009-ZU11EG 高速接口对照

9009 的 JESD204B、SYSREF、SYNC、SPI 对照 ADI ADRV9009-ZU11EG RF-SOM（公开 **Rev F** 原理图 + `hdl/projects/adrv9009zu11eg`）。那是双 9009 + `XCZU11EG-FFVF1517` + HMC7044B，本板仍是 1×9009 + AD9528。详见 [`adrv9009-zu11eg-jesd-reference.md`](adrv9009-zu11eg-jesd-reference.md)。
