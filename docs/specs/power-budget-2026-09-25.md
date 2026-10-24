# 各轨最坏电流预算（2026-09-25）

对象：便携终端主板全部电源轨。基线 [`power-architecture-2026-09-22.md`](power-architecture-2026-09-22.md)（两级三域）、[`rf-clk-buck-vcxo-2026-09-24.md`](rf-clk-buck-vcxo-2026-09-24.md)、[`mpsoc-te0820-tps82085-2026-09-24.md`](mpsoc-te0820-tps82085-2026-09-24.md)。
本页回答 [`design-review-2026-09-25.md`](design-review-2026-09-25.md) §4 步 1–2 与 C3/C4/C5。

证据标记：`[SPEC]` 手册数值（页内给出表号）；`[估]` 工程估算，写明依据；`[XPE]` 必须用 AMD XPE 复核后才能冻结。
手册全部在 [`docs/datasheet/<器件>/`](../datasheet/)（本次新增 17 个目录，见 §8）。

---

## 0. 结论先看

| # | 结论 | 依据 |
|---|---|---|
| 1 | **15 V 档全功能稳态最坏 ≈ 29 W**（2T2R TX 0 dB + ORx + OCXO 稳态 + 风扇），NVMe 平均再 +3 W，NVMe 峰值再 +7 W → **≈ 39 W < 45 W 合约**。前提是 §5 的 LDO 重构；若维持「5 V → LDO」现方案，**LDO 多烧 ≈ 4.5 W，峰值 ≈ 44 W，顶到合约** | §4、§5 |
| 2 | **`NCV59748` 是「双轨（VIN + VBIAS）」LDO，VIN 0.8–5.5 V，压差 60 mV**。现方案从 5 V 直降 1.8/3.3 V 白烧 1.4–1.5 W/颗（1.8V_TX、AD9545 两颗最重），DFN 3×3 θJA 41.5 °C/W → +60 °C。**必须改用 2.1 V / 3.6 V 预轨**，两颗 `TPS62913` 的输出电压从 5.0 V 改为 **2.1 V 与 3.6 V** | NCV59748 手册 p.1/p.5；§5 |
| 3 | **`AD9545` 核电是 1.8 V**（VDD 1.71–1.89 V），不是 3.3 V；IVDD 最坏 **430 mA**。OCXO→XOA 直通路径**必须交流耦合、瞬时电压 ≤ 1.2 V、推荐 800 mV p-p**，3.3 V CMOS 需 **≈ 4:1 衰减**（不是 DNP） | AD9545 Table 2/3/5 |
| 4 | **`TPS62916` 在 15 V→1.3 V 禁用 2.2 MHz**：占空比 8.7 %，导通 39 ns，手册 t<sub>ON(min)</sub> = **35 ns**（typ）。锁 **1 MHz**（t<sub>ON</sub> = 87 ns） | TPS62916 §5.5 |
| 5 | ~~`LP87524-Q1` 四路单相~~ **2026-10-01 撤**：全部 OTP 变体默认电压都不是 0.85 V，上电前无人能写 I²C。改为 **`MPM3860GQW-Z`（VCCINT，6 A，余量 50 %）+ `TPS82085` ×3（PSINTFP 2.5 A / PSINTLP / VCCINT_IO+BRAM）**，同 TE0820。见 [`mpsoc-core-power-2026-10-01.md`](mpsoc-core-power-2026-10-01.md) | 各变体 TRM；DS925 Table 2 |
| 6 | **`PS_MGTRAVTT` 是 1.8 V，不是 1.2 V**（DS925 Table 2：VPS_MGTRAVTT 1.746–1.854 V）。[`mpsoc-te0820-tps82085`](mpsoc-te0820-tps82085-2026-09-24.md) 第 5 颗 82085「@1.20 V → PS_MGTRAVTT」**错误**；`VCC_PSPLL` 才是 1.2 V（需 ≈ 60 mA 小 LDO）。第 5 颗 82085 **释放**（`3V3_SSD` 由 `TPS62913` #3 出，见 7） | DS925 Table 2 |
| 7 | **M.2 NVMe 2230 峰值 2.5–2.8 A @ 3.3 V** 不能挂 `TPS65400` SW4（2 A），也不能再挂 5V_DIG（SW1 会到 4.1 A）。**新增一路 VIN→3.3 V**：把第 5 颗 `TPS82085` 改为 5V_DIG→3.3 V 会顶满 SW1，故用 **`TPS62913` 第 3 颗 @ 3.3 V / 3 A 从 VIN** 供 M.2 + TF | §3.4 |
| 8 | **屏 4 轨落定**：IOVCC = 1.8V_DIG；VCI（2.7–3.6 V）**直接用 3.3 V**，不必 2.8 V LDO；ELVDD +4.6 / ELVSS 由 **`SGM3833`**（用户 2026-09-25 指定）产生，**从 3.3V_DIG 取电**（该芯片 VIN 2.9–4.5 V，不能挂 5 V） | HD191001C33 §5/§6；SGM3833A/B 手册 |
| 9 | 9 V 档（27 W）只够 数字 + 时钟 + 存储 ≈ 26 W，**射频必须关**；12 V 档（36 W）全射频可开，**NVMe 峰值须限**；15 V 全开。与电源架构页 §1.1 的三档一致，数字更新见 §6 | §6 |
| 10 | MPSoC 各轨原为 `[XPE]` 估值（合计 ≈ 7.5 W）。**2026-10-07 已用 Vivado `report_power`（routed，`-1Q`，50 °C，典型 / 最坏工艺）复核**：片上 4.15 / 4.78 W（不含 PL 数据通路）；PSINTFP + DDR 最坏 1.97 A < 2.7 A → `TPS82085` #5 锁定；**`VCCINT_VCU` 0.10 → 0.30 A、`MGTAVTT` 0.40 → 0.45 A、`VCC_PSPLL` 0.06 → 0.10 A、VCCINT_IO + BRAM 0.25 → 0.30 A** 上调，合计 ≈ 7.8 W。见 [`pl-build-power-2026-10-07.md`](pl-build-power-2026-10-07.md) | §1.3、§3.1 |

---

## 1. 负载清单与手册值

### 1.1 ADRV9009（`docs/datasheet/ADRV9009/ADRV9009.pdf` Table 2）`[SPEC]`

