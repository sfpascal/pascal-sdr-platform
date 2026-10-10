# 电感与大体积器件缩小评估（2026-10-10）

> **范围**：板上全部电感 / 磁珠，以及 courtyard ≥ 12 mm² 的器件（脚本按 `.kicad_pcb` 现状 + 锁料表列出 73 种）。原则：**功率 / 功能条件不降级的前提下取最小封装**；选型、手册、主芯片规格书要求逐条核。
> **状态（10-10 晚，已落地）**：用户选 **A 档全做 + B 档只做 C0290 + Y0404 用 2016**；§5 ADS7953 QFN、§8 巴伦、§9 TPS7A94 不做。生成器、库、锁料表、文档已改，见 §12。
> **数据来源**：嘉立创 / LCSC 现货（10-10 晚查询）；TI `tps62913` p25 Table 8-4、`tps62916-q1` p20 Table 7-4、`tps65400-q1` p7 / p21 / p57、`tps25730` §8.5、`tps7a94` p5–p6；YXC YSO110TR 手册 p1（`docs/datasheet/OT322524MJBA4SL/`）。面积用 courtyard（含焊盘外延），新件为估算（≈）。

## 1. 结论

| 档 | 项 | 节省（≈ mm²） |
|---|---|---|
| **A：直接可换**（同功能、手册背书、只换料 / 封装） | §2.1 L0203 / L0204、§2.2 L0302 / L0303 / L0305、§2.4 L1203、§3 FB1201、§4.1 C0390、§6 Y0404、§7 D0103 / D0104（+ DNP D0116） | ≈ 230 |
| **B：可换但要重核电路** | §4.2 C0290（补偿 + 降额）、§5 U0213 ADS7953 改 QFN、§8 T0401 巴伦、§9 NCV59744 ×4 → TPS7A94 | ≈ 220 |
| **C：保持** | 见 §10（含 L0201 / L0202、L0301、L0304、FB0301 / FB0302、1210 MLCC 组、射频 / 时钟 / 连接器 / 用户库存件） | — |

A + B 全做约省 **450 mm²**（板面 9 800 mm² 的 4.6 %），主要集中在 02 / 03 / 04 电源时钟区。

## 2. 电感

### 2.1 `TPS65400` SW3 / SW4（L0203 / L0204，`IHLP2525CZER100M01` 10 µH）→ **Würth `74438357100`**（A）

- 约束：PMBus 不接（`schematic-readiness-2026-10-08`、`power-sequence`），限流为**出厂默认**：SW3 / SW4 **3 A**，精度 +25 % → 最坏 **3.75 A**（`tps65400-q1` p7、p21 Table 2）。按"短路时电感不饱和"取 I<sub>sat</sub> ≥ 3.75 A；工作峰值 1.34 A（SW3）。
- `74438357100`：WE-MAPI 4030，10 µH，4.1 × 4.1 × 3.1 mm，DCR 101 mΩ typ / 110 mΩ max（原件 102 mΩ，损耗不变）；C2651175 库存 296（10 板需 20）。与 L0302 等同系列。
- **落地时按 Würth 手册 rev 003.002 更正**（原写 I<sub>sat</sub> 4.6 A / I<sub>rms</sub> 2.7 A 为分销商参数）：**I<sub>sat</sub> 3.0 A（10 % 跌落）/ 5.95 A（30 % 跌落）**，I<sub>RP,40K</sub> 3.05 A。最坏限流 3.75 A 低于 30 % 点、高于 10 % 点：短路时电感量下降 10–30 %，不会硬饱和（金属合金软饱和）；工作峰值 1.34 A 远低于 10 % 点。原件 I<sub>sat</sub> 按 `small-parts-lock` §3.1 记 7 A，新件短路余量比原件小，但仍满足"限流时不硬饱和"的判据，结论不变。
- 电感值不变，`TPS65400` 补偿不用重算。面积 62.5 → 22（×2）。高度 3.0 → 3.1 mm。

### 2.2 `TPS62913` #1 / #2 / #4（L0303 2V5_PRE、L0302 3V6_PRE、L0305 1V65_PRE，`74438356022`）→ **Murata `DFE322520FD-2R2M=P2`**（A）

