# 电源与小器件选型锁定（2026-10-07）

> **状态：已锁（10-07）**，`PS_POR_B` 监控器除外（用户：留空后续讨论）。本页闭合 [`unlocked-items-audit-2026-10-07.md`](unlocked-items-audit-2026-10-07.md) §2 的全部小器件。库存为 2026-10-07 嘉立创元件库 API 实查；"C 号"为嘉立创 / LCSC 编号。连接器另见 [`connectors-fpc-b2b-fan-2026-10-07.md`](connectors-fpc-b2b-fan-2026-10-07.md)，时序见 [`power-sequence-2026-10-07.md`](power-sequence-2026-10-07.md)。
>
> **10-10 缩小选型（用户确认 A 档全做 + C0290）**：L0203 / L0204 → `74438357100`；L0302 / L0303 / L0305 → `DFE322520FD-2R2M=P2`；L1203 → `DFE201610E-100M=P2`；FB1201 → `BLM18KG121TN1D`；D0103 / D0104 / D0116 → `PMEG4030ER`；C0390 / C0392 → `2R5TPE220MLB`、C0290 → `T520B227M006ATE025`（钽见 [`passive-cap-policy`](passive-cap-policy-2026-10-07.md) §3）；Y0404 → `OT201633.3333MJBA4SL`。依据见 [`compact-parts-eval-2026-10-10.md`](compact-parts-eval-2026-10-10.md)，下文相关行已改。

## 0. 汇总

| 页 | 功能 | 料号 | C 号 / 库存 | 数量 |
|---|---|---|---|---|
| 01 | 汇流后 OVP / UVLO / OCP + 总电流 | **取消分立比较器与分流放大器**，用已锁 `TPS259474LRPWR` 的 OVLO / EN-UVLO / ILM | — | 0 |
| 02 | `VCC_PSPLL` 1.2 V LDO | TI **`TPS72012QDRVRQ1`** | C3751795 / 221 | 1 |
| 11 | ZED-F9P 3.0 V LDO | TI **`LP5907MFX-3.0/NOPB`** | C475492 / 28 856 | 1 |
| 12 | RTC 3.0 V LDO | TI **`TPS70930QDBVRQ1`**（与已锁 `TPS70933` 同族同封装） | C2864240 / 2 501 | 1 |
| 12 | RTC I²C 1.8 ↔ 3.0 V | TI **`PCA9306DCUR`** | C33196 / 11 915 | 1 |
| 11 / 12 / 13 | F9P UART ×2 向、`SK6805` 数据 3.3 → 5 V、M.2 `PERST#` 1.8 → 3.3 V（10-08 加） | TI **`SN74LVC1T45DBVR`** | C7843 / 377 744 | **4** |
| 11 | TIMEPULSE / TIMEPULSE2 缓冲（Ioff） | TI **`SN74LVC2G17DCKR`** | C50714 / 38 073 | 1 |
| 11 / 12 | 1.8 V 驱动的开漏 N-MOS（F9P `RESET_N` / `SAFEBOOT_N`、风扇 PWM、`SGM3833` Q2） | Vishay **`Si2302CDS-T1-GE3`**，VGS(th) **0.40–0.85 V** | C10488 / 84 963 | **4** |
| 12 | `SGM3833` Q1（P-MOS 开关） | Vishay **`SI2301CDS-T1-GE3`** | C10487 / 185 302（基础库） | 1 |
| 11 | GNSS 天线馈电限流 + 短路标志 | TI **`TPS2552DBVR-1`**（EN 低有效、锁存） | C140331 / 2 436 | 1 |
| 04 | `9FGV0241` 25 MHz 晶体 | JGHC **`S3225000081040`**（3225，8 pF，40 Ω，±10 ppm，−40~85 °C） | C479202 / 2 697 | 1 |
| 04 | `USB3320` 参考时钟 | YXC **`OT322524MJBA4SL`** 24 MHz 有源（1.8–3.3 V CMOS，3225，±10 ppm） | C717686 / 10 268 | 1 |
| 04 | `AD9545` 订货号 | **`AD9545BCPZ`**（托盘；编带 `-REEL7`） | C653562 / 2 → 走代理 | 1 |
| 03 | 9009 1.3 V DIG / ANLG 主磁珠 | Murata **`BLM31KN121SN1L`**（120 Ω，9 mΩ，6 A，1206） | C337884 / 56 012 | 2 |
| 03 | 9009 `VDDA1P3_SER` 磁珠 | Taiyo Yuden **`FBMJ2125HS420-T`**（42 Ω，8 mΩ，4 A，0805） | C92884 / 6 909 | 1 |
| 03 | 9009 `VDDA_3P3` 磁珠 + `5V_BIAS` 磁珠（10-08，3.3 V LDO 的 VBIAS） | Murata **`BLM18KG471SN1D`**（470 Ω，0603） | C413961 / 43 422 | **2**（10-08 由 1 改 2） |
| 03 | 射频 / 时钟 LDO（10-08 换） | onsemi **`NCV59744MNADJTBG`**（3 A，QFN20 5×5），替 `NCV59748` | C603974 / 20 → **库存客供** | 6 |
| 多页 | 按键 + 风扇线 ESD | TI **`TPD1E10B06DPYR`** | C48260 / 299 655 | **5**（电源 / 用户 / 复位键 + `FAN_TACH` / `FAN_PWM`；10-08 由 3 改 5） |
| 01 | Type-C VBUS 对地肖特基（10-08；**10-10 改小**） | ~~MDD `SS34`（SMA，C8678）~~ → Nexperia **`PMEG4030ER,115`**（40 V / 3 A，V<sub>F</sub> 0.54 V @ 3 A，I<sub>FSM</sub> 50 A，SOD-123W） | C389355 / 11 347 | 2（+ D0116 DNP 位同料） |
| 01 | VIN 节点 TVS（10-08） | TI **`TVS2200DRVR`**（与口级同料） | C523793 / 2 992 | 1（口级另 2） |
| 01 | Nano-Fit 入口 TVS（10-08，替 `V15P8HM3` 方案 A） | Littelfuse **`SMAJ24CA`**（双向，V<sub>RWM</sub> 24 V，V<sub>C</sub> 38.9 V，SMA） | C148223 / 10 216 | 1 |
| 01 | Nano-Fit 保护 Q1 G–S 钳位（10-08） | Diodes **`BZT52C15-7-F`**（V<sub>Z</sub> 13.8–15.6 V，SOD-123） | C177014 / 33 098 | 1 |
| 01 | Nano-Fit 保护控制 / 功率（10-08，库存客供） | `LTC4368IMS-2`（工业级，LTGTJ）、`LM74700QDBVRQ1`（M747）、`SQJQ900E`、`WSL2726` 3 mΩ | 客供（10-09 用户确认数量足够） | 各 1 |
| 11 | GNSS 射频口 ESD | Nexperia **`PESD5V0F1BL,315`**（0.4 pF，VRWM 5.5 V） | C45961 / 51 094 | 1 |
| 04 | 铷钟输入钳位（差分两腿各 1） | Nexperia **`BAT54S,215`** | C47546 / 278 191 | **2**（10-08 由 1 改 2） |
| 04 | 铷钟输入 1:1 巴伦（10-08） | Mini-Circuits **`ADT1-1+`**（50 Ω，0.15–400 MHz，CD542）；同封装备选 `ADT1-1WT+`（C6835853 / 1 114，75 Ω） | C2683432 / 129 | 1 |
| 04 | `AD9528` SPI / 控制 1.8 ↔ 3.3 V 转换（10-08，D1） | TI **`SN74AXC4T774RSVR`** | C1849454 / 3 526 | 2 |
| 04 | `AD9528` SDO 合并共享 MISO 的三态缓冲（10-08，D1） | Nexperia **`74LVC1G125GW,125`** | C12519 / 43 930 | 1 |
| 02 | `ADS7953` 外部 2.5 V 基准（10-08） | TI **`REF3425IDBVR`**（±0.05 %，6 ppm/°C，SOT-23-6） | C187836 / 25 608 | 1 |
| 01 / 02b / 11 | UVLO 线与、`TPS72012` BIAS 保持（D0201，10-09）、F9P 备份电芯充电 | Nexperia **`BAT54J,115`** | C130415 / 10 131 | 3 |

