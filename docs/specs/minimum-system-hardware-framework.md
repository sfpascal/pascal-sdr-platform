# 最小系统硬件设计框架

能独立上电、配置 ADRV9009、打通 JESD204B 的最小产品板。不是评估卡堆叠，也不包含 PA/LNA/外壳量产件。

EDA：KiCad 10，工程放 `hardware/kicad/`。

> **2026-10-10 按原理图定稿同步**：全文按原理图生成脚本 `hardware/kicad/tools/pages/p*.py`、`frame_data.py`、`hardware/pinout/pascal_pl_pins.csv`、`firmware/hdl/ps8/ps8_config.tcl` 与官方 200 MHz Talise profile 重写（依据 [`system-doc-audit-2026-10-10.md`](system-doc-audit-2026-10-10.md)）。09-16～09-23 的 12 V 桶座、LP87525 / ADP5056 / MAX8902B 电源链、RGMII PHY、SMA、FTSH JTAG、BOOT 拨码、"4 GTH = 2TX+2RX / TX 重打包"等内容已作废，只在相应位置留一行删除线指针。
>
> 文档关系：产品总规格为 [`handheld-terminal-min-system.md`](handheld-terminal-min-system.md)；原理图分页与模块接口见 [`schematic-hierarchy-2026-10-09.md`](schematic-hierarchy-2026-10-09.md)；时钟见 [`clock-tree-2026-10-10.html`](clock-tree-2026-10-10.html)；电源见 [`power-tree-and-sequence-2026-10-08.html`](power-tree-and-sequence-2026-10-08.html) 与 [`power-budget-2026-09-25.md`](power-budget-2026-09-25.md)。本文只保留最小系统的框架与原则，与上述文档冲突时以原理图脚本为准。

**本板基线**：**XAZU4EV-1SFVC784Q / PL GTH 收发各 4 lane 全接 / 1 × D9WRW LPDDR4 ×32 / 10 层 HDI**。可行性分析见 [`xazu4ev-min-system-feasibility.md`](xazu4ev-min-system-feasibility.md)（09-19 冻结，10-10 加更正框）。

对照：

- 可行性（冻结 + 10-10 更正）：[`xazu4ev-min-system-feasibility.md`](xazu4ev-min-system-feasibility.md)
- 数字岛参考：[`te0820-xazu4ev-lpddr4-reference.md`](te0820-xazu4ev-lpddr4-reference.md)
- 内存：[`mpsoc-memory-selection-2026-09-16.md`](mpsoc-memory-selection-2026-09-16.md)、[`ddr-tf-headroom-2026-10-07.md`](ddr-tf-headroom-2026-10-07.md)
- 时钟：[`adrv9009-clock-chip-selection.md`](adrv9009-clock-chip-selection.md)、[`clock-tree-2026-10-10.html`](clock-tree-2026-10-10.html)
- PL / MIO 分配：[`pl-bank-plan-2026-10-07.md`](pl-bank-plan-2026-10-07.md)、[`ps-mio-plan-2026-10-07.md`](ps-mio-plan-2026-10-07.md)
- 周边库存：[`current-bom-min-system-map.md`](current-bom-min-system-map.md)（源表 [`current_bom.xlsx`](current_bom.xlsx)）
- 另一产品线（8 GTH / SFVD784）：[`adrv9009-full-duplex-200mhz-mpsoc.md`](adrv9009-full-duplex-200mhz-mpsoc.md)

## 1. 范围

**必须有（否则不算最小系统）**