- 手册 p25 Table 8-4 原文列入：2.2 µH，3.2 × 2.5 × 2.0 mm，**I<sub>sat</sub> 5 A（30 % 跌落）/ 46 mΩ**。手册要求 I<sub>sat</sub> ≥ 工作峰值 × 1.2。
- 峰值（V<sub>IN</sub> 15.75 V）：#2 0.86 A + ΔI/2 0.29 = 1.15 A；#1 ≈ 1.0 + 0.48 = 1.5 A；#4 2.1 + 0.34 = 2.4 A（×1.2 = 2.9 A）。全部 < 5 A；I<sub>rms</sub> 2.9 A > 2.1 A。#4 多耗约 50 mW。
- 原件 `74438356022` 手册同表 I<sub>sat</sub> 5.2 A，与新件同档，短路行为一样。
- C2045365 库存 2 268；与 SGM3833 L1 / L2 的 `DFE322520FD-4R7M=P2` 同封装。面积 22 → 14.6（×3）。
- **#3 3V3_SSD（L0304）不换**：峰值 3.29 A × 1.2 = 3.95 A，I<sub>rms</sub> 接近 2.9 A，余量不够。

### 2.3 `TPS62916`（L0301，`XGL4020-102MEC`）— 保持

手册 Table 7-4 最小只列到 4 × 4（XGL4020 / 74438356010）；峰值 5.1 A，3.2 × 2.5 的 1 µH 件 I<sub>sat</sub> 不够且不在推荐表内。

### 2.4 `SGM3833` L3（L1203，`LQH3NPN100MMEL` 10 µH）→ **Murata `DFE201610E-100M=P2`**（A）

SW3 限流最大 0.5 A，VO3 不用（按 QT18 参考保留）。新件 2.0 × 1.6 × 1.0 mm，I<sub>sat</sub> 1.0 A，DCR 780 mΩ（VO3 无负载，影响可忽略）；C426327 库存 7 929。面积 13 → ≈ 6。

### 2.5 `TPS65400` SW1 / SW2（L0201 / L0202，`IHLP2525CZER6R8M01` 6.8 µH）— 保持

默认限流 6 A × 1.25 = **7.5 A**。现货 6.8 µH 中 I<sub>sat</sub> ≥ 7.5 A 的最小件是 7.1 × 6.6（`SMMS0650`，7.3 A 仍不够），不比 IHLP2525 小；4 × 4 × 3 件最高 6.5 A。若只按手册 p57"I<sub>sat</sub> > 最大负载 + ΔI/2"（2.93 A），4 × 4 件可用，但短路时会进饱和——不推荐。用户库存 ×50 也支持保持。

## 3. 磁珠

- **FB1201（风扇 5V，`BLM31KN121` 1206）→ `BLM18KG121TN1D`（0603，120 Ω，3 A，30 mΩ）**（A）：风扇约 0.19 A（`current-bom-min-system-map`），上游 `TPS22918` 最大 2 A；板上 FB0501 已用此料（C85831）。面积 11.8 → 3.5。
- **FB0301 / FB0302（9009 1.3 V）保持 1206**：要 ≥ 120 Ω 且 DCR ≤ ~10 mΩ（压降预算 19 mV，`adrv9009-supply-noise`）。0805 / 0603 中 DCR ≤ 6 mΩ 的只有 22–30 Ω（`BLM21SN300`、`BLM18SN220`、`FBMJ1608HS280`），滤波量降为 1/4，不满足功能条件。
- **FB0303（`FBMJ2125HS420` 0805）保持**：ADI 参考件；0603 同系列只有 28 Ω。

## 4. 聚合物钽

### 4.1 C0390 VCCINT（`6TPE220MI`，D 7343）→ **Panasonic `2R5TPE220MLB`**（B 3528）（A）

同 POSCAP TPE 系列，220 µF，ESR **21 mΩ**（原 18 mΩ），2.5 V 额定，0.85 V 时 34 %（≤ 90 % 降额）；C347593 库存 1 536。`MPM3860` COT 内补偿，手册未限输出电容。面积 43.6 → ≈ 17。

### 4.2 C0290 5V_DIG（`10TPB220ML`，D，高 2.8 mm）→ KEMET `T520B227M006ATE025`（B，1.9 mm）（B）