| 轨 | 2TX（450 MHz，ORx 关） | 2TX + 1 ORx | 2RX（200 MHz） | 本板最坏取值 |
|---|---|---|---|---|
| VDDA1P3（全部 1.3 V 模拟） | 1520 mA | 2073 mA | 1645 mA | — |
| VDDD1P3_DIG | 619 mA | 1541 mA | 984 mA | — |
| **1.3 V 合计** | 2.14 A | **3.61 A** | 2.63 A | **3.61 A**（ORx 开、TX QEC 跟踪） |
| VDDA1P8_TX | 455 mA（0 dB 衰减，满幅 CW） | 455 | 0.4 | **455 mA** |
| VDDA1P8_BB | 30 | 63 | 68 | **68 mA** |
| VDD_INTERFACE（1.8 V） | 8 | 8 | 8 | **8 mA**（+ SPI/GPIO 开关电流，取 30 mA） |
| VDDA_3P3 | 3 | 3 | 3 | **10 mA**（AUXADC +2.7、每路 AUXDAC +1.5） |
| 总功耗 | 3.68 W | 5.66 W | 3.57 W | 2T2R+ORx 全开取 **≈ 6.0 W** |

> 手册没有「2T2R 同时」一行；1.3 V 取 2TX+ORx 的 3.61 A 已覆盖 2RX 的 2.63 A（收发共用的 1.3 V 合成、时钟、SERDES 电流不叠加）。`TPS62916` 6 A 余量 40 %。

### 1.2 时钟链 `[SPEC]`

| 器件 | 轨 | 最坏 | 依据 |
|---|---|---|---|
| **AD9528** | 3.3 V | **≈ 300 mA**：双环核心 21+32+37+71 = 161 mA（Table 2 max）+ 4 路输出全部 LVDS 3.5 mA（OUT0 / OUT12 @245.76 MHz 各 ≈ 25 mA、OUT5 / OUT6 SYSREF 各 ≈ 23 mA，按 Table 2 122.88 / 409.6 MHz 最大值插值；10-10 更正，原写 HSTL）≈ 100 mA + 10 路未用通道掉电 4 mA×10 | `AD9528.pdf` Table 2/3；典型总功耗 1.68 W 是 14 路全开 |
| **AD9545** | **VDD 1.8 V** | **430 mA**（All Blocks Running max）；典型配置 355 mA | `ad9545.pdf` Table 3 |
| | VDDIOA/B 1.8 V | 8 mA | 同上 |
| **ROM1490X OCXO** | 3.3 V | **预热 1500 mW → 455 mA**；稳态 380 mW → **115 mA** | `OCXO-ROM1490X.pdf` §预热/稳态 |
| **VCXO Crystek `CVHD-950X-122.880`**（CMOS，2026-10-06 改锁） | 3.3 V | **15 mA typ / ≤ 25 mA**（CVHD-950 Rev Z）；原 A0145 估 ≈ 90 mA、VTEM ≤ 40 mA 均作废 | `3P3V_VCXO` 预算可按 25 mA 下调 |
| **9FGV0241**（PS-GTR 100 MHz ×2） | 1.8 V | **≈ 60 mA `[估]`** | `9fgv0241.pdf`（文本层未抽到数值，画板前补核） |
| PS_REF_CLK 33.3333 MHz（~~`VCC1-H3D-33M3333000`~~ **10-10 改 YXC `OT201633.3333MJBA4SL`** 2016） | 1.8 V | ~~≤ 15 mA~~ **≤ 4 mA**（1–40 MHz，2016） | YSO110TR DS p1 消耗电流表（`docs/datasheet/OT322524MJBA4SL/`） |

### 1.3 MPSoC `XAZU4EV-1SFVC784Q`（`docs/datasheet/MPSOC/ds925-zynq-ultrascale-plus.pdf`）

静态电流 `[SPEC]`（Table 9，−1、0.85 V、TJ 85 °C、空白配置）：I<sub>CCINTQ</sub> **684 mA**、I<sub>CCINT_IOQ</sub> 59 mA、I<sub>CCAUXQ</sub> 90 mA、I<sub>CCAUX_IOQ</sub> 32 mA、I<sub>CCBRAMQ</sub> 9 mA。上电最小电流（Table 10，ZU4）：I<sub>CCINTMIN</sub> **770 mA**、I<sub>CCAUXMIN</sub> 386 mA、I<sub>CCBRAM+INT_IO,MIN</sub> 257 mA —— 任何一路稳压器限流都不得低于此。

动态部分 `[XPE]`（估值，依据：ADI ADRV9009-ZU11EG 参考设计规模、TE0820 用 6 A 模块喂 VCCINT、UG583/XPE 每 GTH lane @ 10 Gb/s 约 130 mA MGTAVCC + 70 mA MGTAVTT）：

| 轨 | 电压 | 静态 | 动态估 | **最坏取值** | 备注 |
|---|---|---|---|---|---|
| VCCINT | 0.85 | 0.68 A | 2.3 A | **3.0 A** | JESD204B ×4 + DMA + 200 MHz 数据通路 + DSP；TJ 100 °C 静态会升到 ~0.9 A |
| VCCINT_IO + VCCBRAM | 0.85 | 0.07 A | 0.18 A | ~~0.25 A~~ **0.30 A** | 10-07 Vivado：稳态 0.09 A，**上电 0.30 A** |
| VCC_PSINTFP（+ `_DDR`） | 0.85 | — | — | **2.5 A** | APU 4×1.2 GHz（−1 上限 1200 MHz，Table 25）+ DDRC + 互连 |
| VCC_PSINTLP | 0.85 | — | — | **0.35 A** | RPU + LPD 外设 |
| VCCINT_VCU | 0.90 | — | — | ~~0.10 A~~ **0.30 A** | VCU 不用，仅漏电；仍须独立供电。10-07 Vivado 最坏工艺 50 °C 已 0.237 A |
| MGTAVCC | 0.90 | — | 4 lane × 0.13 + QPLL | **0.70 A** | |
| MGTAVTT | 1.20 | — | 4 lane × 0.07 | ~~0.40 A~~ **0.45 A** | 10-07 Vivado 0.378 A（4 lane @ 9.8304 G） |
| MGTVCCAUX | 1.80 | — | — | **0.05 A** | 1.8V_DIG 铁氧体 |
| PS_MGTRAVCC | 0.85 | — | 1 lane USB3 + 1 lane PCIe | **0.20 A** | |
| **PS_MGTRAVTT** | **1.80** | — | — | **0.10 A** | **1.8 V**（DS925 Table 2），不是 1.2 V |
| VCC_PSPLL | 1.20 | — | — | ~~0.06 A~~ **0.10 A** | 需干净 1.2 V，小 LDO；10-07 Vivado 0.069 A → LDO 额定 ≥ 150 mA |
| VCCAUX + VCCAUX_IO | 1.80 | 0.12 A | 0.13 A | **0.25 A** | MMCM/PLL |
| VCC_PSAUX + PSADC + PSDDR_PLL | 1.80 | — | — | **0.15 A** | |
| VCCO 1.8 V（MIO 500/501/502 + HP bank 给 9009 SPI/GPIO/SYSREF） | 1.80 | — | — | **0.30 A** | QSPI x8 + SD + ULPI 驱动 |
| VCCO_PSDDR | 1.10 | — | — | **0.40 A** | LPDDR4 ×32 PHY I/O |
| **MPSoC 合计** | | | | ~~≈ 7.5 W~~ **≈ 7.8 W** | 0.85 V 域 6.35 A ≈ 5.4 W。10-07 Vivado 片上 4.15 / 4.78 W（典型 / 最坏工艺，不含 PL 数据通路），见 [`pl-build-power-2026-10-07.md`](pl-build-power-2026-10-07.md) |