电感另见 §3。手册已入库：`docs/datasheet/{TPS72012,LP5907,PCA9306,SN74LVC1T45,SN74LVC2G17,TPS2552,Si2302CDS,SI2301CDS,TPD1E10B06,PESD5V0F1BL,SS34,PMEG4030ER,SMAJ24CA,BZT52C15,LTC4368,LM74700-Q1,SQJQ900E,WSL2726}/`；`TPS70930` 与 `TPS70933` 同一份 TPS709 手册（`docs/datasheet/TPS70933/`）。

---

## 1. 01 页保护链：取消分立比较器

`TPS259474LRPWR`（已锁，VIN → SYS eFuse）本身带三样东西，手册 `docs/datasheet/TPS25947/tps25947.pdf` p9–p10：

| 功能 | 引脚 | 门限 | 本板接法 |
|---|---|---|---|
| OVP | `OVLO` | 上升 1.20 V / 下降 1.09 V | VIN 分压 **2.49 MΩ / 196 kΩ** → 上升 **16.4 V**、恢复 14.9 V（PD 15 V +5 % = 15.75 V 不误动作；`passive-cap-policy` 的 16.5 V 口径） |
| UVLO | `EN/UVLO` | 上升 1.20 V / 下降 1.09 V；< 0.74 V 进最低关断电流 | VIN 分压 **1.00 MΩ / 174 kΩ** → 上升 **8.1 V**、下降 7.4 V；同一节点经 **`BAT54J,115`** 二极管（阳极在节点、阴极接 STM6601 `EN`）做线与：STM6601 `EN` = 0 时节点被钳到 ≈ 0.15 V（< 0.74 V，进 4.4 µA 关断），`EN` = 3.3 V 时二极管反偏、由分压决定 |
| OCP | `ILM` | 665 Ω → I<sub>LIM</sub> ≈ 5.0 A（已定） | 不变 |
| 总电流检测 | `ILM` 电压 = 182 µA/A × I<sub>OUT</sub> × 665 Ω = **0.121 V/A**（增益 ±10 %） | — | `ILM` → 1 kΩ 串阻 → ADS7953 ch15，ADC 侧 1 nF 到地；`ILM` 脚本身**不加电容**。3 A 对应 0.36 V，12 bit / 2.5 V 量程分辨率约 5 mA |

结论：审计 §2 前两行（比较器、分流放大器 + 采样电阻）**取消**；只多 4 颗 0402 电阻 + 1 颗 Nexperia **`BAT54J,115`**（SOD-323F，C130415，10 131）。精度换来的代价：OCP 是 eFuse 的 ±10 %，总电流读数 ±10 %，对"掉电诊断 / 功耗趋势"足够。

`TPS25730D` 范围模式与 strap 复核仍是独立待办（审计 §2，本页未动）。