| 子系统 | 最小配置 |
|--------|----------|
| 处理 | 1 × `XAZU4EV-1SFVC784Q`，**PL GTH Quad 224 收发各 4 lane 全接**（gth_rx0–3 ← SERDOUTA–D，gth_tx0–3 → SERDINA–D） |
| 内存 | PS LPDDR4 ×32 **单 rank**（1 × D9WRW，共 2 GB） |
| PCB | **10 层 HDI**，叠层 `JLCH101611Y1-2116`（[`stackup-impedance-10l-2026-09-22.md`](stackup-impedance-10l-2026-09-22.md) §6） |
| 射频 | 1 × ADRV9009，TX1/TX2、RX1/RX2、ORX1/ORX2 均出 GPPO 板端座并首板实贴 |
| 时钟 | OCXO 38.88 MHz → AD9545 → AD9528 + 122.88 MHz VCXO（DEV_CLK **245.76 MHz**） |
| 启动 | QSPI32（2 × RW320）+ JTAG + UART0 |
| 电源 | Type-C PD ×2（**9–15 V**）+ Nano-Fit 测试口 → eFuse；含独立 `VCCINT_VCU` |
| 调试 | TC2050-IDC-NL（PS JTAG + UART0）；~~RGMII 千兆调试网口~~（09-20 取消，板上无 PHY） |

**明确不做（留给下一版）**

- 第二片 9009、HMC7044 多板同步
- 片外 PA / LNA / 环行器
- 板载以太网 PHY / 磁座（GEM3 经 EMIO 出 RGMII 到扩展 B2B J1301，PHY 放扩展板）
- eMMC、HDMI、用户按键矩阵
- 结构件量产散热模组（只预留螺柱与导热垫）

~~ORx 与 RX 并发 JESD 不做~~：官方 profile 为 RX L=2 + ORx L=2 + TX L=4，正好用满 4 RX + 4 TX lane，**ORx 可以与 RX 并发**，是否启用由固件选的 profile 决定。

~~USB3 / PCIe 不做（PS-GTR 空着）~~：PS-GTR 已全部分配——lane0/1 → M.2 PCIe Gen2 ×2，lane2 → USB3（经 `HD3SS3212` 正反插切换），lane3 → 扩展 B2B J1302（`p08.py`）。

8 GTH / SFVD784 满配（含 TX 400 MHz 档）是**另一条产品线**，见 [`adrv9009-full-duplex-200mhz-mpsoc.md`](adrv9009-full-duplex-200mhz-mpsoc.md)。数字岛对照见第 16 节与 TE0820 参考。

## 2. 冻结器件

| 功能 | 订货 | 备注 |
|------|------|------|
| MPSoC | `XAZU4EV-1SFVC784Q` | 焊盘可预留换 `XAZU5EV-SFVC784`；GTH 仍 4 |
| DRAM | **1 × `MT53D512M32D2DS-053 AUT:D`（D9WRW）** | PS LPDDR4 **×32 单 rank，共 2 GB**；`:D` 取 1.10 V VDDQ（非 4X）；ZQ0 240 Ω→VDDQ（本料无 ZQ1） |
| 射频 | `ADRV9009BBCZ` | 196 球 CSP_BGA |
| 时钟 | `AD9528BCPZ` + `CVHD-950X-122.880` VCXO；`AD9545` + `ROM1490X` OCXO 38.88 MHz | AD9528 输出全部 LVDS 3.5 mA；AD9545 OUT0A 30.72 MHz → AD9528 REFA |
| 启动闪存 | **Micron `MT25QU01GBBB8E12-0AUT`（丝印 `RW320`）× 2**，1.8 V，1 Gbit/片 | QSPI **dual-parallel x8 = 256 MB**，**QSPI32**；FSBL 用 `mt25qu01g` |
| ~~以太网 PHY~~ | ~~RGMII 千兆 PHY + 带灯磁座~~ | 09-20 取消；板上无 PHY，见 §1 |

`VCCINT_VCU`：UG583（p10）规定它必须独立成轨、不能与其它轨合并；**不用 VCU 时允许接地**以减小漏电。本板选择用 `TPS82085` #1 独立供 **0.90 V**（预算 0.30 A，[`power-budget-2026-09-25.md`](power-budget-2026-09-25.md)），属于设计选择，不是器件强制要求。

库存抽料以 [`current-bom-min-system-map.md`](current-bom-min-system-map.md) 为准；BOM 缺漏与确认点见 [`bom-audit-2026-09-23.md`](bom-audit-2026-09-23.md)。

## 3. 框图