### 1.4 LPDDR4 `MT53D512M32D2DS-053 AUT:D`（`docs/datasheet/D9WRW/…automotive-lpddr4.pdf` Table 5，3733 Mb/s 单 die）`[SPEC]`

D2 = 2 die，×32 两 die 同时工作，按 **2×** 取；本板 −1 档 SFVC784 单 rank LPDDR4 上限 **2400 Mb/s**（DS925 Table 30），3733 表偏保守。

| 轨 | 单 die 最坏 | ×2 | 备注 |
|---|---|---|---|
| VDD2 1.1 V | IDD4R2 320 mA（读）/ IDD4W2 270 mA | **0.64 A** | 加刷新 IDD5 120 mA 不同时 |
| VDDQ 1.1 V | IDD4RQ 62.6 mA | **0.13 A** | |
| VDD1 1.8 V | IDD4R1 3.4 mA；IDD51 14 mA | **0.03 A** | |
| **1.1 V 合计（含 VCCO_PSDDR 0.4 A）** | | **≈ 1.2 A** | `TPS65400` SW2 4 A，30 % |

> 仓库原有 `docs/datasheet/D9WRW/MT53D512M32D2DS053AUTD-datasheet.pdf`（10-10 由 `datasheet/` 根目录移入）是分销商 3 页摘要页，标注「Product Status: Obsolete」。**用户 2026-09-25 确认 `AUT:D` 在产**，以此为准，摘要页的状态不采信。真手册在 `D9WRW/`。

### 1.5 存储、接口、人机、传感 `[SPEC]` / `[估]`

| 负载 | 轨 | 最坏 | 依据 |
|---|---|---|---|
| **QSPI `MT25QU01G` ×2** | 1.8 V | ICC3 四线读 @166 MHz ≈ 20 mA/片、ICC4 编程 35 mA/片 → **70 mA** | `MT25QU01G/…pdf` DC 表 |
| **USB3320**（ULPI PHY） | 1.8 V：I18 29.4 mA + IIO 5.9 mA → **36 mA**；3.3 V：**11.1 mA**（用外部 3.3 V，不走 VBAT 内置 LDO） | `usb3320.pdf` Table 4-1 |
| **HD3SS3212**（SS 翻转 mux） | 3.3 V | ≈ 60 mA `[估]` | 手册文本层未抽到数值 |
| **microSD（UHS-I）** | 3.3 V | **0.4 A**（SD 规范 UHS-I 200 mA 典型 / 400 mA 上限；插卡瞬态 0.8 A） | SD PHY 规范 |
| **M.2 2230 NVMe** | 3.3 V | **2.5–2.8 A 峰值**、平均 ≈ 1 A（2230 SSD 手册常见 max 2.7 A；PCI-SIG M.2 3.3 V ±5 %） | 待锁 SSD 型号后按其手册改 |
| **ZED-F9P** | 3.0 V（LDO） | 峰值 130 mA（捕获）、跟踪 85 mA；**VCC_RF 给外 LNA ≤ 50 mA**；主动天线偏置若走 3.3 V Bias-T 另 ≤ 100 mA → 合计 **0.25 A** | `ZED-F9P-04B_DataSheet.pdf` Table 16/15 |
| F9P V_BCKP | 备电 | 45 µA | 同上 Table 15 |
| **AMOLED HD191001C33** | IOVCC 1.8 V 7.8 mA；VCI 2.7–3.6 V 7.2 mA；**ELVDD 4.6 V / ELVSS −4.9 V** 由 `SGM3833` 产生 | 面板功耗 ≈ 0.5 W `[估]`（1.91"、350 nit）→ `SGM3833` 输入 3.3 V ≈ **0.25 A**（η 0.8，取整） | `HD191001C33.pdf` §6-1；SWIRE / OL_EN 脚 |
| **SK6812 ×2** | 5 V | 60 mA/颗 全白 → **0.12 A** | 通用 1515 幻彩规格 |
| **风扇**（4 pin） | 5 V | **10-11 台达 `KDB0305HA3-00`**：平均 0.35 A / 1.75 W，最大 0.50 A / 2.50 W。0 % PWM 时 0.2 mA。~~10-08 按 50×50×3 mm、启动 ≤ 1 A~~ | 承认书；`connectors-fpc-b2b-fan` §3.3 |
| **ADS7953-Q1** | 3.3 V | ≈ 15 mA `[估]` | |
| SHT40 / TMP1075 ×3 / ISM330DHCX / RV-3028 / STM6601 | 1.8 或 3.3 V | 合计 < 5 mA | 各手册 µA–mA 级 |
| **TPS25730D ×2** | VBUS 自供 | 控制器 ≈ 10 mA；VCONN 给 e-mark 线缆 ≤ 1 W（规范），不进板内轨 | `tps25730.pdf` |
| `TPS259474L` eFuse | VIN | eFuse Iq 0.6 mA；~~`SQJ479EP` 0.3 W~~（10-08 撤） | `tps25947.pdf` Table；`power-architecture` §2 |
| 稳压器自耗 | — | `TPS62913`/`62916` Iq 5 mA/颗；`TPS82085` 17 µA；`NCV59748` 数 mA | 各手册 |