**10-08 浪涌补充**（[`surge-protection-review-2026-10-08.md`](surge-protection-review-2026-10-08.md)，用户确认）：

- **10-08 再改**：Nano-Fit 支路 `V15P8HM3` 换为 `SMAJ24CA` + `LTC4368-2`（Q1：UV 7.99 V / OV 18.1 V / 13–20 A 断路）+ `LM74700`（Q2 理想二极管）+ `SQJQ900E` 背靠背 + `WSL2726` 3 mΩ，Q1 G–S 并 `BZT52C15-7-F`。**测试口放宽到 ≤ 24 V 直流，可反接到 −20 V（Type-C 20 V 在线）/ −24 V（不在线）**；下一条的"≤ 20 V"作废。见 [`vin-protection-stock-eval-2026-10-08.md`](vin-protection-stock-eval-2026-10-08.md)。
- VIN 节点（~~`V15P8HM3` 阴极侧~~ 保护电路输出侧，紧贴 Nano-Fit）加 `TVS2200DRVR`；VIN MLCC 按 `passive-cap-policy` §2 定为 8 × `GRM32ER71H106KA12L`（每口 PPHV 旁 4，约 56 µF 有效）。~~`EEE-FK1V470P` 铝电解~~ 当日撤（违反不用电解 / 2.7 mm 限高；仿真显示它只多压 0.5–4 V，见 review §6）。`TVS2200` 把 VIN 压在 28 V 以内（`TPS259474L` IN、`TPS25730` PPHV 绝对最大 28 V）。~~**测试口限 ≤ 20 V**：`TVS2200` V<sub>BR</sub> 最低 24.6 V，接 24 V 直流会击穿烧管。~~（10-08 由上一条的 Q1 断路解除）
- C1 / C2 VBUS 各加 `SS34`（阴极 VBUS），手册 `docs/datasheet/SS34/`：V<sub>RRM</sub> 40 V、I<sub>FSM</sub> 80 A、V<sub>F</sub> 0.55 V @ 3 A、I<sub>R</sub> ≤ 0.5 mA @ 40 V / 25 °C。
- 撤每口 `SQJ479EP` + `BZB84-B16`（各 −2）。
- `TPS259474L` OUT 侧按手册 p63 留一颗保护肖特基位（DNP），型号画 01 页时与 `SS34` 同料。**10-09 已画**：01b 页 D0116 `SS34`（DNP）+ OUT 1 µF / 50 V 0805 + IN 100 nF / 50 V 0603。
- **10-10 改小**：D0103 / D0104 / D0116 统一换 Nexperia `PMEG4030ER`（SOD-123W，`docs/datasheet/PMEG4030ER/`）：V<sub>R</sub> 40 V、3 A、V<sub>F</sub> 0.54 V @ 3 A、I<sub>FSM</sub> 50 A（原 80 A）；`TPS25730` §8.5 对该肖特基无参数要求。见 [`compact-parts-eval-2026-10-10.md`](compact-parts-eval-2026-10-10.md) §7。

---

## 2. LDO

### 2.1 `VCC_PSPLL` 1.2 V — `TPS72012QDRVRQ1`

- TE0820（同 ZU4EV SFVC784）实际用 `TPS72012`；本板选 Q1 版（WSON-6 2×2，库存 221）。
- 手册 `docs/datasheet/TPS72012/tps720-q1.pdf` p3 / p5：IN 最大 4.5 V 且 **V<sub>IN</sub> 不得高于 V<sub>BIAS</sub>**；V<sub>BIAS</sub> − V<sub>OUT</sub> ≥ 1.4 V（max）；350 mA 时 IN 压差 ≤ 200 mV。
- 接法：**IN = 1.8V_DIG**（压差 0.6 V ≫ 0.2 V），**BIAS = 5V_DIG**（不是 3.3V_DIG——时序上 1.8 V 先于 3.3 V，用 3.3 V 当 BIAS 会在上电窗口里违反 V<sub>IN</sub> ≤ V<sub>BIAS</sub>；5V_DIG 先于 1.8 V，见时序文档）。EN 接 BIAS。负载 0.069 A（Vivado）/ 预算 0.10 A，额定 350 mA。

### 2.2 ZED-F9P 3.0 V — `LP5907MFX-3.0/NOPB`

- 手册 p5（SOT-23）：250 mA 时压差 ≤ 250 mV，100 mA 时 50 mV typ；6.5 µVrms 级低噪。
- 输入 **3.3V_DIG**（`TPS65400` SW4，±1 %）。负载：原估 ≈ 0.18 A 含天线偏置；10-08 偏置改由 3.3V_DIG 直供（§6.2）后只剩 F9P 本体，压差 ≤ 180 mV，余量约 80 mV；即便进压差，F9P VCC 下限 2.7 V 仍满足。
- 不加磁珠（u-blox 要求低阻供电，已定）。EN 接 IN。

### 2.3 RTC 3.0 V — `TPS70930QDBVRQ1`

- 与已锁常电 LDO `TPS70933DBVR` 同族同封装（SOT-23-5，Iq 1 µA）。TI 原厂 `TPS70930DBVR`（C133981）只有 603 片，取 Q1 版 2 501 片。
- 输入 **3.3V_DIG**（关机由 `ML414H` 经 RV-3028 内部切换供电）；3.0 V 是为了让 RV-3028 涓流充电把 `ML414H` 充到约 3.0 V，不过充。
- I²C：**`PCA9306DCUR`**，VREF1 = 1.8V_DIG、VREF2 = RTC 3.0 V（EN 经 200 kΩ 接 VREF2，按手册典型接法）；两侧各自上拉。

