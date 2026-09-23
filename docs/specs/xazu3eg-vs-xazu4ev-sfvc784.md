# XAZU3EG vs XAZU4EV（SFVC784）引脚与 LPDDR4

对照：同一封装 `SFVC784`（23×23 mm，0.8 mm，784 球）。XA 订货号如 `XAZU3EG-1SFVC784Q` / `XAZU4EV-1SFVC784Q`（用户清单里的 `SFVC784AAZ` 是同一封装）。引脚对照用 Vivado 2025.2 的 `xczu3eg_sfvc784.bsd` / `xczu4ev_sfvc784.bsd`（与 XA 同封装焊盘）。手册：UG1075、DS891/DS894。

## 结论

- **机械焊盘兼容**，PS DDR / PS MIO / PS-GTR / 大部分电源球 **位置相同**。
- **不能做 LPDDR4 ×64**。这是 PS DDR 控制器限制，不是这两颗封装少球。两颗都只支持 **LPDDR4 ×32**（可 1 rank 或 2 rank，可选 ECC）。
- 真正的球位差只有两类：**GTH Quad 224 + 模拟供电**（ZU3 未键合）、**VCCINT_VCU vs RSVDGND**（5 个球）。HD bank 的 `VCCO_*` **球位相同、bank 号不同**。

## 相同的部分

| 项 | 两颗都是 |
|----|----------|
| 封装 | SFVC784，214 PS I/O，96 HD，156 HP |
| PS-GTR | 4 路（Bank 505） |
| PS DDR Bank 504 | `PS_DDR_DQ0–71`、`DM0–8`、`DQS0–8`、`CK0/CK1`、`CS_N0/1`、`CKE0/1`、`ODT0/1` 球位 **完全一致**（含 64-bit + ECC 那组球） |
| `VCCO_PSDDR_504` | AB22, AD23, AF24, P23, T24, V25, Y26 |

BSDL 里 `PS_DDR_DQ0` 都在 AD21，`DQ31` 都在 AC28，`DQ32` 都在 T22，`DQ63` 都在 J25。封装把 64 位数据球都打出来了，控制器却不允许 LPDDR4 用它们。

## 球位差异（41 个）

### 1. GTH Quad 224（ZU4EV 有，ZU3EG 未键合）

ZU3EG 的 BSDL **没有**这些球名，按 NC 处理。ZU4EV 接到 GTH 224（SFVC784 限 12.5 Gb/s）：

| 功能 | 球 |
|------|----|
| RX0–3 N/P | Y1/Y2，V1/V2，T1/T2，P1/P2 |
| TX0–3 N/P | W3/W4，U3/U4，R3/R4，N3/N4 |
| REFCLK0 N/P | Y5/Y6 |
| REFCLK1 N/P | V5/V6 |
| MGTAVCC_R | V4, Y4 |
| MGTAVTT_R | P4, T4 |
| MGTVCCAUX_R | U5, W5 |
| MGTRREF_R | N2 |
| MGTAVTTRCAL_R | N1 |

ZU3EG 这块板上 **接不满 ADRV9009 JESD**（GTH=0）。板子若按 ZU4EV 把 GTH 拉出去，改贴 ZU3EG 时这些球是空的，不要接到电源。

### 2. VCU 核电（5 球）

| 球 | XAZU3EG | XAZU4EV |
|----|---------|---------|
| U21, V20, V21, W21, Y21 | `RSVDGND`（必须接 GND） | `VCCINT_VCU`（独立电源；不用 VCU 也按 UG1075/UG583 接到规定电位，**不要和 VCCINT 混**） |

双器件兼容板：ZU4EV 装 VCU 稳压；ZU3EG 用 0 Ω 把这 5 球接到 GND，**禁止**把 VCU 电压打到 ZU3EG。

### 3. HD `VCCO` 只是改名

球位不变，bank 号按 UG1075 Table 1-6/1-7 换号。约束文件里的 bank 不能两颗共用一份。

| 球 | XAZU3EG | XAZU4EV |
|----|---------|---------|
| AA14, AD13 | VCCO_24 | VCCO_44 |
| B12, E11 | VCCO_25 | VCCO_45 |
| C15, F14 | VCCO_26 | VCCO_46 |
| AC10, AG12 | VCCO_44 | VCCO_43 |

用户 I/O 焊盘本身在 BSDL 里没有球位差，差的是 **逻辑 bank 编号**。

## LPDDR4 ×64？

**不支持。** DS891：DDR4/DDR3/DDR3L/LPDDR3 可以 32 或 64 位；**LPDDR4 只有 32 位**。UG1075 Table 2-3 的 LPDDR4 配置只有 32-bit 1rank / 1rank+ECC / 2rank / 2rank+ECC。

本板 2026-09-21 起改用 **1 × D9WRW（×32 单 rank，2 GB）**；此前的两颗 D9WQZ 方案是 **×32 双 rank**（CS0/CS1），无论哪种都不能把两颗拼成 ×64。要 ×64 只能换 **DDR4**（例如 4 × IS46QR16256B）。

两颗 SFVC784 在内存脚上没有差别，选 3EG 还是 4EV **改变不了** LPDDR4 位宽。
