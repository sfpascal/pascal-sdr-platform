# MPSoC 核电改定：撤 `LP87524-Q1`，照 TE0820 分轨（2026-10-01）

> **状态：已锁（用户 2026-10-01 选定）。** `VCCINT` = **`MPM3860GQW-Z`**；`VCC_PSINTFP`(+`_DDR`) / `VCC_PSINTLP` / `VCCINT_IO`+`VCCBRAM` 各一颗 **`TPS82085SILR`**。`TPS82085` 总数 4 → **7**。`LP87524-Q1` 从 BOM 删除。

## 1. 为什么撤 `LP87524-Q1`

`LP8752x-Q1` 的输出电压、使能来源、启动延时都由 **OTP** 决定，订货号即 OTP 版本（`lp87524-q1.pdf`「orderable code and default register bit values are defined in part-number specific TRMs」；`LP8752x-Q1 Configuration Guide`「Phase configuration is not I²C configurable」）。四路单相（`LP87524x`）全部订货变体：

| 订货号 | BUCK0 / 1 / 2 / 3 默认 | 用途 | TRM |
|---|---|---|---|
| `LP87524B-Q1` | 3.3 / 1.2 / 1.8 / 2.3 V | TI AWR/IWR 雷达 | SNVU663A |
| `LP87524J-Q1` | 3.3 / 1.2 / 1.0 / 1.8 V | 同上 | SNVU663A |
| `LP87524P-Q1` | 1.0 / 1.2 / 1.0 / 1.8 V | 同上 | SNVU663A |
| `LP875241J-Q1` | 1.8 / 3.3 / 1.1 / 0.6 V | — | SNVU798 |
| `LP875241S-Q1` | **0.9 / 0.9 / 0.9 / 1.0 V**，全部零延时同时起 | — | SNVU912 |
| `LP875241U-Q1` | 1.8 / 1.1（关）/ 1.1 / 1.1（关）V | — | SNVU913 |
| `LP87524T-Q1` | 0.9 / 3.36 / 1.5 / 1.8 V | — | SNVU606A |
| `LP875241M-Q1` | 订货表有，**无公开 TRM** | — | — |

DS925 Table 2（`-1Q`，VCCINT = 0.85 V 档）：

| 轨 | min | typ | max |
|---|---|---|---|
| `VCCINT` / `VCCINT_IO` / `VCCBRAM` | 0.825 | 0.850 | **0.876** |
| `VCC_PSINTFP` / `_DDR` / `VCC_PSINTLP` | 0.808 | 0.850 | **0.892** |

**没有一个变体默认 0.85 V**；最接近的 S / T 是 0.90 V，超出两组上限。改电压只能走 I²C，而核电必须在 PS 运行**之前**就到位，板上没有别的 I²C 主机。所以 `LP87524-Q1` 只能配一颗常电 MCU 先写寄存器再使能——用户否决了这条路。

TI 手册把整个 `LP87524` 族定位为「Radar sensor」电源；本仓 09-22 选它时没有查 OTP 表，这是当时的漏项。

## 2. 新方案（与 TE0820-05 同芯片同分法）

TE0820（同为 ZU4EV SFVC784）实际用：U5 `MPM3860GQW-Z` → `PL_VCCINT`；U27 / U12 / U26 `TPS82085SIL` → `VCCINT_IO`·`VCCBRAM` / `VCC_PSINTLP` / `VCC_PSINTFP`（见 [`mpsoc-te0820-tps82085-2026-09-24.md`](mpsoc-te0820-tps82085-2026-09-24.md) §1）。

| 轨 | 器件 | 负载（预算） | 器件额定 | 设定 |
|---|---|---|---|---|
| `VCCINT` | **`MPM3860GQW-Z`** | 3.0 A `[XPE]` | 6 A | V<sub>FB</sub> 0.600 V：R<sub>上</sub> 10.0 k / R<sub>下</sub> 24.0 k → 0.850 V（**已更新**：10-09 按 DS Table 1 改 20.0 k / 47.5 k + CF 39 pF → 0.853 V；10-10 R<sub>上</sub> 改接远端采样网 `VCCINT_SNS`，见 [`mpsoc-pdn-layout`](mpsoc-pdn-layout-2026-10-10.md) §4.1） |
| `VCC_PSINTFP` + `VCC_PSINTFP_DDR` | `TPS82085SILR` #5 | 2.5 A | 3 A（83 %） | V<sub>FB</sub> 0.8 V：10 k / 160 k |
| `VCC_PSINTLP` | `TPS82085SILR` #6 | 0.35 A | 3 A | 同上 |
| `VCCINT_IO` + `VCCBRAM` | `TPS82085SILR` #7 | 0.25 A | 3 A | 同上 |