---

## 2. 效率假设

| 变换 | η | 依据 |
|---|---|---|
| `TPS65400` 15 V → 5.0 / 3.3 V | 0.90 | 手册典型曲线量级 |
| `TPS65400` 15 V → 1.8 / 1.1 V | 0.85 | 低压比 |
| ~~`LP87524` 5 V → 0.85 V~~ | ~~0.87~~ | 已撤 |
| `MPM3860` 5 V → 0.85 V @ 3 A | 0.83 | 手册效率曲线 V<sub>OUT</sub> = 0.85 V `[估]` |
| `TPS82085` 5 V → 0.85–1.2 V | 0.85（≥ 1 A）/ 0.80（< 0.5 A）/ 0.82（2.5 A） | |
| `TPS82085` 5 V → 3.3 V | 0.92 | |
| `TPS62916` 15 V → 1.3 V @ 1 MHz | 0.85 | |
| `TPS62913` 15 V → 2.1 / 3.3 / 3.6 V | 0.88 / 0.90 / 0.90 | |
| LDO | V<sub>OUT</sub>/V<sub>IN</sub> | 热 = (V<sub>IN</sub> − V<sub>OUT</sub>) × I |

---

## 3. 数字域（`TPS65400-Q1` 四路）

### 3.1 SW1 → 5V_DIG（4 A）

| 下游 | 负载功率 | η | 从 5 V 取 |
|---|---|---|---|
| `MPM3860` VCCINT 3.0 A @ 0.85 | 2.55 W | 0.83 | 3.07 W |
| `TPS82085` #5 PSINTFP + _DDR 2.5 A @ 0.85 | 2.13 W | 0.82 | 2.59 W |
| `TPS82085` #6 PSINTLP 0.35 A @ 0.85 | 0.30 W | 0.80 | 0.37 W |
| `TPS82085` #7 VCCINT_IO + VCCBRAM 0.30 A @ 0.85 | 0.26 W | 0.80 | 0.32 W（核电四颗合计 6.35 W；原 `LP87524` 5.96 W） |
| `TPS82085` #1 VCCINT_VCU 0.30 A @ 0.9 | 0.27 W | 0.85 | 0.32 W |
| `TPS82085` #2 MGTAVCC 0.70 A @ 0.9 | 0.63 W | 0.85 | 0.74 W |
| `TPS82085` #3 MGTAVTT 0.45 A @ 1.2 | 0.54 W | 0.87 | 0.62 W |
| `TPS82085` #4 PS_MGTRAVCC 0.20 A @ 0.85 | 0.17 W | 0.85 | 0.20 W |
| SK6812 ×2 | 0.60 W | 1 | 0.60 W |
| 风扇（`TPS22918` 高边开关） | **2.50 W**（10-08，原 1.50） | 1 | 2.50 W（启动按 ≤ 5 W 预留） |
| ~~AMOLED 电源 IC 输入~~ | — | — | 移到 SW4（`SGM3833` VIN ≤ 4.5 V，不能吃 5 V） |
| **合计** | | | **11.32 W → 2.26 A**（风扇启动约 2.8 A）→ **SW1 占 57 %**（10-08 风扇改 0.5 A；10-07 为 10.32 W、52 %） |

> **禁止再往 5V_DIG 挂 M.2**：+9.9 W 峰值会把 SW1 推到 4.1 A。

### 3.2 SW2 → 1.1 V（4 A）：LPDDR4 0.77 A + VCCO_PSDDR 0.40 A = **1.2 A，30 %**。可考虑将 SW2 与 SW4 的 4 A / 2 A 角色对调（手册四路为 4/4/2/2 A），让 3.3 V 拿 4 A —— 见 3.4。

### 3.3 SW3 → 1.8V_DIG（2 A）

| 负载 | A |
|---|---|
| VCCAUX + AUX_IO | 0.25 |
| VCC_PSAUX + PSADC + PSDDR_PLL | 0.15 |
| MGTVCCAUX（铁氧体） | 0.05 |
| **PS_MGTRAVTT（铁氧体）** | 0.10 |
| VCC_PSPLL 1.2 V 小 LDO 输入 | 0.06 |
| VCCO 1.8 V（MIO ×3 bank + HP bank） | 0.30 |
| LPDDR4 VDD1 | 0.03 |
| QSPI ×2 | 0.07 |
| USB3320 1.8 + IO | 0.04 |
| 9FGV0241 | 0.06 |
| AMOLED IOVCC、传感器、电平转换 1.8 V 侧 | 0.03 |
| **合计** | **1.14 A → 57 %** |

### 3.4 SW4 → 3.3V_DIG（2 A）

| 负载 | A |
|---|---|
| ~~microSD~~ | 移到 `3V3_SSD`（案 A） |
| ZED-F9P 3.0 V LDO 输入 + 天线偏置 | 0.25 |
| **`SGM3833` 输入**（ELVDD + ELVSS，屏 ≈ 0.5 W / η 0.8） | **0.25** |
| AMOLED VDD/VCI（直接 3.3 V） | 0.01 |
| USB3320 3.3 V | 0.01 |
| HD3SS3212 | 0.06 |
| ADS7953、PS_REF 振荡器、传感器、RTC 3.0 V LDO 输入、拨码/按键上拉 | 0.06 |
| SK6812 电平转换、PSHOLD 转换、GPIO 上拉 | 0.02 |
| **合计（不含 M.2 / microSD）** | **0.66 A → 33 %** |
| M.2 NVMe 若也挂此处 | +2.8 A → **180 %，不可** |

**M.2 处置（三选一，建议 A）**：

| 案 | 做法 | 代价 |
|---|---|---|
| **A（已锁）** | **第 3 颗 `TPS62913RPUR` 从 VIN 出 `3V3_SSD` 3 A**，专供 M.2 + microSD；SW4 剩 0.66 A（含 `SGM3833`） | 多 1 颗 2×2 QFN + 电感；两颗 62913 已在 BOM，同料 |
| B | SW2/SW4 角色对调：4 A 的 SW2 做 3.3 V（M.2 + 全部 3.3 V ≈ 3.6 A，90 %），2 A 的 SW4 做 1.1 V（1.2 A，60 %） | 不加料，但 3.3 V 余量只有 10 %，且 SSD 突发电流会打到 LPDDR4 同一颗 PMIC 的环路 |
| C | 不做 NVMe，只留座不贴 | 砍功能 |

