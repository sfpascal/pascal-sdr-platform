# 5V_RF / 5V_CLK / VCXO 选型（2026-09-24）

> **2026-09-25 预算复核，已锁（[`power-budget-2026-09-25.md`](power-budget-2026-09-25.md) §5，用户选定）：** `NCV59748` 是双轨 LDO（VIN 0.8–5.5 V + VBIAS，压差 60 mV）。本页「`TPS62913` ×2 都出 5.0 V 再 LDO」会让 1.8V_TX 与 AD9545 1.8 V 两颗 LDO 各烧 ≈ 1.4 W、全部 LDO 合计 4–4.6 W。建议改 **#1 → 2.1 V 预轨（1.8V_TX / 1.8V_BB+IF / 1.8V_AD9545）**、**#2 → 3.6 V 预轨（3P3V_CLK1 / 3P3V_VCXO / 3P3V_OCXO，并作全部 VBIAS）**，LDO 热降到 ≈ 0.55 W；`NCV59748` 定 **×6**。另：`TPS62916` 在 15 V→1.3 V 下 **f<sub>SW</sub> 锁 1 MHz**（t<sub>ON(min)</sub> 35 ns）。AD9545 核电为 **1.8 V**，不是 3.3 V。器件型号不变，只改设定电压与颗数；另加第 3 颗 `TPS62913` @ 3.3 V 供 M.2 + TF（`3V3_SSD`）。本页 §2 的 `5V_RF` / `5V_CLK` 网名作废，改 `2V1_PRE` / `3V6_PRE`。

对照 ADI **ADRV9009-W/PCBZ Rev B** 原理图第 9 页（`hardware/imports/ADRV9009_Design_File_Package/Talise Design package/ADRV9009/`）+ 数据手册 Table 2。本板 VIN = **9–15 V**，不能整颗照搬 `ADP5054`（它直接从 12 V 出 1.3/1.8/3.3 V；我们数字域已是 `TPS65400-Q1`）。

**抄样板的是分轨，不是抄那一颗四路 buck。**

---

## 1. 样板电源（必须照的部分）

`U901 ADP5054ACPZ`，12 V / 1 A 入口，四路标注：

| 样板通道 | 标注电流 | 落到的网 |
|---|---|---|
| INTERFACE SUPPLY | 1.5 A | `VDD_INTERFACE`（1.8 V；`ADP125` LDO 位 DNI） |
| TX / BB SUPPLY | 1.5 A | `VDDA_1P8` → `VDDA1P8_TX` / `_BB` |
| **CLOCK SUPPLY** | **1.5 A** | **`3P3V_VCXO` + `3P3V_CLK1`（AD9528）独立于射频 1.3/1.8** |
| 大电流通道（图注 2.5 V / 3 A） | 3.0 A | **`1P3_BUCK_OUT`** → 铁氧体分 DIG / ANLG |

手法：铁氧体 120 / 470 / 30 Ω 分 1.3 V 子域；`3P3V_VCXO` 与 `3P3V_CLK1` **不同网**。VCXO = **Taitien `A0145-O-002-3-122.88000MHz`**（PECL/LVDS）+ **MACOM `MABA-007159-000000` 1:1** 进 `VCXO_IN±`。

**禁止**：把 9009 的 1.3 V（最坏 **3.6 A**）从 5 V 经 `NCV59748`（1.5 A、压差 3.7 V）做 —— 热耗约 **13 W**，且超 LDO 电流。样板是 **VIN → 1.3 V buck**。

---

## 2. 本板映射（已锁）

```
VIN 9–15 V
 ├─ TPS65400-Q1          → 5V_DIG / 1.1 / 1.8 / 3.3 数字（已定）
 ├─ TPS62916-Q1 @ 1.3 V  → 1P3_RF（= 样板 1P3_BUCK_OUT）→ 铁氧体七子域
 ├─ TPS62913   @ 5.0 V   → 5V_RF  → NCV59748 → 1.8V_TX/BB、3.3V_VDDA、VDD_IF
 └─ TPS62913   @ 5.0 V   → 5V_CLK → NCV59748 分网
                              ├ 3P3V_VCXO / 3P3V_CLK1（= 样板 CLOCK SUPPLY，VCXO 原方案）
                              └ AD9545 + OCXO 加热（另颗 LDO，不与 VCXO 共输出电容）
```