```mermaid
flowchart LR
  subgraph pwr [电源 M1]
    PD[USB-C PD x2 9-15 V / Nano-Fit]
    EF[TPS259474L eFuse -> SYS]
    MCU[STM32G071 监管 MCU]
    PD --> EF
    MCU -.EN_SYS_N.-> EF
  end

  subgraph ps [XAZU4EV PS]
    MP[XAZU4EV SFVC784]
    DDR[LPDDR4 x32 2GB]
    QSPI[QSPI x2 RW320]
    DBG[TC2050 JTAG + UART0]
    GTR[PS-GTR: PCIe x2 / USB3 / B2B]
    MP --- DDR
    MP --- QSPI
    MP --- DBG
    MP --- GTR
  end

  subgraph clk [时钟 M2]
    OCXO[OCXO 38.88 MHz]
    C9545[AD9545]
    VCXO[122.88 MHz VCXO]
    C9528[AD9528]
    OCXO --> C9545
    C9545 -->|30.72 MHz REFA| C9528
    VCXO --> C9528
  end

  subgraph rf [射频 M4]
    T9[ADRV9009]
    RFC[GPPO TX x2 / RX x2 / ORx x2]
    T9 --- RFC
  end

  EF --> MP
  EF --> C9528
  EF --> T9
  C9528 -->|OUT0 DEV_CLK / OUT5 SYSREF| T9
  C9528 -->|OUT12 GTH0 / OUT6 FSYSREF| MP
  MP -->|PL SPI / RESET_B / EN| T9
  MP -->|PL SPI 经电平转换| C9528
  MP -->|GTH 4 TX + 4 RX| T9
```

单板两区：数字（MPSoC / DDR / 电源 / 连接器）与射频（9009 / AD9528 / 模拟）。中间禁止分割地平面，用一颗星形连接点加密过孔，不要用磁珠把数字地和射频地割成两块孤岛。

## 4. 时钟树

AD9528 只开四路输出，全部 **LVDS 3.5 mA**（HSTL 摆幅超 DS925 MGTREFCLK ≤ 2000 mVppd 与 9009 DEV_CLK 上限，不用）。详表见 [`clock-tree-2026-10-10.html`](clock-tree-2026-10-10.html)。

| AD9528 输出 | 网络 | 负载 | 频率 | 耦合 |
|-------------|------|------|------|------|
| OUT0 | `DEV_CLK_P/N` | 9009 `REF_CLK_IN±` | **245.76 MHz** | 每腿 100 nF AC + 9009 侧 100 Ω |
| OUT5 | `SYSREF_P/N` | 9009 `SYSREF_IN±` | LMFC/n（建议 768 kHz 或 N-shot，固件定） | DC，9009 内部端接 |
| OUT6 | `FSYSREF_P/N` | PL bank 65 L3/L2（GC） | 同 OUT5 | DC，`DIFF_TERM_ADV` 100 Ω |
| OUT12 | `GTH0_P/N` | `MGTREFCLK0_224`（Y6/Y5） | **245.76 MHz** | 每腿 10 nF AC |

其余输出（OUT1–4、7–11、13）关闭。~~OUT_A–D、DEV_CLK 122.88 或 245.76 MHz~~（旧编号，作废）。

上电起钟：PG_1P3A（10-10，ADP1763 PG）→ AD9528 / VCXO 上电 → PG_2V5 → AD9545 上电 → PS 由 QSPI 启动 → FSBL 置 `OCXO_EN`（MIO28）→ **OCXO 38.88 MHz 预热** → I²C0 配 **AD9545**（0x4A），OUT0A 输出 **30.72 MHz** → 进 **AD9528 REFA** → SPI 配 AD9528，读 STATUS0 确认双环锁定 → 再释放 9009 `RESET_B`。DEV_CLK 不稳就做 Talise CLKPLL 校准会失败。OCXO 关闭时 AD9528 PLL1 处于 holdover、VCXO 自由运行，可做 JESD 联调，但频率精度只有 ppm 级。

VCXO 贴近 AD9528（≤ 10 mm）。LVDS 分两组匹配：**DEV_CLK 与 SYSREF 到 9009 等长**（≤ 50 mil）；**FSYSREF 与 GTH0 到 PL 匹配**。各对 P/N 长度差 ≤ 5 mil，参考连续 GND。SYSREF 对 DEV_CLK 的 skew 按 UG-1295 / 数据手册窗口设计。