---

## 3. 电感（新电源链）

开关频率与 t<sub>ON(min)</sub> 核算用 V<sub>IN,max</sub> = 15.75 V（PD 15 V + 5 %）。

### 3.1 `TPS65400` — f<sub>SW</sub> 锁 **400 kHz**（R<sub>OSC</sub> = **475 kΩ**）

手册 p7：t<sub>ON_min</sub> **max 150 ns**，f<sub>SW</sub> 精度 ±10 %。SW2 1.1 V：D<sub>min</sub> = 1.1 / 15.75 = 0.070；500 kHz 时 140 ns（违规），**400 kHz 时 175 ns，+10 % 频偏仍 159 ns**。R<sub>OSC</sub> 按手册式 (3) F<sub>SW</sub>(kHz) = 138664 · R<sup>−0.948</sup> → 475 kΩ ≈ 402 kHz。四路共用主时钟，分频比保持默认 1。

| 路 | 输出 / 负载 | 电感 | 纹波 ΔI | 峰值 | 器件额定（I<sub>rms</sub> / I<sub>sat</sub> / DCR） |
|---|---|---|---|---|---|
| SW1 | 5.0 V / 2.3 A（风扇起转） | **Vishay `IHLP2525CZER6R8M01` 6.8 µH**（C506575，2 990；**另有用户库存 ×50**） | 1.25 A | 2.93 A | 4.5 A / 8 A / 54 mΩ |
| SW2 | 1.1 V / 1.2 A | 同上 | 0.38 A | 1.39 A | 同上 |
| SW3 | 1.8 V / 1.14 A | ~~Vishay `IHLP2525CZER100M01`~~ → **Würth `74438357100` 10 µH**（WE-MAPI 4030，4.1 × 4.1 × 3.1 mm，C2651175；**10-10 改小**） | 0.40 A | 1.34 A | 3.05 A / 3.0 A（10 %）· 5.95 A（30 %）/ 110 mΩ max |
| SW4 | 3.3 V / 0.66 A | 同上 | 0.65 A | 0.99 A | 同上 |

限流（PMBus 可选，默认值不改也不会损坏电感，I<sub>sat</sub> ≥ 7 A）：SW1 4 A、SW2 3 A、SW3 / SW4 2 A。**10-10 复核**：PMBus 不接时为出厂默认限流 SW1 / SW2 6 A、SW3 / SW4 3 A（精度 +25 %，手册 p7 / p21），SW3 / SW4 最坏 3.75 A；`74438357100` I<sub>sat</sub>（30 %）5.95 A > 3.75 A，10 % 跌落点 3.0 A 高于工作峰值 1.34 A。SW1 / SW2 仍须 I<sub>sat</sub> ≥ 7.5 A，保留 IHLP2525。见 [`compact-parts-eval-2026-10-10.md`](compact-parts-eval-2026-10-10.md) §2.1 / §2.5。

### 3.2 `TPS62913` ×4 — 2.2 µH：#3（L0304）**Würth `74438356022`**（C5521727；TI 手册 Table 8-4 推荐件，4.1×4.1×2.1 mm，I<sub>sat</sub> 6.2 A / 35 mΩ）；#1 / #2 / #4（L0303 / L0302 / L0305）**10-10 改 Murata `DFE322520FD-2R2M=P2`**（C2045365；同表推荐件，3.2×2.5×2.0 mm，I<sub>sat</sub> 5 A（30 %）/ 46 mΩ）

10-10 改小依据（[`compact-parts-eval-2026-10-10.md`](compact-parts-eval-2026-10-10.md) §2.2）：手册要求 I<sub>sat</sub> ≥ 工作峰值 × 1.2；#2 1.15 A、#1 ≈ 1.5 A、#4 2.4 A（× 1.2 = 2.9 A）均 < 5 A。#3 峰值 3.29 A × 1.2 = 3.95 A，余量不够，保留 4020。

| # | 输出 | f<sub>SW</sub> | 依据（手册 p24–p25） |
|---|---|---|---|
| 1 | 2V1_PRE（≈ 1.0 A；**10-10 改 2V5_PRE**，2.5 V 时 t<sub>ON</sub> 仍 < 70 ns @ 2.2 MHz，保持 1 MHz） | **1 MHz** | 2.2 MHz 时 t<sub>ON</sub> = 2.1 / (15.75 × 0.95) / 2.2 MHz = 64 ns < 70 ns，必须 1 MHz；D<sub>max</sub> = 2.1 / (8.55 × 0.9) = 27 % < 45 %，V<sub>OUT</sub> > 2 V → 手册允许"2.2 µH，降额输出"——负载 1 A ≪ 3 A，取 2.2 µH 与另两颗同料 |
| 2 | 3V6_PRE（≤ 0.86 A） | **2.2 MHz** | t<sub>ON</sub> = 115 ns ≥ 70 ns；2.2 MHz 只许 2.2 µH；低噪优先（时钟 LDO 预轨） |
| 3 | 3V3_SSD（3 A 峰） | **2.2 MHz** | t<sub>ON</sub> = 100 ns；ΔI = 0.58 A，峰值 3.29 A，+20 % = 3.95 A < 6.2 A |
| 4 | 1V65_PRE（≈ 2.1 A，**10-10 新增**，喂 `ADP1763`） | **1 MHz** | 15.75 V 输入时 2.2 MHz 的 t<sub>ON</sub> ≈ 50 ns < 70 ns，必须 1 MHz；1 MHz 时 ΔI ≈ 0.67 A，峰值 2.4 A × 1.2 = 2.9 A < 5 A（`DFE322520FD-2R2M=P2`，10-10） |