> **2026-09-24 改定：** 1.3 V **保持 VIN 独立 buck**。VCXO **不用**第三颗 VIN→3.3 V buck，改回样板原方案：A0145 + MABA，3.3 V 由 **5V_CLK 后级 LDO** 出 `3P3V_VCXO` / `3P3V_CLK1`。

| 功能 | 订货号 | 封装 | Iout | 设置 | 数量 |
|---|---|---|---|---|---|
| **1.3 V 射频主轨** | TI **`TPS62916QRPYRQ1`** | VQFN-HR 2.5×3（RPY） | **6 A** | 1.30 V + 后级磁珠 | 1 |
| **5V_RF** | TI **`TPS62913RPUR`** | VQFN-HR 2×2（RPU） | 3 A | 5.00 V + 后级磁珠 | 1 |
| **5V_CLK** | **同 `TPS62913RPUR`** | 同上 | 3 A | 5.00 V | 1 |
| **122.88 MHz VCXO** | ~~`A0145-O-002-3`~~ ~~`VTEMALJANF`~~ **2026-10-06 改 Crystek `CVHD-950X-122.880`**（§4） | 14.2 × 9.14 × 5.3 | — | 3.3 V CMOS | 1 |
| ~~变压器~~ | ~~MACOM `MABA-007159-000000`~~ **2026-10-06 取消**（CMOS 单端直连） | — | — | — | 0 |

无 `TPS62913-Q1`。车规要齐时 5 V/3.3 V 可改同族 Q1（封装可能不同，须重画）。`TPS62913` Vin **≤17 V**，与 PD 上限 15 V 对齐。

---

## 3. 电流（手册，不是猜）

ADRV9009 Rev.B Table 2（LO 2.6 GHz）：

| 工况 | 1.3 V 模拟+数字 | 1.8 V TX+BB | 整片功耗 |
|---|---|---|---|
| 2TX，ORx 关，0 dB | 1.52 + 0.62 A | 0.46 + 0.03 A | 3.7 W |
| **2TX + ORx，QEC** | **2.07 + 1.54 = 3.61 A** | 0.46 + 0.06 A | **5.7 W** |
| 2RX 200 MHz | 1.65 + 0.98 A | ~0.07 A | 3.6 W |

| 5 V / 3.3 V 轨 | 估算负载 | 3 A 是否够 |
|---|---|---|
| 5V_RF（只喂 1.8/3.3 LDO） | ~0.55 A + 余量 | ✅（勿接 1.3 V LDO） |
| 5V_CLK | OCXO 1–2 W + AD9545 + 9528/VCXO 3.3 V LDO ≈ 1.0–1.3 A | ✅ |
| 1P3_RF | **3.61 A typ 最坏** | 3 A 不够 → **必须 6 A** |

`NCV59748` 继续只做 **1.8 V / 3.3 V**（电流小）。1.3 V 子域用样板铁氧体，不每域一颗 1.5 A LDO。

---

## 4. VCXO

> **2026-10-06 再改锁：Crystek `CVHD-950X-122.880`**（3.3 V HCMOS，APR ±20 ppm min，−40~85 °C，14.2 × 9.14 × 5.3 mm），用户决定。它是 AD9528 手册 Fig 12 / Table 11 的基准 VCXO，PLL1 直出相噪比 A0145 好 3–9 dB，Digi-Key 有现货；评估见 [`vcxo-crystek-cdi-2026-10-06.md`](vcxo-crystek-cdi-2026-10-06.md)。当日上午临时锁的 Taitien `VTEMALJANF-122.880000`（倍频型，相噪差约 18 dB）作废。输出仍为 CMOS 单端，不用 `MABA-007159` 变压器，AD9528 `VCXO_IN` 设单端 CMOS 模式。