- 220 µF / **6.3 V**、ESR 25 mΩ；C212684 库存 6 312。5 V / 6.3 V = 79 %（KEMET 聚合物 ≤ 10 V 额定建议 ≤ 90 %），无需额外降额，但比原 10 V 件余量小。
- ESR 零点 18 kHz → 29 kHz，**`TPS65400` SW1 补偿须重算**（`passive-cap-policy` §3.2 已注明补偿含此 ESR 零点）。
- **重算结果（落地）**：手册 p23 Table 3 Type II，反推原值用的是 F<sub>C</sub> = f<sub>SW</sub>/10 = 40 kHz、C<sub>O</sub> = 220 µF（只计钽）、R<sub>LOAD</sub> = 5 V / 2.3 A、R<sub>ESR</sub> = 40 mΩ。新件容量不变 → R<sub>C</sub> = 2π·F<sub>C</sub>·V<sub>OUT</sub>·C<sub>O</sub> / (G<sub>m</sub>·G<sub>mps</sub>·V<sub>REF</sub>) = 288 k（保持 **287 k**）、C<sub>C</sub> = R<sub>LOAD</sub>·C<sub>O</sub> / R<sub>C</sub> = 1.67 nF（保持 **1.5 nF**）；C<sub>Roll</sub> = R<sub>ESR</sub>·C<sub>O</sub> / R<sub>C</sub> = 0.025 × 220 µ / 287 k = 19.2 pF → **18 pF**（C0211，原 33 pF），极点 1/(2π·287 k·18 p) = 30.8 kHz 对齐 ESR 零点 28.9 kHz。首板仍按"补偿初值"实测负载阶跃。
- 顺带解决原件 2.8 mm 超过 1210 区 2.7 mm 限高的问题。面积 43.6 → ≈ 17。

## 5. U0213 `ADS7953QDBTRQ1`（TSSOP-38）→ `ADS7953SRHBR`（VQFN-32 5 × 5）（B）

同芯片，16 通道 / 1 MSPS / SPI 不变；C2670383 库存 2 676。代价：失去 AEC-Q100（Q1）标识；引脚号全变，需新符号单元映射，KiCad 自带 `Texas_RHB0032E` 封装须对 TI 推荐焊盘再核。面积 80 → ≈ 35。

## 6. Y0404 PS_REF_CLK（`VCC1-H3D-33M3333000`，7050）→ **YXC `OT201633.3333MJBA4SL`**（2016）（A）

- YSO110TR 系列（板上 Y0601 USB 24 MHz 同系列）：1.8–3.3 V、CMOS、15 pF、±20 ppm、占空 45–55 %、t<sub>r</sub>/t<sub>f</sub> ≤ 4 ns、**相位抖动 ≤ 0.7 ps（12 k–20 MHz）**（原件周期抖动 2.5 ps RMS），1.8 V 时 ≤ 4 mA；脚序 1 OE / 2 GND / 3 OUT / 4 VDD 与 VCC1 相同。C2831372 库存 1 642。
- 同时消掉锁料表里 `VCC1-H3D` 的 BLOCKED（Microchip 0 库存、25 周）。
- 封装：KiCad 自带 `Oscillator_SMD_SiT_PQFN-4Pin_2.0x1.6mm` 须对 YXC 推荐焊盘核；若要省事用 3225 版 `OT322533.3333MJBA4SL`（C2831392，库存 855）直接复用 `pascal:Oscillator_YXC_YSO110TR_3.2x2.5mm`。面积 50 → ≈ 6（2016）/ 15（3225）。
- **落地**：用户选 2016。按 YSO110TR 手册 p2 2016 推荐焊盘（0.9 × 0.8，间隙 0.5 / 0.3）新建 `pascal:Oscillator_YXC_YSO110TR_2.0x1.6mm`，3D 用 `gen_box_step.py` 生成 2.0 × 1.6 × 0.9 长方体；符号改用与 Y0601 相同的 `Oscillator:ASE-xxxMHz`。频差 ±10 ppm（25 °C）+ ±20 ppm 温漂；1.8 V 时 ≤ 4 mA（原 ≤ 15 mA）。

## 7. D0103 / D0104（+ DNP D0116）`SS34` SMA → **Nexperia `PMEG4030ER`**（SOD-123W）（A）

`tps25730` §8.5 只要求 VBUS 对地放肖特基，未给参数。新件 40 V / 3 A、V<sub>F</sub> 0.54 V @ 3 A、I<sub>FSM</sub> 50 A（原件 80 A）；C389355 库存 11 347。KiCad 自带 `Nexperia_CFP3_SOD-123W`。面积 25.6 → ≈ 9（×2，DNP 位同步）。