全部从 **5V_DIG**（`TPS65400` SW1）取电。`MPM3860` VIN 2.75–7 V，`TPS82085` 2.5–6 V，均合规。

`MPM3860GQW-Z` 要点 `[SPEC]`（`docs/datasheet/MPM3860/MPM3860.pdf`）：6 A，QFN-24 4×6×1.6 mm 带内置电感，COT 控制，固定 1.2 MHz（t<sub>ON(min)</sub> 50 ns，5 V→0.85 V 时导通约 140 ns，有余量）；EN 上升门限 1.23 V、内部 3.3 MΩ 下拉；**PG 开漏，V<sub>FB</sub> 达 90 % 后延时 50 µs 拉高**，可直接串时序；外部 SS 电容设软启动。**非 AEC-Q100**（工业级，−40 至 +125 °C T<sub>J</sub>）——本机使用环境是实验室 / 空旷场地（§13 已决），可接受。

## 3. 收益与代价

| | `LP87524-Q1` | 新方案 |
|---|---|---|
| 上电即正确电压 | 否（需 MCU 先写 I²C） | **是**，电阻设定 |
| 时序 | OTP 固定 | **EN / PG 硬件串联**，可按 DS925 任意排 |
| VCCINT 余量 | 4 A 单相，75 %；XPE > 3.4 A 要换 `LP87523` | **6 A，50 %** |
| 器件数 | 1 颗 + 4 电感 | 1 模块 + 3 MicroSiP（电感都内置） |
| 面积 | 4.5×4 mm + 4 电感 | 4×6 mm + 3 × 2.8×3 mm（略大） |
| 效率 | 0.87（手册曲线） | `MPM3860` 0.83、`TPS82085` 0.80–0.82 `[估]` → 5V_DIG 多取 ≈ 0.34 W |
| 车规 | AEC-Q100 | `MPM3860` 非车规 |
| I²C 地址 | 占 0x60 段 | 释放 |

## 4. 对电流预算的影响

`TPS65400` SW1 由 9.65 W → **9.99 W（2.00 A，50 %）**；数字域从 VIN 取 16.9 → **17.3 W**；整机稳态 32.4 → **32.8 W**，NVMe 峰值 39.0 → **39.4 W**（15 V / 45 W 合约余 12 %）；9 V 管理域 25.6 → **26.0 W**，距 27 W 只剩 4 %。已改入 [`power-budget-2026-09-25.md`](power-budget-2026-09-25.md)。

## 5. 时序接口（供 `power-sequence` 文档）

DS925 / UG583 要求：PS 低功耗域（`VCC_PSINTLP`）→ PS 全功耗域（`VCC_PSINTFP`）；PL 域 `VCCINT` → `VCCINT_IO`/`VCCBRAM` → `VCCAUX` → `VCCO`；`MGTAVCC` 在 `VCCINT` 之后、`MGTAVTT` 之前。四颗核电器件都是「EN 进、PG 出」，可用 PG→EN 级联实现；具体链路与 RC 值在上电时序文档里定。

## 6. 下一步

1. 跑 **XPE**（`xazu4ev-sfvc784-1Q-q`）复核 VCCINT 与 PSINTFP；PSINTFP 若 > 2.7 A，#5 改为第二颗 `MPM3860`。
2. 写 `power-sequence-2026-xx.md`（EN / PG 链 + POR 监控器选型）。
3. `MPM3860` 输入 / 输出电容按手册（输入 2 × 22 µF、输出 4 × 22 µF 典型）与 PS / PL 去耦一起算。**10-07 定**：VCCINT 输出加库存 `6TPE220MI` ×1（+1 DNP）（**10-10 改** B 壳 `2R5TPE220MLB`，嘉立创贴，见 `passive-cap-policy` §3），PSINTFP（`TPS82085` #5）加 `4TPB68M` ×1（`TPS82085` 输出总电容须 ≤ 150 µF）；输入用 1210 `GRM32ER71E226KE15L`。见 [`passive-cap-policy-2026-10-07.md`](passive-cap-policy-2026-10-07.md)。