### 3.3 `TPS62916` — **1 µH Coilcraft `XGL4020-102MEC`**（C5357696，1 841；手册 Table 7-4 推荐件，I<sub>sat</sub> 8.8 A / 8.2 mΩ）

1 MHz，t<sub>ON</sub> = 1.3 / (15.75 × 0.95) / 1 MHz = 87 ns ≥ 70 ns。ΔI = 1.31 A，I<sub>PEAK</sub> = 3.61 + 0.65 = 4.26 A，+20 % = 5.1 A。用户库存 `IHLP4040DZER1R0M01`（1 µH，10.8×10.2 mm）电气上可用，面积太大，仅作应急。

### 3.4 `SGM3833B` — 按手册 Figure 1

| 位 | 值 | 料号 | 依据 |
|---|---|---|---|
| L1（SW1，ELVDD boost） | 4.7 µH | **Murata `DFE322520FD-4R7M=P2`**（C2045343，1 481；I<sub>sat</sub> 3.4 A / 98 mΩ） | SW1 谷值限流 max 1.4 A |
| L2（SW2，ELVSS 反相） | 4.7 µH | 同上 | SW2 峰值限流 max 2.1 A < 3.4 A |
| L3（SW3，VO3 / AVDD） | 10 µH | ~~Murata `LQH3NPN100MMEL`~~ → **Murata `DFE201610E-100M=P2`**（C426327；2.0 × 1.6 × 1.0 mm，I<sub>sat</sub> 1.0 A / I<sub>temp</sub> 0.65 A / 780 mΩ；**10-10 改小**，`docs/datasheet/DFE201610E/`） | SW3 限流 max 0.5 A；VO3 不用但按 QT18 参考保留 |

---

## 4. 电平转换、缓冲与开关

| 信号 | 器件 | 接法 |
|---|---|---|
| MIO UART TX → F9P `RXD` | `SN74LVC1T45DBVR` #1 | VCCA = 1.8V_DIG，VCCB = F9P 3.0 V，DIR = 高（A→B） |
| F9P `TXD` → MIO UART RX | `SN74LVC1T45DBVR` #2 | VCCA = F9P 3.0 V，VCCB = 1.8V_DIG，DIR = 高 |
| `SK6805` DIN | `SN74LVC1T45DBVR` #3 | VCCA = 3.3 V（HD 44），VCCB = 5V_DIG，DIR = 高；B 侧 33 Ω 串阻；**10-08 加** DIN 100 kΩ 下拉（3.3 V 未起时 B 侧高阻，不悬空） |
| M.2 `PERST#` | `SN74LVC1T45DBVR` #4（10-08 加） | VCCA = 1.8V_DIG（MIO31），VCCB = `3V3_SSD`，DIR = 高；B 侧 10 kΩ 下拉 = 复位态（[`io-interface-audit`](io-interface-audit-2026-10-08.md) §3 #10） |
| TIMEPULSE / TIMEPULSE2 → HD 44 + AD9545 | `SN74LVC2G17DCKR` | VCC = 3.3V_DIG；输入是 F9P 3.0 V CMOS；**Ioff**：3.3 V 未上电时不倒灌 F9P。**10-08 改**：进 `AD9545` 的支路加 1.00 kΩ 串联 + 820 Ω 到地（≈ 1.49 V），接 **REFB（脚 38）**，寄存器设单端 1.8 V CMOS；REFBB（脚 39）悬空（手册 Table 脚功能：单端时不用的互补脚无需连接）。REF 脚绝对最大 2.3 V（[`schematic-readiness-2026-10-08`](schematic-readiness-2026-10-08.md) D2） |
| F9P `RESET_N` / `SAFEBOOT_N` | `Si2302CDS` ×2 | 栅极 MIO（1.8 V）+ 100 kΩ 下拉；漏极直接接模组脚（内部上拉） |
| 风扇 PWM | `Si2302CDS` ×1 | 见连接器文档 §3 |
| `SGM3833` Q2 / Q1 | `Si2302CDS` / `SI2301CDS` | 按 QT18 p10：OL_EN（1.8 V）→ 10 kΩ → Q2 栅；Q1 G–S 100 kΩ |

### 4.1 `AD9528` SPI / 控制电平转换（2026-10-08 锁，闭合缺陷 D1）

`AD9528` 由 `3P3V_CLK1` 供电，SPI / 控制脚 V<sub>IH</sub> 1.76 V（SCLK / SDIO）、输出高 3.11 V，不能直连 HP bank 65（`1.8V_DIG`）。两颗 TI **`SN74AXC4T774RSVR`**（C1849454，UQFN-16 1.8 × 2.6 mm，逐位 DIR，OE 低有效，Ioff，SCES898C）+ 一颗 Nexperia **`74LVC1G125GW,125`**（C12519，SOT-353，三态缓冲，Ioff）。两颗转换器 **VCCA = `1.8V_DIG`、VCCB = `3P3V_CLK1`**；DIR / OE 以 VCCA 为参考（DIR 高 = A → B）。

| 位号 | 通道 | A 侧（1.8 V，bank 65） | B 侧（3.3 V，`AD9528`） | DIR |
|---|---|---|---|---|
| U0410 | 1 | `spi_clk`（与 9009 共享） | SCLK | 高（接 VCCA） |
| U0410 | 2 | `spi_mosi`（共享） | SDIO（4 线模式只作输入） | 高 |
| U0410 | 3 | `spi_csn_ad9528` | CS | 高 |
| U0410 | 4 | `ad9528_reset_b` | RESET | 高 |
| U0411 | 1 | → U0412 A | SDO | 低（接 GND） |
| U0411 | 2 | `ad9528_status0` | STATUS0/SP0 | 低 |
| U0411 | 3 | `ad9528_status1` | STATUS1/SP1 | 低 |
| U0411 | 4 | `ad9528_sysref_req` | SYSREF_REQ | 高 |

