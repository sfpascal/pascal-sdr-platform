# 正反面全量器件干涉 / 热窗 / 边带清扫 — 2026-10-31

> **Authority:** Fei t67u + t68u — 全面检查正反面元件重叠；加严：逐一评估全部 footprint，勿只扫残留列表。
> **时区：** Asia/Shanghai（CST，UTC+8）
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`
> **Scripts:** `hardware/kicad/tools/layout_bothside_overlap_clear_20261031.py` (+ followup/final/softnudge/thermal_softs/audit_only)
> **JSON:** `D:/pascal-build/pcb/layout_bothside_final_audit_20261031.json`
> **Status:** EXECUTED — **未开 P0**；人机未动；本地提交不推送
> **Backup (first):** `D:\pascal-build\pcb\pascal-sdr-min.before-bothside-overlap-20261031-020144.kicad_pcb`
> **Backup (main write):** `D:\pascal-build\pcb\pascal-sdr-min.before-bothside-clear-20261031-021121.kicad_pcb`

## 0. 一句话

对 **1166** footprints 做正反面全量审计（courtyard / pad / body / 热 EP 对面窗 / 1.5 mm 边带 / MH keepout）。可动 **pad 硬干涉 = 0**、可动 **courtyard 硬干涉 = 0**；热窗唯一 FAIL **29→21**（可动仅剩 U0306/U0310 LDO 对贴簇 + 偶发 soft）；结构级以 **J1303 M.2 压顶面 PMIC 热窗** 为主。P0 铜未开。

## 1. 计数表（全量，非残留列表）

| 项 | before（首扫） | after（终审） |
|---|---:|---:|
| footprints 审计 | 1166 | 1166 |
| courtyard total | 297 | 267 |
| courtyard hard_hard | 1 | 1 |
| courtyard hard_soft | 26 | 3 |
| courtyard soft_soft | 269 | 262 |
| pad total | 153 | 154 |
| pad hard_hard | 0 | 0 |
| pad hard_soft | 16 | 2 |
| pad soft_soft | 137 | 152 |
| **movable hard pad** | 16 量级 | **0** |
| **movable hard courtyard** | 多 | **0** |
| body total（AABB，含噪声） | 555 | 529 |
| thermal raw PASS/FAIL | 19 / 65 | 38 / 46 |
| **thermal unique FAIL owners** | ~29（前次文档） | **21** |
| thermal unique with movable | — | 1（U0310←U0306/C0450） |
| thermal unique structural | — | 20 |
| edge_band total / movable | 114 / 81 | 60 / 27 |
| mh_keepout total / movable | 20 / 3 | 17 / **0** |

说明：`body` AABB 同面相交数偏高（封装图形框互叠），**以 pad + courtyard 为硬干涉主判据**；soft_soft courtyard 仍密，属高密度去耦区，未为清 soft-soft 破坏电源簇。

## 2. 可动硬干涉（终审）

**可动 pad 硬干涉 = 0；可动 courtyard 硬干涉 = 0。**

残留 hard（**双锁 / 人机 / 结构，需 Fei 决策**）：

### Pad hard_soft（锁）
- `Q1201` ↔ `R1321`（HMI 锁）
- `R1311` ↔ `U1203`（HMI R13 锁）

### Courtyard hard（锁/结构）
- `J0103` ↔ `SW1201`（人机/连接器）
- `J1102` ↔ `MH4`（连接器 vs 安装孔 — 勿破 MH）
- `Q1201` ↔ `R1321`（HMI）
- （及上列 R1311/U1203、TP0463/U0802 等锁件）

## 3. 热窗 FAIL（唯一 owner，终审）

### 可动 / 半结构（Fei 决策）
- **U0310** 窗上：`U0306`, `C0450` — LDO 对贴簇；再挪会在 U0306↔U0309↔U0310 间打转，需电源区重摆或接受。

### 结构级（未动锁件/连接器）
| Owner | 压窗件 | 原因 |
|---|---|---|
| U0203/U0204/U0205/U0307/U0309/U0402/U0403/U0606 | J1303 | **M.2 背面座压顶面 PMIC 热窗** |
| U0301 | J1302 | 连接器 |
| Q0110 | J0601 | TF 座 |
| D0101 | J0102, U0107 | Type-C 邻域 |
| D0112 | D1211, R0110 | HMI/Kelvin 锁 |
| U0201 | D1215 | HMI LED 锁 |
| U0308, U0401 | Y0402 | 晶振锁 |
| U0210 | Y0601 | 晶振（非 HMI，但与时钟簇绑定） |
| U0207 | J0103 | 连接器 |
| U0802 | U0501 | BGA 锁 |
| U1206 | FID6 | 光学点 |
| U0306 | U0309, U0310 | LDO 对贴 |

## 4. 主要动作

1. 全量扫描脚本（非残留列表）：同面 courtyard/pad/body、对面热窗、1.5 mm 边带、MH r=3.2。
2. 多轮清障：soft 优先；MicroSiP 对贴（U0205/07/08/09/10/11）强制错位；Q0110 上 C0212/R0702 清离；U0213 离开 U0501；热窗 soft 清扫。
3. 未动：HMI（SW120x/D12xx/Q120x/J120x/显示 R13/C13）、J1303、MH、BGA、PROTECTED 连接器；未开 P0 铜；未撤销热 EP 库焊盘/过孔。

## 5. 边带 / MH

- 可动件侵入 1.5 mm 边带：81→27（剩余多为板边去耦，继续外推易进 RF/连接器 keepout）。
- 边缘连接器占边带：设计需要，标结构。
- MH 上可动件：**0**；残留均为锁件/BGA/J1303/FID。

## 6. Fei 决策项

1. **J1303 vs 顶面 PMIC 热窗** — 结构级：改 M.2 区位 / 电源堆叠 / 或书面接受。
2. **U0306 ↔ U0309 ↔ U0310** LDO 对贴 — 需电源区重摆。
3. **HMI 锁冲突**（Q1201/R1321、J0103/SW1201 等）— 是否授权美学/结构微调。
4. **J1102 ↔ MH4** — 确认机械是否允许，勿盲挪 MH。
5. soft_soft courtyard ~262 — 是否要求继续稀疏化（可能拉长 SW 回路）。

## 7. 约束声明

- HMI / panel 未动；P0 / HS / RF / entry **NO-GO** 不变
- 热 EP 库补丁保留；本 pass 仅摆放
- assembly 已/将 silk_map 重生成
- **请 Reload Pcbnew** 后 3D / DRC 目视 MicroSiP 与 U0306 簇

## 8. 提交

（见 git log；不推送）

## Follow-up 2026-10-31 — U0306 LDO cluster
See layout-u0306-ldo-cluster-clear-2026-10-31.md. Mutual U0306↔U0309↔U0310 (+C0450) thermal-window overlaps **cleared**; U0309←J1303 remains structural. Thermal unique FAIL 21→20; movable thermal 0; movable hard pad/cy still 0.