## 5. JESD / GTH

GTH Quad 224 收发各 4 lane 全部接到 9009（`pascal_pl_pins.csv`），按官方 200 MHz profile `tx_bw200_ir245p76_rx_bw200_or245p76_orx_bw200_or245p76_dc245p76`（`talise_config.c`）不需要重打包：

| 链路 | Talise 设置 | Lane | 线速 | FPGA 侧 |
|------|-------------|------|------|---------|
| RX（9009 → FPGA） | M=4，L=2，F=4，serializer `0x03` | 2 | **9.8304 Gb/s** | RX0/1 |
| ORx（9009 → FPGA） | M=2，L=2，F=2，serializer `0x0C` | 2 | **4.9152 Gb/s** | RX2/3 |
| TX（FPGA → 9009） | M=4，L=4，F=2，deserializer `0x0F` | 4 | **4.9152 Gb/s** | TX0–3 |

三条链路 K=32，LMFC 都是 7.68 MHz。GTH QPLL0 由 245.76 MHz × 40 = 9.8304 GHz，RX 用 D=1，TX / ORx 用 D=2。

~~本板冻结 4 lane（2TX+2RX），TX 重打包为 L=2 @ 9.83 Gb/s，ORx 无独立 lane~~（09-19 结论，10-10 作废；见可行性分析顶部更正框）。

- 只用 **PL GTH Quad 224**，PS-GTR 禁止接到 SERDES。
- **8 对** JESD 差分走 L3（参考 L2/L4），netclass `JESD_100` = 3.7 / 10 / 3.7 mil；过孔成对、少换层。
- TX 方向 AC 电容在 08 页；GTH 参考钟走 MGTREFCLK 专用球。
- `-1` 速度档对 9.8304 Gb/s 够用（SFVC784 GTH 上限 12.5 Gb/s）。
- 验证用 HDL `firmware/hdl/pl/build_pl.tcl` 目前按 4 lane @ 9.8304 Gb/s 设 JESD PHY，**须与固件选定的 profile 对齐**（官方 profile 下 TX / ORx 为 4.9152 Gb/s）；ADI HDL 例化数与 Talise lane 使能按 profile 改，**板级建链实测**。
- 电路对照 ADI ADRV9009-ZU11EG（Rev F 原理图 + HDL），见 [`adrv9009-zu11eg-jesd-reference.md`](adrv9009-zu11eg-jesd-reference.md)。只抄 SERDES/SYSREF/SPI 电气，不抄 `FFVF1517` 球位。

## 6. 控制与复位

全部在 PL bank 65（1.8 V），见 `pascal_pl_pins.csv`。

| 信号 | 主人 | 实现 |
|------|------|------|
| 9009 SPI（4 线，15-bit 地址） | PL SPI：`spi_clk` W8、`spi_mosi` Y8、`spi_miso` U9、`spi_csn_adrv9009` V9 | 与 AD9528 共 SCLK / MOSI / MISO，**分片选** |
| AD9528 SPI | `spi_csn_ad9528` U8 | 9009 初始化前必须先配完时钟。AD9528 为 3.3 V 侧，经 `SN74AXC4T774` ×2（U0410 / U0411）电平转换；SDO 经 `74LVC1G125`（U0412，OE_n = `spi_csn_ad9528`）并入共享 MISO。STATUS0/1 兼 SP0/SP1 strap，3.3 V 侧 10 k 下拉 = SPI 模式 |
| AD9528 `RESET_B` / `SYSREF_REQ` | V8 / R8 | 经 U0410，下拉，PL 起来前保持复位 |
| 9009 `RESET_B` | **`adrv9009_reset_b` = T7** | 下拉；DEV_CLK 锁定后释放 |
| `TX1/2_ENABLE`、`RX1/2_ENABLE`、`GPINT`、GPIO0–18 | PL bank 65 | 使能脚下拉；`RF_EN` 之前 9009 相关输出驱动低或三态 |
| 9009 `TEST` / 多片 SYNC | — | 单片不接 |