| 项 | 现行（2026-10-06 下午） | ~~VTEM（10-06 上午）~~ | ~~原方案（09-24）~~ |
|---|---|---|---|
| MPN | Crystek **`CVHD-950X-122.880`** | ~~`VTEMALJANF-122.880000`~~ | ~~`A0145-O-002-3-122.88000MHz`~~ |
| 封装 | 14.2 × 9.14 × 5.3 mm max，4 焊盘，`pascal:Oscillator_Crystek_CVHD-950_14.2x9.14mm` | ~~7.0 × 5.0 6 焊盘~~ | ~~YSML276W197H71（7.0 × 5.0）~~ |
| 供电 | 3.3 V，15 mA typ / 25 mA max，`3P3V_VCXO`（与 `3P3V_CLK1` 分网），铁氧体 + 0.1 µF + 10 µF | ~~≤ 40 mA~~ | ~~3.3 V PECL/LVDS~~ |
| 进 AD9528 | 脚 3 CMOS → 串 22–33 Ω → `VCXO_IN`（脚 11）；`~VCXO_IN`（脚 12）按评估板核实后经 0.1 µF 接地 | ~~脚 4 CMOS~~ | ~~`MABA-007159-000000` 1:1 → `VCXO_IN±`~~ |
| 控制 | 脚 1 VC ← `VCXO_VT`（0–3.3 V，中心 1.65 V，+25 ppm/V，Zin 51 kΩ）；预留串阻 ≤ 1 kΩ + C0G 对地电容，首版 0 Ω / 不贴；**无 E/D 脚，删除 `VCXO_EN`** | ~~OE 脚 + `VCXO_EN`~~ | ~~`VCXO_EN`、`VCXO_CON`~~ |

不做第三颗 VIN→3.3 V buck。OCXO 加热与 VCXO **不得共 LDO 输出**，可共 5V_CLK 母线。

---

## 5. 布局 / 时序 `[SPEC]`

- 两颗 `TPS62913` 同封装、都出 5.0 V，可开 SSC；可 SYNC。
- 后级磁珠按 TPS6291x 手册（约 10–50 nH 等效），再进 LDO/铁氧体。
- 电感按 WEBENCH 重算（样板 XFL4020 2.2 µH 只适用于 ADP5054，**禁止照抄到 TPS6291x**）。
- 上电：5V_CLK → VCXO 起振 → AD9528 锁 → 再放 9009 `RESETB`。
- 1.3 V / 5V_RF PG 进时序链；与 `TPS65400` 数字域错开开关沿。

---

## 6. 采购证据（2026-09-24）

| MPN | 证据 | 分类 |
|---|---|---|
| `TPS62913RPUR` | LCSC **C5189914**，页写 **7205** 现货，约 $3.03/1k；手册 https://www.ti.com/lit/ds/symlink/tps62913.pdf | 可下单；贴片 Extended |
| `TPS62916QRPYRQ1` | TI 产品页 ACTIVE，AEC-Q100；**用户确认可获取（2026-09-24）** | ✅ 可采购 |
| ~~`A0145-O-002-3-122.88000MHz`~~ | 2026-10-06 不再采用 | — |
| ~~`VTEMALJANF-122.880000`~~ | 10-06 上午临时锁，下午作废 | — |
| `CVHD-950X-122.880` | 规格书 Rev Z 已入库（`Crystek-VCXO/`）；Digi-Key 3,820 现货，$24.39 @1（2026-10-06，Strip 包装） | ✅ 可采购；卷带料号 / 交期待问 Crystek |
| ~~`MABA-007159-000000`~~ | 2026-10-06 取消 | — |

门禁：1.3 V / 5 V buck **PASS**（`TPS62916` 用户已确认可买）。VCXO `CVHD-950X-122.880` **PASS**（有现货）；5.3 mm 高度对壳体 **USER_REVIEW**。不挡符号预建。

---

## 7. 不要选的

| 候选 | 原因 |
|---|---|
| 再放一颗 `ADP5054` 喂整板 | 与 `TPS65400` 叠床架屋；Vin/时序/I²C 重复 |
| `TPS82085` 当 5V_RF | Vin ≤5.5 V，吃不了 9–15 V |
| 5V_RF 经 LDO 出 1.3 V@3.6 A | 热与电流都不成立 |
| 库存 `PL611S` / `SI5345` 当 VCXO | 已禁用 |
| VIN 再加一颗 3.3 V buck 专喂 VCXO | 已否决（2026-09-24）；回到样板「CLOCK 通道 + LDO 分网」 |
| VCXO 挂在 5V_RF 的 3.3 V LDO 上 | 与样板 CLOCK SUPPLY 独立相反 |
