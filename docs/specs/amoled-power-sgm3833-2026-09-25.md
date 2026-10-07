# AMOLED 电源：`SGM3833` 参考电路与本板改法（2026-09-25）

> **状态：已锁（2026-09-25，用户裁定）**。**`SGM3833B`** 贴主板，面板 `HD191001C33` **33P FPC 直连主板**，屏接口 **QSPI（IM[1:0] = 10）**；电路按 `QT18-1D91B-20P（模组规格书）.pdf` p.10 应用电路改。剩余待办见 §5。

证据：

| 文件 | 用途 |
|---|---|
| `docs/datasheet/SGM3833/SGM3833A-B.pdf`（SG Micro Rev. A，2019-12） | 引脚、极限值、输出范围 |
| `docs/datasheet/amoled/RM67162_EDO1.91(E1918AM3A)_240X536_mipi/QT18-1D91B-20P（模组规格书）.pdf` | p.5–6 20P 引脚；p.10 转接板应用电路（图片，本页已转录） |
| 同目录 `HD191001C33.pdf` | 面板 33P FPC 引脚、ELVDD / ELVSS 电气值、IM[1:0] 接口表 |
| 同目录 `QT17-1D9B-0800010 Gerber file/` | 转接板 Gerber，可取 33P FPC 座封装 |

---

## 1. `SGM3833` 要点 `[SPEC]`

| 项 | 值 |
|---|---|
| 封装 | TQFN-3×3-16L，θJA 45 °C/W |
| VIN（PVIN / AVIN） | **2.9–4.5 V**；PVIN、AVIN、CTRL、FD、EN_VO3、CT、SW1、VO1、FBS 绝对最大 6 V |
| VO1（ELVDD，boost） | 4.6–5.0 V，默认 4.6 V，400 mA |
| VO2（ELVSS，反相 buck-boost） | **A：−4.8 … −0.8 V**；**B：−5.4 … −1.4 V**；默认 −4.0 V，SWIRE 调 |
| VO3（AVDD，boost） | 5.8–7.9 V / 100 mA，本屏不用 |
| CTRL | VO1/VO2 使能 + SWIRE 单线编程；VH 1.2 V / VL 0.4 V，内部下拉 ≈ 550 kΩ |
| FD | 高 = 关断时放电输出 |
| CT | VO2 过渡时间控制 |
| 生命周期 | **SGM3833AYTQ16G/TR、SGM3833BYTQ16G/TR 官网均标「Not Recommended for New Design」**，官方替代 `SGM3851A`（Active，引脚兼容性未核） |

引脚：1 SW1 · 2 PGND1 · 3 VO1 · 4 FBS · 5 FD · 6 CT · 7 AGND · 8 EN_VO3 · 9 CTRL · 10 VO2 · 11 SW2 · 12 PVIN · 13 VO3 · 14 PGND2 · 15 SW3 · 16 AVIN。

面板要求（`HD191001C33` §6）：ELVDD 4.6 V；**ELVSS 典型 −4.9 V（−5.2 … −2.0 V）**。A 版下限 −4.8 V 达不到典型值，**必须用 B 版（已定）**。

---

## 2. 参考电路（QT18 p.10 转录）

| 位号 | 值 | 连接 |
|---|---|---|
| Q1 | `SI2301` 类 P-MOS（图上写 IS2301） | S = 3.3 V（P1-2 VDD）；D = 开关后电源节点；G 经 R5 上拉到 S |
| R5 | 100 kΩ（图注备选 1 kΩ） | Q1 G–S |
| Q2 | `SI2302` N-MOS | D → Q1 栅；S → GND；G 经 R3 接 **OL_EN** |
| R3 | 10 kΩ | OL_EN → Q2 栅 |
| C5 | 10 µF | 3.3 V 输入对地 |
| C2 | 10 µF | 开关后节点对地 |
| L2 | 4.7 µH | 开关后节点 → SW1（ELVDD boost 电感） |
| L3 | 10 µH | 开关后节点 → SW3（VO3 boost 电感，VO3 不用仍保留） |
| C1 | 10 µF（图注 22 µF） | VO3 对地 |
| U1 PVIN / AVIN | — | 接 3.3 V |
| U1 VO1 / FBS | — | 并接 → **ELVDD**；C3 10 µF 对地 |
| L1 | 4.7 µH | SW2 电感（ELVSS 反相级） |
| C4 | 10 µF | **ELVSS** 输出对地 |
| CTRL | — | 接 **SWIRE**；R12 10 kΩ 上拉 3.3 V，R4 下拉 NC |
| FD | — | R11 10 kΩ 上拉 3.3 V（放电使能），R10 下拉 NC |
| CT、AGND | — | 接 GND |
| EN_VO3 | — | R2 10 kΩ 到 GND（VO3 关），R1 上拉 NC |
| 面板 IM0 / IM1 | — | R7 / R9 10 kΩ 到 GND，R6 / R8 上拉 NC → **IM = 00，3 线 SPI**（模组默认接口） |
| 面板 IOVCC、VDD | — | 都接 3.3 V |