### 3.5 数字域从 VIN 取电

(9.99 + 1.32 + 2.05 + 2.18) W / 0.9 = **17.3 W**（10-01 核电改定后；原 16.9 W）；`3V3_SSD`（M.2 + microSD）平均 (1.0 + 0.4) × 3.3 / 0.9 = **5.1 W**，峰值 (2.8 + 0.4) × 3.3 / 0.9 = **11.7 W**。

---

## 4. 射频域与时钟域

### 4.1 `TPS62916-Q1` → 1P3_RF

3.61 A @ 1.3 V = 4.69 W；η 0.85 → **5.5 W 从 VIN**。f<sub>SW</sub> **锁 1 MHz**（结论 4）。铁氧体七子域按框架 §7.1。

### 4.2 1.8 V 射频（TX / BB / IF）

0.455 + 0.068 + 0.03 = **0.55 A**。

### 4.3 时钟域

| 轨 | A（稳态） | A（预热期） |
|---|---|---|
| 3P3V_CLK1（AD9528） | 0.30 | 0.30 |
| 3P3V_VCXO | 0.09 | 0.09 |
| 3P3V_OCXO | 0.115 | **0.455** |
| 3.3V_VDDA（9009） | 0.01 | 0.01 |
| **3.3 V 合计** | **0.52** | **0.86** |
| 1.8V_AD9545（VDD + VDDIO） | **0.44** | 0.44 |

---

## 5. LDO 重构：为什么 5 V 预轨必须改

`NCV59748` 手册第 1 页：**双轨 LDO**，VIN 0.8–5.5 V 只走功率，VBIAS 2.7–5.5 V 供误差放大器/基准；压差 **60 mV @ 1.5 A**。它的设计目的就是「从一个刚好高一点的预轨」出低压，而不是从 5 V 硬降。

### 5.1 现方案（`TPS62913` ×2 都出 5.0 V）的 LDO 热

| LDO | I | ΔV | 热 | DFN 3×3 温升（41.5 °C/W） |
|---|---|---|---|---|
| 1.8V_TX | 0.455 | 3.2 | **1.46 W** | +60 °C |
| 1.8V_BB + IF | 0.10 | 3.2 | 0.32 W | +13 |
| AD9545 1.8 V | 0.44 | 3.2 | **1.41 W** | +58 |
| AD9528 3.3 V | 0.30 | 1.7 | 0.51 W | +21 |
| VCXO 3.3 V | 0.09 | 1.7 | 0.15 W | |
| OCXO 3.3 V（预热） | 0.455 | 1.7 | **0.77 W** | +32 |
| **合计** | | | **≈ 4.6 W（预热）/ 4.0 W（稳态）** | 两颗 LDO 结温逼近 125 °C |

### 5.2 改法（**已锁 2026-09-25，用户选定**）

> 用户接受 AD9545 1.8 V 与 1.8V_TX 共用 `2V1_PRE`（各自独立 LDO）。这放宽了「射频域 / 时钟域 buck 独立」原则，**布局补偿**：两颗 LDO 输入各自就近 10 µF + 铁氧体隔离，AD9545 LDO 的输入电容不与 1.8V_TX 共焊盘，预轨分支在 buck 输出端星形分出。

```
VIN 9–15 V
 ├─ TPS62916-Q1 @ 1.3 V, 1 MHz → 1P3_RF（不变）
 ├─ TPS62913 #1 @ 2.1 V  → 2V1_PRE
 │     ├ NCV59744 → 1.8V_TX          0.455 A  热 0.14 W   VBIAS ← 3V6_PRE
 │     ├ NCV59744 → 1.8V_BB + VDD_IF 0.10 A   热 0.03 W   VBIAS ← 3V6_PRE
 │     └ NCV59744 → 1.8V_AD9545      0.44 A   热 0.13 W   VBIAS ← 3V6_PRE
 ├─ TPS62913 #2 @ 3.6 V  → 3V6_PRE
 │     ├ NCV59744 → 3P3V_CLK1（AD9528 + 9009 VDDA_3P3）0.31 A  热 0.09 W   VBIAS ← 5V_BIAS
 │     ├ NCV59744 → 3P3V_VCXO        0.09 A   热 0.03 W   VBIAS ← 5V_BIAS
 │     └ NCV59744 → 3P3V_OCXO        0.455 A  热 0.14 W（预热）   VBIAS ← 5V_BIAS
 └─ TPS62913 #3 @ 3.3 V  → 3V3_SSD（M.2 + microSD，§3.4 案 A）

5V_DIG ─ BLM18KG471SN1D ─ 5V_BIAS（每颗 BIAS 脚就近 1 µF）
```

> **10-10 改**（[`adrv9009-supply-noise-2026-10-10.md`](adrv9009-supply-noise-2026-10-10.md)，用户选方案 A + 1.8 V 升级）——现行树：
>
> ```
> ├─ TPS62916 @ 1.310 V → 1P3_RF → VDDD1P3_DIG（只剩 9009 数字，最坏 1.54 A）
> ├─ TPS62913 #4 @ 1.659 V → 1V65_PRE → ADP1763-1.3 → VDDA1P3_ANLG   2.07 A  热 0.70 W
> ├─ TPS62913 #1 @ 2.515 V → 2V5_PRE（原 2V1_PRE）
> │     ├ ADM7154-1.8 → 1.8V_TX         0.455 A  热 0.33 W
> │     ├ ADM7154-1.8 → 1.8V_BB → FB → VDD_INTERFACE  0.08 A  热 0.06 W
> │     └ NCV59744    → 1.8V_AD9545     0.44 A   热 0.31 W   VBIAS ← 3V6_PRE
> ```
>
> LDO 总热由 ≈ 0.55 W 升到 ≈ 1.6 W（主要是 `ADP1763`），换来模拟 1.3 V 与 1.8 V 的低噪声后级。`TPS62913` 4 颗，`NCV59744` 4 颗。

> **10-08 改**（[`ncv59744-eval-2026-10-08.md`](ncv59744-eval-2026-10-08.md)，用户确认）：6 颗 `NCV59748` 全换库存 `NCV59744MNADJTBG`（3 A，QFN20 5×5）。原"VBIAS 全接 3V6_PRE"对 3.3 V 三路**不成立**：N 沟道调整管要求 V<sub>BIAS</sub> − V<sub>OUT</sub> ≥ VBIAS 压差（`NCV59744` ≤ 1.5 V），3.6 − 3.3 = 0.3 V 不能稳压。现 3.3 V 三路 VBIAS 改 `5V_BIAS`（差 1.7 V），1.8 V 三路保持 `3V6_PRE`（差 1.8 V），都满足 `NCV59744` VIN 压差的规格条件 V<sub>BIAS</sub> − V<sub>OUT</sub> ≥ 1.62 V。