## 8. T0401 铷钟输入巴伦 `ADT1-1+`（CD542）→ Mini-Circuits `TC1-1T+`（AT224，3.8 × 3.8）（B）

1:1、50 Ω、0.4–500 MHz（10 MHz 在带内），C879831 库存 10 603。需：KiCad 无 AT224 封装须按 Mini-Circuits 焊盘图新建；脚序与 CD542 不同；按新件 10 MHz 插损 / 回损重算 π 衰减后 AD9545 REFA 的 0.35–2.1 Vppd 窗口（`small-parts-lock` §5）。面积 71 → ≈ 25。

## 9. NCV59744 ×4（U0307–U0310，QFN-20 5 × 5）→ TI `TPS7A9401DSCR`（WSON-10 3 × 3）（B）

| 项 | `NCV59744` | `TPS7A94` |
|---|---|---|
| 额定 / 本板最大负载 | 3 A / 0.455 A（3P3V_OCXO 预热） | 1 A |
| 噪声 | 18 × V<sub>OUT</sub> ≈ 59 µV<sub>rms</sub>（3.3 V） | **0.46 µV<sub>rms</sub>** |
| PSRR @ 1 MHz | 50 dB | 51 dB |
| 压差 | 195 mV @ 3 A（需 VBIAS − VOUT ≥ 1.62 V） | 240 mV max @ 1 A，按电流比例 0.455 A 约 110 mV；**无 BIAS 脚** |
| 封装 | 5 × 5 | 3 × 3 |

- 3V6_PRE → 3.3 V 有 300 mV（最坏 ≈ 230 mV）余量，够 0.455 A。可撤 `5V_BIAS` 磁珠与 3 颗 BIAS 1 µF。
- 代价：`NCV59744` 是 10-08 定的方案（用户库存）；TPS7A94 要求 C<sub>OUT</sub> 4.7–1 000 µF、ESR ≤ 20 mΩ、NR/SS 电容，需重画 03 页四路并更新 `ncv59744-eval`、电源树。C5220127 库存 4 425。面积 34.8 → ≈ 14.4（×4），加上撤掉的 BIAS 网络。

## 10. 保持（不缩）的理由

| 器件 | 理由 |
|---|---|
| L0201 / L0202、L0301、L0304 | 见 §2.3 / §2.5 / §2.2 |
| FB0301 / FB0302 / FB0303 | 见 §3 |
| 1210 MLCC：VIN `GRM32ER71H106KA12L` ×23、5 V / 3.6 V `GRM32ER71E226KE15L` ×18、`GRM32ER60J107ME20L` ×8、`GRM32ER61C476KE15L` ×2 | 这些位置按**直流偏压后有效容量**定（`passive-cap-policy` §2；`TPS25730` C<sub>PPHV</sub> 47–100 µF，`TPS6291x` 输入 ≥ 5 µF 有效、输出 40–200 µF 有效）。同额定电压下 1206 / 0805 偏压跌落更大，按典型曲线估算每 mm² 有效容量与 1210 相当，缩封装要加颗数，净面积基本不降。本次 Murata / Samsung / LCSC 偏压曲线页均不可取（JS / 维护），**未用实测曲线核**；若要动，先用 SimSurfing 逐颗算。唯一明确可省的是 `TPS65400` VDDG / VDDA（约 6.1 V）两颗 50 V 1210 → 25 V 1206 / 0805（≈ 10 mm²，低优先） |
| `SMAJ24CA`（D0113） | `SMF24CA`（SOD-123FL）同 V<sub>C</sub> 38.9 V，但 200 W vs 400 W；10-08 浪涌评审按 SMA 定，不降 |
| `SQJQ900E`、`WSL2726`、`LTC4368`、`LM74700` | 用户库存，10-09 确认保留 |
| `CVHD-950X`、`ROM1490X` | 相噪 / 稳定度决定，缩小需重做时钟预算 |
| `TCM1-83X+`、GPPO、Type-C、Nano-Fit、FX23L、M.2、FPC、TF、按键、ZED-F9P、各 BGA / 主芯片 | 功能或机械接口决定 |
| SOT-23 级小件（LDO / 电平转换 / MOSFET / BAT54S） | 单颗约 10–15 mm²，可逐个换 SC-70 / X2SON，收益分散，放到布局卡面积时再做 |