~~AD9528 SPI 或 I²C；`RESETB` 走 PS MIO GPIO~~（旧写法，作废）。

不要用"直接写 9009 寄存器"代替 Talise API；硬件只要把 SPI/复位/时钟接到能跑 HAL 的程度。

## 7. 电源树

现行拓扑以 [`power-tree-and-sequence-2026-10-08.html`](power-tree-and-sequence-2026-10-08.html) 与 [`power-budget-2026-09-25.md`](power-budget-2026-09-25.md) 为准，下图只是摘要。~~12 V DC 座 + LP87525 / LTM / ADP5056 / MAX8902B / LP3981 / TPS3106~~（09-16 旧链，作废）。

```mermaid
flowchart TB
  VIN[VIN 9-15 V：TPS25730D x2 PD / Nano-Fit] --> EF[TPS259474L eFuse -> SYS]
  EF --> T654[TPS65400-Q1：5V_DIG / 1.1 V / 1.8V_DIG / 3.3V_DIG]
  EF --> RF13[TPS62916：1P3_RF -> VDDD1P3_DIG]
  EF --> P165[TPS62913 #4：1V65_PRE]
  P165 --> A13[ADP1763-1.3：VDDA1P3_ANLG -> 12 个模拟 1.3 V 子域]
  EF --> P21[TPS62913 #1：2V5_PRE]
  EF --> P36[TPS62913 #2：3V6_PRE]
  EF --> SSD[TPS62913 #3：3V3_SSD]
  T654 --> CORE[MPM3860：VCCINT 0.85 V]
  T654 --> M85[TPS82085 x7：PSINTLP / PSINTFP+DDR / INT_IO+BRAM / VCU 0.90 / MGTAVCC / MGTAVTT / PS_MGTRAVCC]
  T654 --> PLL[TPS72012：VCC_PSPLL 1.2 V]
  P21 --> L18[ADM7154 x2：1.8V_TX / 1.8V_BB -> VDD_INTERFACE]
  P21 --> L18C[NCV59744：1.8V_AD9545]
  P36 --> L33[NCV59744 x3：3P3V_CLK1 / 3P3V_VCXO / 3P3V_OCXO]
  T654 --> POR[TPS3808G01 -> PS_POR_B]
```

约束（拓扑原则仍有效）：

- 电流、时序、监控抄 UG1085（MPSoC）和 ADRV9009 数据手册；EN / PG 链按 [`power-sequence-2026-10-07.md`](power-sequence-2026-10-07.md)。
- 9009 的 1.3 V / 1.8 V 与 MPSoC 核电分开，不共用大电流开关电源直接喂模拟脚。

### 7.1 ADRV9009 供电球分轨（2026-09-22 实测，10-10 已闭合）

从 ADI 样板 ADRV9009-W/PCBZ Rev B 的 IPC-356 网表实测（详见 [`adrv9009-w-pcbz-sample-circuit-analysis.md`](adrv9009-w-pcbz-sample-circuit-analysis.md) §10.5）：**196 球里 94 球是电源/地**（AGND 80），**1.3 V 在球级切成 7 条独立轨**：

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

**本板实现（`p03.py` / `p09.py`，10-10 改）**：`TPS62916` 出 `1P3_RF`（1 MHz）经 BLM31KN 只供 `VDDD1P3_DIG`；`TPS62913` #4 出 `1V65_PRE` 经 BLM31KN 进 `ADP1763-1.3` 出 `VDDA1P3_ANLG`，再经 0 Ω / FBMJ2125 分给 BB / RX_TX / DES / SER / RX_RF / RF_LO 与 RF / CLOCK / AUX 的 SYNTH、VCO_LDO 共 12 个模拟子域（合成器 / VCO 各脚独立，UG-1295 p115）；1.8 V 由 `ADM7154-1.8` 出 `1.8V_TX` 与 `1.8V_BB`，`VDD_INTERFACE` 从 `1.8V_BB` 经 BLM18KG 分出；`VDDA_3P3` 与 AD9528 共用 `3P3V_CLK1`。见 [`adrv9009-supply-noise-2026-10-10.md`](adrv9009-supply-noise-2026-10-10.md)。~~`[待办]` 核每条子轨电流再定合并 / 独立 LDO~~（已闭合）。去耦按样板配方（每域 0.1 µF 成组 + 1 µF），**本板一律 0402**，见 [`passive-cap-policy-2026-10-07.md`](passive-cap-policy-2026-10-07.md)。