| 项 | 现方案 | 改后 |
|---|---|---|
| LDO 总热 | 4.0–4.6 W | **≈ 0.55 W** |
| 从 VIN 取电（射频 1.8 + 时钟） | (2.75 + 4.8) / 0.9 = **8.4 W** | 1.16/0.88 + 1.87/0.9 + 0.79/0.88 = **4.3 W** |
| LDO 数量 | 「×N」未定 | **×6**（10-08 型号改 `NCV59744`） |
| `TPS62913` 数量 | 2 | **3**（含 SSD） |
| 预轨余量 | — | VIN：2.1 − 1.8 = 300 mV、3.6 − 3.3 = 300 mV，均 > `NCV59744` 压差 195 mV（3 A 最坏）。VBIAS：见上方 10-08 注 |

> 保留样板做法的备选：ADI `ADRV9009-W/PCBZ` 的 `VDDA1P8` 是 **buck 直出、LDO 位 DNI**。若布局阶段 1.8V_TX 的 LDO 放不下，可把 `TPS62913 #1` 改 1.8 V 直出 + 铁氧体，但 AD9545 仍应吃 LDO（其 1.8 V 决定 holdover 相噪），此时 AD9545 需另取预轨。**默认按上图走。**

### 5.3 OCXO 供电（C3 闭合）

改后 OCXO 从 3V6_PRE 经 LDO，预热热耗 0.14 W，**不需要**改挂数字 3.3 V。OCXO 预热 0.455 A 与 AD9528/VCXO 分 LDO，不会拉低时钟轨。

---

## 6. 整机功率与 PD 三档

| 域 | 稳态最坏（W，VIN 侧） | 备注 |
|---|---|---|
| 数字（§3.5） | 17.3 | 含风扇、灯、屏 |
| `3V3_SSD` | 5.1 平均 / **11.7 峰值** | NVMe 顺序写峰值 + microSD |
| 1P3_RF | 5.5 | 2T2R + ORx，TX 0 dB |
| 射频 1.8 V（改后） | 1.3 | |
| 时钟 3.3 + 1.8 V（改后） | 3.1 | OCXO 稳态；预热期 +1.3 |
| 入口损耗（eFuse + PD 控制器内置通路 + 分压监测；10-08 撤 `SQJ479` 0.3 W，预算不下调留余量） | 0.5 | |
| **合计** | **32.8 W 稳态；39.4 W NVMe 峰值** | 旧「5 V → LDO」方案分别 36.9 / 43.5 W。**10-08 风扇 0.3 → 0.5 A 后各 +1.1 W（VIN 侧）：33.9 / 40.5 W**；**10-10 射频低噪声 LDO 后级（1V65_PRE → ADP1763、2V5_PRE → ADM7154）再各 +1.3 W：35.2 / 41.8 W**（见 `adrv9009-supply-noise-2026-10-10.md`） |

| PD 档 | 合约 | 可开 | 说明 |
|---|---|---|---|
| **15 V / 3 A = 45 W** | 全功能 | 39.4 W 峰值 < 45 W，余 12 % | OCXO 预热（+1.3 W）与射频满发**互斥**：预热在开机阶段，9009 初始化必须等 AD9528 锁定，天然满足 |
| 12 V / 3 A = 36 W | 全射频 + NVMe 限速 | 32.8 W 稳态 < 36；NVMe 峰值 39.4 > 36 → 固件限 NVMe 队列深度或功耗状态 | 与电源架构页 §1.1「受限」一致 |
| 9 V / 3 A = 27 W | 管理域 | 数字 17.3 + 时钟 3.1 + SSD 平均 5.1 + 入口 0.5 = **26.0 W**（余 4 %，NVMe 宜限速）→ 射频**不能开**，风扇降速。**10-08 风扇 0.5 A 满速时为 27.1 W，超合约** → 监管 MCU 在 9 V 档把风扇 PWM 限到约 60 % 以下（或 NVMe 限速） | 与「管理域」一致 |
| 5 V（笔记本口） | 不开机；5 V 维护模式待议 | 仅 PS + NOR + 屏 ≈ 6–8 W，在 15 W 内**功率上够**；挡住它的是 PD Min 9 V strap 与 UVLO 8.2 V，做维护模式要加一条 5 V 辅路绕过 `TPS65400` | `design-review-2026-09-25` C8 |

---

## 7. 由本预算得出的器件数量与设置（供原理图）