## 11. 改动落地清单（用户确认后）

1. `gen_pascal_lib.py`：新增 / 核对封装（DFE201610、SOD-123W 用官方件、2016 XO、AT224、WSON-10 3 × 3、RHB0032），3D 模型。
2. `pages/p02.py`（L0203 / L0204、C0290）、`p02b.py`（C0390、U0213 ADS7953）、`p03.py`（L0302 / L0303 / L0305、NCV59744 → TPS7A94）、`p04.py`（T0401、Y0404）、`p01.py`（D0103 / D0104 由循环生成）、`p01b.py`（D0116）、`p12.py`（FB1201、L1203）。
3. 重新生成 + `conncheck` / `selftest` / ERC；`sourcing_lock.py add/refresh`、`check3d`。
4. 文档：电源树（NCV59744 / 钽 / 电感型号）、时钟树（Y0404、T0401）、`small-parts-lock` §3、`passive-cap-policy` §3、`ncv59744-eval`、`footprint-audit`。
5. KiCad GUI 从原理图更新 PCB、`pcb_3d.py`。

## 12. 落地记录（10-10 晚）

| 位号 | 原 | 新 | 封装 | LCSC / 库存 |
|---|---|---|---|---|
| L0203 / L0204 | `IHLP2525CZER100M01` | `74438357100` | `Inductor_SMD:L_Wuerth_MAPI-4030`（官方，焊盘 = Würth 推荐 1） | C2651175 / 296 |
| L0302 / L0303 / L0305 | `74438356022` | `DFE322520FD-2R2M=P2` | `pascal:L_Murata_DFE322520F` | C2045365 / 2 268 |
| L0304 | `74438356022` | 不变 | — | — |
| L1203 | `LQH3NPN100MMEL` | `DFE201610E-100M=P2` | `Inductor_SMD:L_Murata_DFE201610P`（官方，焊盘 = Murata 推荐） | C426327 / 7 929 |
| FB1201 | `BLM31KN121SN1L` | `BLM18KG121TN1D` | `pascal:L_Murata_BLM18KG_0603` | C85831（与 FB0501 同行） |
| D0103 / D0104（+ D0116 DNP） | `SS34` | `PMEG4030ER,115` | `Diode_SMD:Nexperia_CFP3_SOD-123W` | C389355 / 11 347 |
| C0390（+ C0392 DNP） | `6TPE220MI` | `2R5TPE220MLB`（值 220uF/2.5V） | `CP_EIA-3528-21_Kemet-B` | C347593 / 1 536 |
| C0290 | `10TPB220ML` | `T520B227M006ATE025`（值 220uF/6.3V） | `CP_EIA-3528-21_Kemet-B` | C212684 / 6 312 |
| C0211（SW1 C<sub>Roll</sub>） | 33 pF | **18 pF** | 0402 C0G | 并入 `0402CG180J500NT` 行 |
| Y0404 | `VCC1-H3D-33M3333000` | `OT201633.3333MJBA4SL` | **新建** `pascal:Oscillator_YXC_YSO110TR_2.0x1.6mm` | C2831372 / 1 642 |

- 生成器：`p01.py`、`p01b.py`、`p02.py`（`channel()` 加 `Lfp`）、`p02b.py`、`p03.py`（`buck62913()` 加 `Lfp`，默认 DFE322520F，L0304 显式 4020）、`p04.py`、`p12.py`；库：`gen_pascal_lib.py`（2016 XO）、`gen_box_step.py`（2016 外框）；`sourcing_lock.py` `TANTALUM` 值→型号表。
- 复核：selftest 242 网 0 问题；conncheck 无新增；ERC 0 错误 / 4 基线警告；锁料表 216 行，PASS 208 / BLOCKED 7（原 8，Y0404 解除）/ USER_REVIEW 1；10 板合计 USD 32 384.56（+8.2）。
- 未做：PCB 尚未从原理图更新（新封装未上板，`check3d` 只覆盖板上现有封装）；KEMET T520 手册服务器断连未入库（参数取自 LCSC 记录：220 µF / 6.3 V / 25 mΩ @ 100 kHz / B 3528-21）；Panasonic `2R5TPE220MLB` 型号页未单独下载。