- **SDO 合并**：U0411 的 A1 一直在驱动，不能直接挂共享 `spi_miso`。U0412 `74LVC1G125`（VCC = `1.8V_DIG`）A ← U0411 A1，Y → `spi_miso`，**OE̅ 接 `spi_csn_ad9528`**：只有选中 `AD9528` 时才驱动。9009 SPI_DO 在 CS 高时高阻（UG-1295 p30），`AD9528` SDO 同样（手册 p36），与 ADI 样板 `NC7WV125` 合并读回同构。`spi_miso` 加 10 kΩ 下拉（UG-1295 建议，两片都未选时电平确定）；U0411 B1 加 100 kΩ 下拉（转换器输入不得悬空，手册 Function Table 注 2）。
- **OE̅**：两颗转换器 OE̅ 直接接 GND。上电期间：`1.8V_DIG` 先于 `3P3V_CLK1`，任一侧 V<sub>CC</sub> = 0 时 I/O 高阻（Ioff），不倒灌；FPGA 未配置时 bank 65 脚由下列 A 侧电阻定态。
- **上下拉**（沿用逐球表注释，落到 A 侧，对 1.8V_DIG / GND）：`spi_csn_ad9528` 10 kΩ 上拉；`ad9528_reset_b` 10 kΩ 下拉（PL 起来前保持复位）；`ad9528_sysref_req` 10 kΩ 下拉。B 侧 CS 另加 100 kΩ 上拉到 `3P3V_CLK1`、RESET 100 kΩ 下拉，覆盖 `1.8V_DIG` 掉电而 `3P3V_CLK1` 仍在的窗口。
- **SP0 / SP1 strap**：两脚都为低 = SPI 模式（手册 Table 24），芯片内部各 30 kΩ 下拉。U0411 这两路 DIR = 低，B 口是输入（漏电 ≤ 8 µA），不干扰 strap；B 侧另加 **10 kΩ 下拉**确保 SPI 模式。A 侧不加电阻。
- **时序**：AXC 1.8 ↔ 3.3 V 传播延时为个位 ns，SDO 读回路径（SCLK A→B + `AD9528` 输出 + SDO B→A + 缓冲）约 15–20 ns，`AD9528` 读操作 SPI 时钟限 **≤ 20 MHz**（写可到手册 50 MHz 上限）。
- 符号：转换器自建 `pascal:SN74AXC4T774RSVR`（Table 4-1 RSV 列），封装 `pascal:TI_RSV0016A_UQFN-16_1.8x2.6mm_P0.4mm`（10-08 按 p41 焊盘替换官方 `UQFN-16_1.8x2.6mm_P0.4mm`）；缓冲用官方 `74xGxx:74LVC1G125`（脚 1 OE̅ / 2 A / 3 GND / 4 Y / 5 VCC 与 Nexperia Table 3 一致），封装 `pascal:Nexperia_SOT353-1_TSSOP-5_SC-88A`（10-08 按 Nexperia SOT353-1 p3 焊盘替换官方 `SOT-353_SC-70-5`）。手册：`docs/datasheet/SN74AXC4T774/`、`docs/datasheet/74LVC1G125/`。

`SN74LVC1T45` 任一侧 V<sub>CC</sub> = 0 时输出全高阻，F9P 备份模式下 UART 脚满足"浮空或高阻"。`BSS138` 不再使用：1.8 V 栅驱时 VGS(th) max 1.5 V 不够，全板统一 `Si2302CDS`。

---

## 5. 时钟小件