| 器件 | 数量 | 设置 / 分配 |
|---|---|---|
| `TPS65400QRGZRQ1` | 1 | SW1 5.0 V（52 %）；SW2 1.1 V（30 %）；SW3 1.8 V（57 %）；SW4 3.3 V（33 %，含 `SGM3833`）；**f<sub>SW</sub> = 400 kHz**（10-07，t<sub>ON(min)</sub> 限制，[`small-parts-lock-2026-10-07.md`](small-parts-lock-2026-10-07.md) §3.1） |
| ~~`LP87524-Q1`~~ | 0 | **2026-10-01 撤**，见 [`mpsoc-core-power-2026-10-01.md`](mpsoc-core-power-2026-10-01.md) |
| **`MPM3860GQW-Z`** | **1** | VCCINT 0.85 V（20.0 k / 47.5 k，BGA 处远端采样），3.0 A `[XPE]` / 6 A |
| `TPS82085SILR` | **7** | #1 VCCINT_VCU 0.90 V；#2 MGTAVCC 0.90 V；#3 MGTAVTT 1.20 V；#4 PS_MGTRAVCC 0.85 V；**#5 VCC_PSINTFP + _DDR 0.85 V（2.5 A）**；**#6 VCC_PSINTLP 0.85 V**；**#7 VCCINT_IO + VCCBRAM 0.85 V**。（09-25 释放的旧 #5「PS_MGTRAVTT 1.2 V」为错，PS_MGTRAVTT 1.8 V 走 1.8V_DIG 铁氧体） |
| **`VCC_PSPLL` 1.2 V LDO** | **1（新增）** | Vivado 0.069 A，预算 0.10 A，**额定 ≥ 150 mA**，从 1.8V_DIG；✅ **`TPS72012QDRVRQ1`**（10-07 锁；BIAS 接 `PSPLL_BIAS` = 5V_DIG 经 `BAT54J` + 10 µF，10-09） |
| `TPS62916QRPYRQ1` | 1 | **1.310 V**（1.37 k / 2.15 k，10-10 改），**f<sub>SW</sub> = 1 MHz**（S-CONF→GND），L = `XGL4020-102MEC` |
| `TPS62913RPUR` | **4**（10-10 +1） | #1 ~~2.1 V~~ **2.5 V**（10.7 k / 4.99 k，1 MHz，10-10）；#2 **3.6 V**（17.4 k / 4.99 k，2.2 MHz）；#3 **3.3 V**（15.8 k / 4.99 k，`3V3_SSD`，2.2 MHz）；**#4 1.65 V**（5.36 k / 4.99 k，1 MHz，`1V65_PRE`，10-10）；L ~~统一 `74438356022`~~ 10-10 起 #1 / #2 / #4 `DFE322520FD-2R2M=P2`、#3 保留 `74438356022` |
| **`ADP1763ACPZ-1.3-R7`**（10-10 新增） | **1** | 1V65_PRE → VDDA1P3_ANLG，固定 1.3 V；C<sub>SS</sub> 10 nF；见 [`adrv9009-supply-noise-2026-10-10.md`](adrv9009-supply-noise-2026-10-10.md) |
| **`ADM7154ACPZ-1.8-R7`**（10-10 新增） | **2** | 2V5_PRE → 1.8V_TX / 1.8V_BB，固定 1.8 V |
| **`NCV59744MNADJTBG`**（10-08 由 `NCV59748` 改，库存客供） | ~~6~~ **4**（10-10） | 1.8V_AD9545 12.4 k / 10.0 k；3.3 V 三路 ~~31.6 k / 10.0 k~~ **30.9 k / 9.88 k → 3.302 V**（10-09 审计，原值 3.33 V 偏高）；VBIAS：1.8 V←`3V6_PRE`，3.3 V←`5V_BIAS`；QFN20 5×5，NC→GND |
| **`SGM3833BYTQ16G/TR`**（B 版已定，见 [`amoled-power-sgm3833-2026-09-25.md`](amoled-power-sgm3833-2026-09-25.md)） | 1 | VO1 = ELVDD 4.6 V、VO2 = ELVSS，VO3（AVDD）不用；**输入 3.3V_DIG 经 P-FET 负载开关**（VIN 2.9–4.5 V） |
| ZED-F9P 3.0 V LDO **`LP5907MFX-3.0/NOPB`** | 1（10-07 锁） | 0.25 A，从 3.3V_DIG |
| RTC 3.0 V LDO **`TPS70930QDBVRQ1`** | 1（10-07 锁） | µA 级 |
| OCXO → AD9545 XOA 衰减 | 1 组 | 3.3 V CMOS → ≈ 0.8 V p-p，交流耦合，瞬时 ≤ 1.2 V；**实贴，不是 DNP** |

### 7.1 反馈 / 补偿初值（2026-10-09 回填，与原理图 02 / 02b / 03 一致）

公式：`TPS65400` V<sub>REF</sub> = 0.8 V → V<sub>OUT</sub> = 0.8(1+R<sub>top</sub>/R<sub>bot</sub>)；`MPM3860` V<sub>FB</sub> = 0.6 V；`TPS82085` / `TPS62913` / `TPS62916` / `NCV59744` V<sub>FB</sub> = 0.8 V（10-09 更正：`TPS82085` 原误写 0.6 V，原理图分压按 0.8 V 计算）。补偿为手册典型 Type II / 模块内置，首板再调。

| 轨 | 器件 | R<sub>top</sub> | R<sub>bot</sub> | 设定 | 补偿 / 其它 |
|---|---|---|---|---|---|
| 5V_DIG | TPS65400 SW1 | 52.3 k | 10.0 k | 4.984 V | Rc 287 k / Cc 1.5 nF / Croll ~~33 pF~~ **18 pF**（10-10：C0290 改 `T520B227M006ATE025`，ESR 40 → 25 mΩ，Table 3 重算）；Css 15 nF；L 6.8 µH；f<sub>SW</sub> 400 kHz（ROSC 475 kΩ） |
| 1.1 V | TPS65400 SW2 | 15.0 k | 40.2 k | 1.099 V | Rc 43.2 k / Cc 3.3 nF / Croll 22 pF；Css 15 nF；L 6.8 µH |
| 1.8V_DIG | TPS65400 SW3 | 24.9 k | 20.0 k | 1.796 V | Rc 66.5 k / Cc 3.3 nF / Croll 22 pF；Css 15 nF；L 10 µH |
| 3.3V_DIG | TPS65400 SW4 | 31.6 k | 10.0 k | 3.328 V | Rc 26.1 k / Cc 5.6 nF / Croll 10 pF；Css 15 nF；L 10 µH |
| VCCINT 0.85 V | MPM3860 | 20.0 k | 47.5 k | 0.853 V | DS Table 1：CF 39 pF ∥ R<sub>top</sub>（接本地 VCCINT）；Css 22 nF；**10-10 远端采样**：R<sub>top</sub> 接 `VCCINT_SNS`（R0517 0 Ω 在 BGA 核心球下，R0354 100 Ω 开路兜底），见 [`mpsoc-pdn-layout`](mpsoc-pdn-layout-2026-10-10.md) §4.1 |
| VCC_PSINTLP / FP / IO / PS_MGTRAVCC 0.85 V | TPS82085 | 6.34 k | 100 k | 0.850 V | 模块内置 |
| VCCINT_VCU / MGTAVCC 0.90 V | TPS82085 | 10.0 k | 80.6 k | 0.900 V | 模块内置 |
| MGTAVTT 1.20 V | TPS82085 | 10.0 k | 20.0 k | 1.200 V | 模块内置 |
| 1P3_RF 1.310 V | TPS62916 | 1.37 k | 2.15 k | 1.3098 V | S-CONF→GND（1 MHz）；C<sub>NR/SS</sub> 470 nF；L 1 µH（10-10 晚：原 3.21 k / 4.99 k 为 E192 值、嘉立创无料，改 E96 且 R2 ≤ 5 kΩ（手册 p21）；±1 % 后上沿余量 0 → 7 mV，扣磁珠 + 走线后下沿仍余 11 mV） |
| 1V65_PRE | TPS62913 #4 | 5.36 k | 4.99 k | 1.659 V | S-CONF 22.1 k→GND（1 MHz）；C<sub>NR/SS</sub> 470 nF；PG 与 TPS62916 线与成 PG_1P3（10-10） |
| 2V5_PRE | TPS62913 #1 | 10.7 k | 4.99 k | 2.515 V | S-CONF 22.1 k→GND（1 MHz，开输出放电，10-09）；C<sub>NR/SS</sub> 470 nF（10-10 由 8.06 k / 2.091 V 改） |
| 3V6_PRE | TPS62913 #2 | 17.4 k | 4.99 k | 3.589 V | S-CONF 18.2 k→GND（2.2 MHz，开输出放电，10-09）；C<sub>NR/SS</sub> 470 nF |
| 3V3_SSD | TPS62913 #3 | 15.8 k | 4.99 k | 3.333 V | S-CONF 18.2 k→GND（2.2 MHz，开输出放电，10-09）；C<sub>NR/SS</sub> 470 nF |
| 1.8V_AD9545 | NCV59744 | 12.4 k | 10.0 k | 1.792 V | Css 10 nF |
| VDDA1P3_ANLG | ADP1763-1.3 | — | — | 1.300 V 固定 | C<sub>SS</sub> 10 nF；C<sub>REF</sub> / C<sub>REG</sub> 1 µF；C<sub>IN</sub> / C<sub>OUT</sub> 22 µF |
| 1.8V_TX / 1.8V_BB | ADM7154-1.8 | — | — | 1.800 V 固定 | C<sub>IN</sub> / C<sub>REG</sub> / C<sub>OUT</sub> 22 µF；C<sub>BYP</sub> / C<sub>REF</sub> 1 µF |
| 3P3V_CLK1 / VCXO / OCXO | NCV59744 | 30.9 k | 9.88 k | 3.302 V（10-09 由 3.328 V 下调，留 LDO 余量） | Css 10 nF |