工作过程：面板驱动 IC 拉高 **OL_EN**，Q2 导通，Q1 导通，3.3 V 送到三个电感；驱动 IC 通过 **SWIRE** 脉冲给 CTRL 编程 ELVSS。Q1 的作用是关屏时彻底切断 boost 电感到 ELVDD 的体二极管通路。

---

## 3. 本板改法

| 项 | 参考板 | 本板 | 理由 |
|---|---|---|---|
| 输入 | 3.3 V | **`3.3V_DIG`（`TPS65400` SW4）**，经 Q1 | `SGM3833` VIN ≤ 4.5 V，**不能挂 5V_DIG**；SW4 由 0.41 A 升到 0.66 A（33 %），见 [`power-budget-2026-09-25.md`](power-budget-2026-09-25.md) §3.4 |
| IOVCC | 3.3 V | **1.8V_DIG** | 与 MPSoC 1.8 V bank 直连，不加电平转换；面板 IOVCC 允许 1.65–3.3 V |
| R12（SWIRE 上拉） | 10 kΩ → 3.3 V | **改接 1.8 V，或 DNP** | SWIRE 是面板驱动 IC 在 IOVCC 域的输出，上拉到 3.3 V 会反灌 1.8 V IO；CTRL 的 VH 1.2 V，1.8 V 驱动够用 |
| OL_EN 驱动 Q2 | 3.3 V 电平 | 1.8 V 电平 | Q2 只需把 Q1 栅拉低到抵过 100 kΩ 上拉（几十 µA），`SI2302` 在 1.8 V 下足够；选 Q2 时核 VGS(th) max ≤ 1.2 V |
| FD 上拉 | 3.3 V | 3.3 V 保留 | FD 不接面板，3.3 V 在极限内 |
| VO3 | 关 | 关；L3 / C1 按参考保留焊盘 | 不改手册推荐拓扑，DNP 与否待首版验证 |
| SWIRE / OL_EN 到 MPSoC | 转接板 P1-3/P1-4 引出 | 各留 **0 Ω（DNP）到 MPSoC GPIO** | 驱动 IC 异常时可由主机接管上电 |
| IM0 / IM1 | 00（3 线 SPI） | **IM1 = 1、IM0 = 0（QSPI）**：IM1 10 kΩ 上拉到 **IOVCC 1.8 V**，IM0 10 kΩ 到 GND；**四颗电阻位全留**，可回退 SPI | IM 是面板输入，上拉到 IOVCC 而不是 3.3 V |

布局：`SGM3833` 与三颗电感放在屏 FPC 座旁，远离 9009 / AD9528 与射频腔；SW1 / SW2 / SW3 节点铜皮最小；**ELVSS 负压走线不与 1.8 V 信号平行长走**；PGND1 / PGND2 就近多孔到主地。

---

## 4. 功耗

面板 ≈ 0.5 W `[估]`（350 nit）；`SGM3833` 效率取 0.8，得输入 ≈ 0.63 W，即 **3.3 V 下约 0.19 A，预算取 0.25 A**。已并入 `power-budget-2026-09-25.md` §3.4。

---

## 5. 裁定与剩余待办

已定（2026-09-25，用户）：

| 项 | 结论 | 依据 |
|---|---|---|
| 后缀 | **`SGM3833BYTQ16G/TR`**，sourcing-lock 时锁货（NRND，替代料 `SGM3851A` 作二供评估） | 面板 ELVSS 典型 −4.9 V 超出 A 版 −4.8 V 下限 |
| 屏接口 | **QSPI**，原「MIPI DSI 1 lane」作废 | `HD191001C33` 33P FPC 与 `QT18` 规格书都只给 3 线 SPI / 4 线 SPI / QSPI / i8080（IM[1:0] = 00 / 01 / 10 / 11），FPC 无 MIPI 差分对；MIPI 只见于 AUO 裸玻璃初始化例程 `…_mipi-1L.TXT` |
| 接法 | **面板 33P FPC 直连主板**，本页电路做进主板（相当于把 QT17 转接板合入） | — |

剩余：

1. ~~33P FPC 座间距与型号~~ ✅ 10-07：Hirose **`FH26W-33S-0.3SHW(60)`**（C424654），见 [`connectors-fpc-b2b-fan-2026-10-07.md`](connectors-fpc-b2b-fan-2026-10-07.md) §1；接触面 / 翻盖方向画 PCB 时对照 `QT17` Gerber。
2. QSPI 模式下 4 根数据线对应哪几个 FPC 脚，以及 RM67162 QSPI 最高 SCL（60 Hz 全屏需 ≥ 31 MHz）：查 `RM67162.pdf`。
3. ~~Q1 / Q2 具体 MPN~~ ✅ 10-07：Q1 **`SI2301CDS-T1-GE3`**，Q2 **`Si2302CDS-T1-GE3`**（VGS(th) 0.40–0.85 V）。
4. ~~三颗电感~~ ✅ 10-07：L1 / L2 **`DFE322520FD-4R7M=P2`**，L3 **`LQH3NPN100MMEL`**，见 [`small-parts-lock-2026-10-07.md`](small-parts-lock-2026-10-07.md)。