- **`9FGV0241` 晶体 `S3225000081040`**：手册 p11 推荐 25 MHz、ESR ≤ 50 Ω、C<sub>L</sub> ≤ 8 pF、C<sub>0</sub> ≤ 7 pF、±20 ppm、驱动 ≤ 0.3 mW。本件 40 Ω / 8 pF / ±10 ppm / −40~85 °C。外部负载电容按 0402 DNP 预留，首板测频偏后定。
- **`USB3320` 改有源晶振**：手册 Table 4-11 要求晶体 ESR ≤ 30 Ω、驱动 ≥ 0.5 mW，3225 档 24 MHz 晶体普遍达不到。§5.4.2 允许 REFCLK 直接吃 0–VDD18 方波 → `OT322524MJBA4SL` 由 1.8V_DIG 供电，输出 22 Ω 串阻进 `REFCLK`，`XO` 悬空，`REFSEL[2:0]` 按 24 MHz 档拉。
- **OCXO → AD9545 `XOA` 衰减（实贴）**：`AD9545` Table 5：XOA 内部偏置 0.75 V、输入阻抗 5 kΩ，**任一脚瞬时 ≤ 1.2 V**，推荐 800 mV p-p。OCXO CMOS 输出 → **1.50 kΩ 串联 → 560 Ω 到地** → 0.1 µF → XOA；XOB 0.1 µF 到地。下臂 560 Ω ∥ 5 kΩ = 504 Ω → 3.3 × 504 / 2004 = **0.83 V p-p**，摆幅 0.34–1.16 V。OCXO 负载约 2 kΩ（手册只限容性 ≤ 50 pF）。戴维南源阻 377 Ω × ≈ 5 pF ≈ 1.9 ns，38.88 MHz 下边沿约 200 V/µs ≫ 31 V/µs。
- **铷钟 10 MHz 输入（10-08 改为差分 + 巴伦，用户定）**：原单端交流耦合方案超 `AD9545` 工作范围（[`schematic-readiness-2026-10-08`](schematic-readiness-2026-10-08.md) D3），改为差分交流耦合进 **REFA / REFAA（脚 47 / 46）**。
  - 链路：SSMP → 3 dB π 衰减（**294 Ω 并 / 17.4 Ω 串 / 294 Ω 并**，50 Ω 系统）→ **`ADT1-1+`** 初级（脚 3 带点 = 信号，脚 1 = GND）→ 次级（脚 4 带点 / 脚 6）→ 次级两端跨接 **49.9 Ω** 差分端接 → 每腿 **0.1 µF** 隔直 → **100 Ω** 串联 → 每腿一颗 **`BAT54S`** 钳到 1.8 V（`AD9545` VDD）/ GND → REFA / REFAA。脚 2、5 悬空。
  - 电平（`AD9545` Rev. C Table 6 差分交流耦合 350–2100 mV p-p，16 kΩ 输入，压摆率 > 4.1 V/µs）：0 dBm → 0.63 V p-p → 衰减后 0.45 V p-p → 巴伦插损约 0.3 dB（手册 10 MHz 典型）→ 引脚约 **0.43 V p-p**；+13 dBm → 约 **1.94 V p-p**。窗口两端各留约 0.9 dB / 0.7 dB。0 dBm 时 10 MHz 正弦压摆率 π·f·V<sub>pp</sub> ≈ 13.5 V/µs > 4.1 V/µs。
  - 单脚摆幅 = 差分 V<sub>pp</sub> / 4：+13 dBm 时每脚 ±0.49 V，叠在内部偏置上不触钳位；手册：交流耦合时可接受单端摆幅到 VDD 的差分信号。
  - +20 dBm 误插：π 衰减三颗约 17 / 24 / 9 mW，49.9 Ω 端接约 **50 mW → 用 0603**，其余 0402；`ADT1-1+` 额定 0.25 W；每脚 ±1.1 V，`BAT54S` 把负半周钳在约 −0.3 V，正向留在 2.3 V 绝对最大之内。
  - 巴伦选型：`ADT1-1+`（50 Ω，0.15–400 MHz，10 MHz 回损约 25 dB，DC 30 mA）。嘉立创现货只有 129，样机够用、量产需备货；同封装 CD542 备选 `ADT1-1WT+` 是 75 Ω 件、次级带点在脚 6 且脚 2 为中心抽头，换料时次级两脚对调、π 衰减改 75 Ω 值。KiCad 官方符号 `Transformer:ADT1-1` + 封装 `RF_Mini-Circuits:Mini-Circuits_CD542_H2.84mm` 已对手册焊盘图核过（2.54 mm 间距，7.62 mm 跨距）。手册：`docs/datasheet/ADT1-1/`、`docs/datasheet/ADT1-1WT/`。
- **`AD9545BCPZ`**：嘉立创仅 2 片，样机走 Digi-Key / Mouser 或客供。

---

## 6. 磁珠、ESD 与 GNSS

### 6.1 9009 七个 1.3 V 子域（按 ADI `ADRV9009-W/PCBZ` Rev B BOM + IPC-356 网表还原）

| 节点 | 样板 | 本板 | 说明 |
|---|---|---|---|
| 1P3_RF → `VDD1P3_DIG` | E902 `BLM18KG471SN1D`（470 Ω，130 mΩ） | **`BLM31KN121SN1L`** | 本板 DIG 最坏 1.54 A：样板件压降 0.2 V，超出 9009 允许范围 |
| ~~1P3_RF~~ **1V65_PRE → `ADP1763` VIN**（10-10） | E901 `BLM18KG121TN1D`（120 Ω，30 mΩ） | **`BLM31KN121SN1L`**（FB0302） | 2.07 A 时 19 mV（样板件 62 mV）；10-10 起磁珠移到 LDO 前，`VDDA1P3_ANLG` 由 `ADP1763` 直出 |
| ANLG → RF / CLOCK / AUX 的 `SYNTH` 与 `VCO_LDO`（6 网） | 样板直连 ANLG 平面，各脚单独走线 | **0402 0 Ω ×6**（10-10） | UG-1295 p115 / DS Fig. 437：合成器 / VCO 与 ANLG 隔离；0 Ω 位将来可换 0.1–1 Ω 或磁珠 |
| ANLG → `BB` / `RX_TX` / `DES` | 0 Ω（R601 / R606 / R611） | 0402 0 Ω | |
| ANLG → `SER` | E611 `FBMJ2125HS420-T` | **同** | |
| ANLG → `RX_RF` | 0 Ω + DNP 电感位（L612，0201） | 0402 0 Ω + 0402 DNP 0.1 Ω 测流位 | **10-09**：原理图（03 页）与 RF_LO 同做法，DNP 位用 0.1 Ω 1 % 测流；需要滤波时 PCB 同焊盘改焊 0402 电感 |
| ANLG → `RF_LO` | 0.1 Ω（R613，量电流用） | 0402 0 Ω，旁边留 0.1 Ω 位（DNP） | 首板要量 RF_LO 电流时换 0.1 Ω |
| 3P3V_CLK1 → `VDDA_3P3` | E903 470 Ω | **`BLM18KG471SN1D`**（10 mA） | |
| 1.8V_BB → `VDD_INTERFACE` | 样板独立 buck 通道 | **`BLM18KG471SN1D`**（FB0305，10-10） | 原与 `VDDA1P8_BB` 同网，现经磁珠分开 |