- GTH 的 `MGTAVCC` / `MGTAVTT` 独立模块供电（`TPS82085` #2 / #3）。
- 上电复位：`TPS3808G01` 监测 1.1 V 产生 `PS_POR_B`；9009 复位晚于 DEV_CLK 锁定。
- 轨监测：`ADS7953-Q1` + `REF3425`（02b 页），首板量功耗用。

功率（[`power-budget-2026-09-25.md`](power-budget-2026-09-25.md) §6）：15 V 档全功能稳态 **≈ 35.2 W**，NVMe 峰值 **≈ 41.8 W**（VIN 侧；10-10 射频低噪声 LDO 后级 +1.3 W），PD 合约 **15 V / 3 A = 45 W**。~~适配器按 30 W 起步~~（作废）。

## 8. PS 最小外设

| 外设 | 最小 | 说明 |
|------|------|------|
| LPDDR4 | 必须，外购 **1 × D9WRW** | ×32 单 rank 2 GB；首板固件 **LPDDR4-2133**（`ps8_config.tcl`），PCB 按 DS925 Table 30 上限 **2400 Mb/s** 约束设计 |
| QSPI | 必须，**2 × `MT25QU01GBBB8E12-0AUT`（`RW320`）** | 1.8 V，1 Gbit/片，dual-parallel = 256 MB |
| PS_REF_CLK | 必须 | ~~`VCC1-H3D-33M3333000`~~ → **YXC `OT201633.3333MJBA4SL`**（1.8 V，33.3333 MHz，2016；10-10 改，`compact-parts-eval-2026-10-10.md` §6） |
| JTAG + UART0 | 必须 | **`TC2050-IDC-NL`** 一个口同时带 PS JTAG 与 UART0（05 页）。~~FTSH-105 + TC2030；FT232 模块~~（作废；TC2030 只用于监管 MCU 的 SWD） |
| ~~GEM + RGMII PHY~~ | ~~必须~~ | 09-20 取消；GEM3 经 EMIO 出 RGMII 到 J1301，PHY 在扩展板 |
| microSD | 可选 | DM3AT + TPS2116 + TPS22918（SD 3.0） |
| USB 2.0 | 已做 | `USB3320` ULPI（MIO52–63）；USB3 走 GTR lane2 |
| 启动模式 | 必须 | `PS_MODE[3:0]` 由 4.7 kΩ 默认 QSPI32，监管 MCU 可覆盖（[`supervisor-mcu-2026-10-08.md`](supervisor-mcu-2026-10-08.md) §4）。~~BOOT 拨码~~（10-08 取消） |

## 9. 射频最小模拟

目标：实验室接信号源 / 频谱仪，验证收发与 JESD，不追求整机灵敏度。

- TX1、TX2、RX1、RX2：`TCM1-83X+` 巴伦 + Murata `GRM1555C1H101JA01D` 100 pF + π 匹配位 + **GPPO-JHD12** 板端座（极连 `JL-SSMP-JHD02B` 同外形二供），壳体端转 SMA。TX 每条差分腿用一颗 `TCCH-80+`，四颗 GU1604 已置于 U0901 背面左右两侧；旧 43 nH / 220 nH 双装料结构删除。走线对称。
- ORX1、ORX2：首板全装巴伦、100 pF AC 耦合和座；并联 0 Ω直通位 DNP。无外部反馈时接 50 Ω，外部 PA 反馈必须经定向耦合、衰减和限幅。
- 本振全在 9009 片内，板级不另做 RF PLL。
- 75 MHz–6 GHz **单副天线 + 一组 π 值**做不到最优；匹配按调试频段填 π 位。75 MHz 端还受 TX 扼流和串联隔直限制，F28/F29 关闭前不得宣称全段覆盖。
- RF 区禁数字开关电源、禁止分割回波地。射频座外壳就近多过孔接地。