PG_PU 分压（5V_DIG→≈3.0 V）：2.00 k / 3.01 k。EN_CORE：10.0 k / 24.9 k（≈1.43 V）。ENSW2/4：10.0 k / 36.5 k（1.8V_DIG→≈1.41 V）。

---

## 8. 本次入库手册（`docs/datasheet/`）

| 目录 | 文件 | 版本 / 来源 |
|---|---|---|
| `MPSOC/` | `ds925-zynq-ultrascale-plus.pdf` | v1.17（镜像，AMD 直链被拒）；本页 GTH/供电数值另按在线 v1.23/v1.30 文本核对一致 |
| `D9WRW/` | `MT53D512M32D2DS-053-automotive-lpddr4.pdf` | Micron 200b 汽车级 LPDDR4/4X Rev. E 01/19（Octopart 镜像） |
| `AD9545/` | `ad9545.pdf` | Rev. C |
| `LP87524-Q1/` | `lp87524-q1.pdf` | SNVSB23 |
| `TPS82085/` | `tps82085.pdf` | TI |
| `TPS62913/` | `tps62913.pdf` | TI |
| `TPS62916-Q1/` | `tps62916-q1.pdf` | TI |
| `NCV59748/` | `ncv59748-d.pdf` | onsemi（10-08 起不用） |
| `NCV59744/` | `ncv59744-d.pdf`、`ncp59744-d.pdf` | onsemi NCV59744/D Rev 2（10-08） |
| `TPS25730/` | `tps25730.pdf` | TI |
| `ADS7953-Q1/` | `ads7953-q1.pdf` | SBAS652A |
| `USB3320/` | `usb3320.pdf` | DS00001792E |
| `HD3SS3212/` | `hd3ss3212.pdf` | SLASE74F |
| `ISM330DHCX/` | `ism330dhcx.pdf` | ST |
| `SHT40/` | `sht4x.pdf` | Sensirion |
| `TMP1075/` | `tmp1075.pdf` | TI |
| `ZED-F9P/` | `ZED-F9P-04B_DataSheet.pdf` | UBX-21044850 R05 |
| `MT25QU01G/` | `mt25q_qlkt_u_01g_bbb_0.pdf` | Rev. B 06/16（镜像） |

后补：`SGM3833/SGM3833A-B.pdf`（Rev. A 2019-12）、`SKRTLAE010/SKRTLAE010.pdf`（ALPS SKRT 系列）。未入库：Taitien `A0145` VCXO、NVMe SSD、风扇。

---

## 9. 未决（挡冻结）

1. ~~**XPE**（`xazu4ev-sfvc784-1Q-q`）~~ ✅ **2026-10-07 用 Vivado `report_power` 复核**：PSINTFP + DDR 最坏 1.97 A < 2.7 A，`TPS82085` #5 不改；VCU / MGTAVTT / PSPLL / INT_IO 预算上调。见 [`pl-build-power-2026-10-07.md`](pl-build-power-2026-10-07.md)。剩余：完整 PL HDL（JESD204B + DMA + DSP）出来后复跑，收紧 VCCINT 3.0 A。
2. ~~§5.2 预轨方案、§3.4 M.2 方案~~ ✅ **已锁（2026-09-25）**：`TPS62913` #1 = 2.1 V、#2 = 3.6 V，AD9545 挂 `2V1_PRE`；M.2 用**案 A**（`TPS62913` #3 @ 3.3 V → `3V3_SSD`）。
3. ~~AMOLED 电源 IC~~ ✅ `SGM3833B`（2026-09-25）；~~F9P 3.0 V LDO、RTC 3.0 V LDO、`VCC_PSPLL` 1.2 V LDO 的 MPN~~ ✅ 10-07 锁；上电时序见 [`power-sequence-2026-10-07.md`](power-sequence-2026-10-07.md)。
4. VCXO A0145 与 9FGV0241 电流补核（手册入库）。
5. ~~D9WRW `AUT:D` 生命周期~~ ✅ 用户确认在产（2026-09-25）。

---

## 2026-10-24 余量审计补记

原「`TPS62913` #3 → `3V3_SSD` 3 A」在 NVMe 峰 2.8 A + µSD 时余量 <10%。已改为 **`TPS62916QRPYRQ1`（U0304，6 A）**，见 [power-margin-decouple-audit-2026-10-24.md](power-margin-decouple-audit-2026-10-24.md)。上表历史行保留；BOM/原理图以 p03 生成器与该审计为准。
