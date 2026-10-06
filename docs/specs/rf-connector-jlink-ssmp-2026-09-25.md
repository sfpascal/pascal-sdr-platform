# 板端射频座：极连 `JL-SSMP-JHD02B`（2026-09-25）

> 用户候选两款，官网页：  
> [JL-SSMP-JHD02B](https://www.jlink-system.com/goods/2893007)（全擒纵）  
> [JL-SMP-JHD01B-L](https://www.jlink-system.com/goods/2892981)（半擒纵）  
> 图纸入库：[`docs/datasheet/JL-SSMP-JHD02B/`](../datasheet/JL-SSMP-JHD02B/) 、[`docs/datasheet/JL-SMP-JHD01B-L/`](../datasheet/JL-SMP-JHD01B-L/)（对照用，不装）。

> **2026-10-05 改锁**：板端 8 口主料改为 Gwave **`GPPO-JHD12`**，本页的 `JL-SSMP-JHD02B` 降为同外形第二货源（同一封装）。理由与封装见 [`rf-connector-gppo-jhd-eval-2026-10-05.md`](rf-connector-gppo-jhd-eval-2026-10-05.md)。下文“锁 / 冻结 JHD02B”均以此为准。
>
> **2026-10-05 更正**：`JL-SSMP-JHD02B` 不是“板边表贴”，是**板边开槽嵌入式**（槽 3.2 × 4.2，槽壁为焊接区）；下表“壳体高 4.2”实为槽深，本体高约 3。Gwave `GPPO-JHD12` 与它同外形，评估见 [`rf-connector-gppo-jhd-eval-2026-10-05.md`](rf-connector-gppo-jhd-eval-2026-10-05.md)。

**这两款不是「全擒纵 vs 半擒纵」的同族二选一。** 接口外径不同，跳线不互通，焊盘不是 drop-in。

---

## 1. 取舍

| 门 | 状态 | 说明 |
|---|---|---|
| 板端 8 口 | **锁 `JL-SSMP-JHD02B`** | SSMP 公头、**全擒纵**、板边表贴；替代原 `GPPO-JHD1` |
| `JL-SMP-JHD01B-L` | **否决（板端）** | 标准 **SMP**，半擒纵；更大，且与 SSMP 跳线不配 |
| 跳线族 | **SSMP / Mini-SMP / GPPO / SMPM** | 机内线必须是 SSMP 母头 → 壳体 SMA。禁止 SMP 跳线 |
| 相对旧锁 | `bounded-design-change` | 同族换厂号；焊盘按极连图重画，不要套旧 GPPO 库 |

日常插拔仍在壳体 SMA。板端座只插一次跳线，全擒纵留得住。

---

## 2. 为什么不是同一档位差

| | **`JL-SSMP-JHD02B`（取）** | **`JL-SMP-JHD01B-L`（弃）** |
|---|---|---|
| 接口族 | **SSMP** = Mini-SMP ≈ GPPO ≈ SMPM | **SMP**（更大一档） |
| 擒纵 | 全擒纵（Full Detent） | 半擒纵（Limited） |
| 与旧方案 | 对齐 §9.5「GPPO / Mini-SMP」 | §9.5 已写明 **不做标准 SMP** |
| 本体（官网图） | 宽约 **3.0**、长 5.6、壳体高 **4.2**（总高约 6.1） | 约 **5.08** 方体、高 4.25 / 5.08 |
| 8 口密排 | 52 mm RF 边排得下 + 地墙 | 每个多占 ~2 mm，分腔更挤 |
| 互配 | 只吃 SSMP 跳线 | 只吃 SMP 跳线 |
| 频率 / 50 Ω | DC–40 GHz | DC–40 GHz |
| 回损（页表） | 14 dB @26.5 GHz | 15 dB @26.5 GHz |
| 插损 | ≤ 0.1√f(GHz) dB → 6 GHz ≈ **0.24 dB** | 同公式 |
| 寿命（页表） | ≥ 500 | ≥ 500 |
| 温度 | −40~+165 °C | −40~+165 °C |
| 耐压 | 500 V | 335 V |

6 GHz 上电气都够。取 SSMP 是因为：**密排、厚度、跳线族、全擒纵留线**。SMP 回损好 1 dB 不够换几何代价。

半擒纵更容易拔，风扇振动 + 手持移动时跳线更容易松。本机跳线装上就不再当日常接口，**要全擒纵**。

---

## 3. 官网表（Issue 以产品页图为准）

摘自 2026-05 产品图，一般公差 ±0.1 mm。页上无独立 PDF。

**`JL-SSMP-JHD02B`**

| 项 | 值 |
|---|---|
| 型号 | JL-SSMP-JHD02B |
| 接头 | SSMP 公、全擒纵 |
| 阻抗 | 50 Ω |
| 频率 | DC–40 GHz |
| 回损 | 14 dB to 26.5 GHz |
| 插损 | ≤ 0.1√f(GHz) dB |
| 寿命 | ≥ 500 |
| 绝缘电阻 | ≥ 5000 MΩ |
| 介质耐压 | 500 V |
| 内外导体 | 黄铜镀金；绝缘 PTFE |
| 安装 | PCB **板边**，信号针 + 两侧地脚 |

封装 **1:1 描官网推荐焊盘**，不要套通用 SMP / 旧 GPPO-JHD1。

---

## 4. 对整机的影响

- 8 口同一颗，含 GNSS、铷钟。禁止板上混装 SMP。
- 屏蔽罩出线孔径按 **SSMP 跳线外径**，不要按 SMP 线留大孔。
- 壳体口评估仍用 [`enclosure-rf-ports-eval-2026-09-24.md`](enclosure-rf-ports-eval-2026-09-24.md)，把「GPPO」读成这块 SSMP。
- 仍须另锁：**SSMP 母 → SMA** 跳线料号、线径、最小弯曲半径、统一长度档。

---

## 5. 门禁

| 项 | 状态 |
|---|---|
| 板端 MPN | ~~冻结 `JL-SSMP-JHD02B` ×8~~ **2026-10-05 改锁 `GPPO-JHD12` ×8**；JHD02B 为第二货源 |
| `JL-SMP-JHD01B-L` | **不冻**；不作板端、不作混装 |
| 封装 | **已建** `pascal:RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm`（JHD12 / JHD02B 共用） |
| 跳线 MPN | **不阻塞**（2026-10-05）：用现有 SSMP / GPPO → SMA 转接线，型号暂不锁 |
| 壳体口坐标 | 布局仍 BLOCKED（与座型号无关） |