## 10. 连接器与结构预留

| 接口 | 实现 |
|------|------|
| 电源输入 | Type-C ×2（`UT12113-1240H-7H` + `TPS25730D`）+ Nano-Fit `105314` 测试口 |
| 射频 | GPPO-JHD12（TX ×2、RX ×2、ORx ×2 全部实贴）；铷钟 10 MHz 输入在 11 页 |
| 扩展 B2B | Hirose `FX23L-60S-0.5SV` ×2（J1301：bank 66 + RGMII；J1302：bank 45/46 + GTR3） |
| M.2 | 2230 M-key，PCIe Gen2 ×2 |
| 调试 | TC2050-IDC-NL（PS JTAG + UART0）；TC2030（MCU SWD） |
| 按键 / 指示 | `SKRTLAE010` ×3（电源 / 用户 / 复位）；`SK6805-1515` |
| 风扇 | ACES `50207-00471-001` 立式，`TPS22918` 高边 + `Si2302` PWM（监管 MCU 控制） |
| 屏蔽罩 | 射频区围框焊盘 |

板框近正方形 95–105 mm，见 [`handheld-terminal-min-system.md`](handheld-terminal-min-system.md) §14。MPSoC、9009 背面开窗或导热垫到壳体。

## 11. PCB 工艺（第一版）

| 项 | 现行 |
|----|------|
| 层数 | **10 层**（冻结；12 层更稳；**不要** 8 层单板集成） |
| 打样厂 | 嘉立创 **HDI 盲埋孔板**，叠层 **`JLCH101611Y1-2116`**。答复见 [`jlcpcb-fab-reply-2026-09-23.md`](jlcpcb-fab-reply-2026-09-23.md) |
| 阻抗（stackup §6 netclass） | JESD / LVDS **100 Ω 差分**（L3 3.7/10/3.7）；USB3 **90 Ω**；PCIe **85 Ω**；LPDDR4 **单端 39 Ω / 差分 76 Ω**（L5 与 L8 线宽不同，分层 netclass）；RF **50 Ω 单端**（L1 7.0 mil）。阻抗管控 ±10 % |
| 孔 | 一阶激光孔 0.125/0.275 mm 叠在 L2–L9 埋孔 0.15/0.30 mm 上；盘中孔 + 塞树脂电镀盖帽 |
| 表面 | **沉金 2 µin**（2u″，按板厂答复）；绿阻焊白字符 |
| 板框 | 近正方形 95–105 mm |
| 丝印 | 只印器件定位标记（极性、1 脚、外形）和基准点。位号不印在板上，见 `hardware/kicad/pascal-sdr-min/assembly/`。原理图或 PCB 改了位号、器件有无、所在层或坐标后，运行 `hardware/kicad/tools/silk_map.py` 重出对照图。~~BOOT 拨码~~（已取消） |

JESD 与 LPDDR4 禁止跨分割；时钟差分对与 SERDES 交叉时垂直换层并补回流过孔。

## 12. KiCad 原理图分页

工程名：`hardware/kicad/pascal-sdr-min/`。现行为 **6 个模块、18 页**，分页、页内器件与模块间接口以 [`schematic-hierarchy-2026-10-09.md`](schematic-hierarchy-2026-10-09.md) 和 `hardware/kicad/tools/frame_data.py` 为准：

| 模块 | 页 |
|------|----|
| M1 电源 | 01 Type-C / PD、01b Nano-Fit / eFuse / 常电、01c 监管 MCU、02 TPS65400、02b 核电 / GTH / 监测、03 射频 / 时钟电源 |
| M2 时钟 | 04 |
| M3 MPSoC | 05 电源球 / 配置、05b PL IO、06 PS MIO、07 LPDDR4、08 GTH / GTR |
| M4 射频 | 09 ADRV9009 数字、10 ADRV9009 射频 |
| M5 外设 | 11 GNSS / 铷钟口、12 人机 / 传感、13 存储 / M.2 / B2B |
| M6 机械 | 14 |