> **10-10**：模拟 1.3 V 电压预算改由 `ADP1763`（固定 1.3 V，±1.5 %，1.281–1.320 V）决定，不再受 `TPS62916` 与磁珠压降影响；下段数字 DIG 预算不变。

电压预算：9009 手册 Table 2，VDDA1P3 / VDDD1P3_DIG = **1.267–1.33 V**。`TPS62916` 设 **1.310 V**（10-10 晚由 1.315 V 改：反馈 1.37 k / 2.15 k E96，原 3.21 k 为 E192 无料；±1 % → 1.297–1.323 V），最坏 DIG 磁珠压降 14 mV + 走线约 5 mV → 1.278 V，仍在范围内，上沿余 7 mV。去耦按样板配方、一律 0402（`passive-cap-policy`）。

### 6.2 GNSS 天线馈电

**10-08 改**（[`io-interface-audit`](io-interface-audit-2026-10-08.md) §3 #11）：**3.3V_DIG → `TPS2552DBVR-1` → 偏置电感 → RF_IN**，F9P `VCC_RF` 悬空。原方案从 `VCC_RF` 取电，但它**运行最大 50 mA**（ZED-F9P Table 15；300 mA 是 Table 14 绝对最大），而限流点 110–150 mA，短路时先超 `VCC_RF` 规格。

- R<sub>ILIM</sub> = **210 kΩ** → 限流 110–150 mA（手册 p7 表）。
- `EN`（低有效）← F9P `ANT_OFF`（高 = 关天线），**100 kΩ 上拉到 F9P 3.0 V**：F9P 未配置 / 备份模式时天线默认关。
- `FAULT`（开漏）→ F9P `ANT_SHORT_N`，10 kΩ 上拉到 F9P 3.0 V。`-1` 版锁存，由 F9P 天线监控自动翻转 `ANT_OFF` 重试。PL 侧 `gnss_ant_*` 三脚释放。
- `ANT_DETECT`（开路检测）首版不做，10 kΩ 上拉到 F9P 3.0 V（视为在位）。
- 天线偏置 3.3 V（常见 3.0–5 V 有源天线可用）。**10-08 核实**（`tps2552-tps2553.pdf` §7.3）：EN 为固定门限 V<sub>IH</sub> ≥ 1.1 V、V<sub>IL</sub> ≤ 0.66 V，与 IN 无关，绝对最大 7 V（§7.1）→ F9P 3.0 V 驱动余量充足；R<sub>ILIM</sub> 210 kΩ 在推荐 15–232 kΩ 内。
- ESD：**`PESD5V0F1BL,315`**（0.4 pF，1.6 GHz 下约 −j250 Ω）贴射频座。
- 审计里的"GNSS 前端 SAW 预留位"改为 **0402 π 型预留（串 0 Ω + 两并 DNP）**：`ZED-F9P-15B` 模组内已有 SAW + LNA，L1/L5 双频段 SAW 无现成单颗件，需要时用 π 位做带外陷波。

### 6.3 F9P 备份电芯

再用一颗 **Seiko `ML414H IV01E`**（与 RTC 电芯同料，已有封装 / 手册）。F9P 硬件备份电流约 45 µA（`handheld` §4.16）→ 1 mAh 约 22 h 热启动保持，满足"当天热启动"；要更久就换 `MS920SE`（11 mAh，Φ9.5 mm），焊盘不兼容，布局前定。充电：F9P 3.0 V → `BAT54J,115` → 1 kΩ → `V_BCKP`，`ML414H` 充到约 2.7 V（**10-08 更正**：手册 p4 充电区为 2.7–3.1 V，原写 2.8–3.3 V 有误；2.7 V 在区间下沿，容量略降，换来不过充）。V_BCKP 脚就近 **4.7 µF**（`handheld` §4.16 要求 ≥ 2 µF）。嘉立创不备电芯，**客供**。

### 6.4 ESD

| 口 | 料号 | 说明 |
|---|---|---|
| 电源 / 用户 / 复位键 | `TPD1E10B06DPYR` ×3 | 3 颗 `SKRTLAE010`（10-06 用户确认），每键一颗贴键脚 |
| TF | **不另加** | `NXS0506GU` 卡侧已带 IEC 61000-4-2 4 级 ESD（`sd-levelshift-gbe-2026-10-06.md`） |
| GNSS 射频座 | `PESD5V0F1BL,315` | §6.2 |
| 9009 主射频 SSMP ×8 | **不加** | `port-tvs` §6：6 GHz 下 pF 级电容不可接受 |
| 铷钟输入 | `BAT54S` 钳位 | §5 |
| 风扇 PicoBlade 座 `FAN_TACH` / `FAN_PWM`（10-08） | `TPD1E10B06DPYR` ×2 | 外引线（`handheld` §728），贴座子；`FAN_5V` 由 `TPS22918` 输出 10 µF 托住，不另加 |

---

## 7. 门禁

| 项 | 状态 |
|---|---|
| §2 小器件 MPN | **PASS**（`PS_POR_B` 监控器除外，用户留空） |
| 手册入库 | PASS（§0 列出的目录） |
| 嘉立创库存 | PASS，例外：`AD9545BCPZ`（2 片）、`TPS72012QDRVRQ1`（221 片够样机）、`ML414H`（客供） |
| `sourcing-lock.csv` | 仍不存在；本表是其输入 |
| 首板实测项 | 9FGV0241 晶体负载电容、9009 1.3 V 各子域压降、RF_LO 电流、`ILM` 读数标定 |