~~09-16 的 00–11 分页表、指向 schematic-readiness 10-01 §5~~（作废）。

库：MPSoC / 9009 / AD9528 的封装单独放 `hardware/kicad/lib/`，不要用临时画的焊盘直接铺板。

## 13. 上电与验收顺序

1. 空板：VIN 短路检查；PD 协商 9 / 15 V；eFuse、各 buck / LDO 空载电压与 EN / PG 时序。
2. 只贴电源 + MPSoC + 闪存：JTAG（TC2050）认到器件，下载 FSBL，UART0 出字。
3. 贴 LPDDR4：PS 内存测试（2133）。
4. 贴时钟：OCXO 预热 → AD9545 I²C 读 ID、输出 30.72 MHz → AD9528 SPI 读 ID、双环锁定，示波器看 DEV_CLK / SYSREF / GTH0 / FSYSREF 四路。
5. 贴 9009（可先不贴巴伦）：Talise 初始化、CLKPLL 锁定。
6. 通 GTH：QPLL 锁定，JESD 建链（RX / ORx / TX 三条）。
7. 贴 RF 匹配：单音 TX、RX 环回（电缆或耦合器）。

任一步失败不要跳步贴下一颗贵器件。

## 14. 与固件的接口契约

硬件冻结后，固件按下表对接，避免原理图改球软件不知道：

| 项 | 约定 |
|----|------|
| 9009 / AD9528 SPI | PL bank 65 共享 SPI，片选 `spi_csn_adrv9009` / `spi_csn_ad9528`；SCLK 上限按 AD9528 + AXC 电平转换取 |
| AD9528 | OUT0 / OUT5 / OUT6 / OUT12 ↔ 负载表（第 4 节）；no-OS `app_clocking.c` 须改输出通道与 `osc_in_cmos_neg_inp_en` |
| AD9545 | I²C0 地址 0x4A；OCXO_EN = MIO28 |
| GTH lane ↔ 9009 SERDOUT/SERDIN | RX0–3 ← SERDOUTA–D，TX0–3 → SERDINA–D（08 / 09 页，`pascal_pl_pins.csv`） |
| `adrv9009_reset_b`、TX/RX_EN、GPINT | PL bank 65（T7 等），见 `pascal_pl_pins.csv`；~~MIO / GEM PHY 复位~~（无 PHY） |
| UART0 | TC2050 口 |
| DEV_CLK 频率 | **245.76 MHz**，与 Talise profile `deviceClock_kHz = 245760` 一致 |

裸机路径：`firmware/no-OS` Talise + AD9528 驱动。Linux 后置。

## 15. 设计输出清单（第一版发板）

- 原理图 PDF + KiCad 工程
- 第 4、5、14 节三张连接表（时钟、JESD lane、GPIO）
- 叠层与阻抗报告
- BOM（库存料写盒号 C1-xxxx；外购料单独一页）
- [`current-bom-min-system-map.md`](current-bom-min-system-map.md) 中的外购缺口已买齐
- 上电时序示波器点位
- 不发外壳、不发 PA 板

## 16. XAZU4EV SFVC784 与 TE0820

本板（`XAZU4EV-SFVC784`，GTH 收发各 4 lane）的 **MPSoC 数字岛** 以 Trenz TE0820-05-4DI81MA 公开原理图/装配图为对照，内存仍用 **1 × D9WRW LPDDR4**，不要抄 SoM 的 DDR4 VTT 和 B2B。详见 [`te0820-xazu4ev-lpddr4-reference.md`](te0820-xazu4ev-lpddr4-reference.md)。

## 17. ADRV9009-ZU11EG 高速接口对照

9009 的 JESD204B、SYSREF、SYNC、SPI 对照 ADI ADRV9009-ZU11EG RF-SOM（公开 **Rev F** 原理图 + `hdl/projects/adrv9009zu11eg`）。那是双 9009 + `XCZU11EG-FFVF1517` + HMC7044B，本板仍是 1×9009 + AD9528。详见 [`adrv9009-zu11eg-jesd-reference.md`](adrv9009-zu11eg-jesd-reference.md)。
