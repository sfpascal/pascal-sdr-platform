# CY 非 HMI 摆放审查 — 2026-10-30

> **Authority:** Fei t47u — 人机器件固定；检查剩余器件摆放；不合理则调整；先别布线  
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`  
> **JSON:** `D:/pascal-build/pcb/cy_placement_review_20261030.json`  
> **Script:** `hardware/kicad/tools/cy_placement_review_20261030.py`  
> **Status:** EXECUTED (write=True) — **TRIAL ≠ GO**；铜门禁 / placement freeze / 发板 **不变**

## 0. 一句话

人机（显示/按键/LED/板边连接器及 HMI 邻域）**未动**。非 HMI 侧清掉大量 hard↔soft courtyard（71→10），可动 hard↔hard 仍为 **0**（仅豁免对）。**不**开布线、**不**抬铜 GO。

## 1. Hard locks（未触碰）

| Ref / class | Reason |
|---|---|
| **J1201, J1202, SW120\*** | HMI fixed |
| **D12\***（含 SK6805 LED 与屏/口 ESD） | HMI / panel-facing |
| **Q120\*** | 风扇/LED 驱动邻域 |
| **R1300–R1325, C1302, C1322** | 显示/人机岛 KEEP（CY Pass1–3） |
| **U0501 / U0701 / U0901** | MPSoC / LPDDR / ADRV 机械保持 |
| **U0101 / U0102 / J010\* / R0110** | 电源入口结构 |
| **J0601 / J110\* / J130\*** | 存储 / RF / 连接器 keepout |
| **MH\* / FID\* / BT\* / Y0402 / T0401** | 机械 / 时钟保护 |
| **TP0962–65 / TP0463** | F04/F06 探点 |

Copper gates unchanged: RF / JESD / LPDDR / SYNCIN / GTH final · 入口大电流 · 电源岛 freeze · placement freeze / 发板 → **NO-GO**.

## 2. Courtyard 计数

| | before | after | Δ |
|---|---:|---:|---:|
| total | 163 | 136 | -27 |
| hard_hard | 3 | 3 | 0 |
| hard_soft | 71 | 10 | -61 |
| soft_soft | 87 | 122 | 35 |
| mh | 2 | 1 | -1 |

- **Time:** 2026-10-30T14:27:39 Asia/Shanghai  
- **Write:** True  
- **Backup:** `D:\pascal-build\pcb\pascal-sdr-min.before-cy-review-write-20261030-142739.kicad_pcb`  
- **Moved count:** **51**（单件位移上限 soft ≤6 mm；L0305 向 U0311 微移 2 mm）  
- **Actionable HH after:** **0**（仅 LOCKED/EXEMPT）

### soft_soft 上升说明

为优先拆开 **hard↔soft**，部分阻容在 ≤6 mm 邻域内相互靠得更近，soft↔soft 从 87 → 122。属可接受权衡；后续可再开 soft-only 精修，**仍不动 HMI**。

## 3. 检查了什么

1. 全板同面 courtyard 对（gap 0.15 mm）：HH / HS / SS / MH  
2. RF 区（y &lt; 130.5）电感：区分 **RF 变压器 TCCH-80+**（应在 RF）vs **电源电感**  
3. 功率电感相对对应 U 的距离；L0305（U0311_SW / 1V65_PRE）在 RF 边界  
4. 高件 / 连接器邻域 soft 压硬 courtyard  
5. HMI 锁集与 CY Pass1–3 一致性（显示 R130x、J120x、SW120x、D12、Q120）

### RF 区电感结论

| Ref | Value | 判定 |
|---|---|---|
| L1001–L1004, L1101 | TCCH-80+ | **OK** — RF 变压器，留在 RF 区 |
| L0305 | 2.2uH（U0311_SW） | 边界电源感；已向 U0311 **微移 2 mm**；仍偏北 → **Fei eyes** |

### 明确不合理且已处理

- 大量 soft 压在电源感 / LDO / 时钟硬 courtyard 上 → **本地清让**（≤6 mm）  
- SYS/功率 sticky（C0401 等）**禁止远拽**；C0401 无本地空位 → 保留给 Fei  
- L0305 拉向 U0311（温和）

## 4. 移动清单（51）

| Ref | before (x,y) side | after (x,y) side | d mm | reason |
|---|---|---|---:|---|
| `C0129` | (151.275,135.2) B | (145.322,135.952) B | 6.0 | clear_HS_vs_Y0402 |
| `C0142` | (127.2,148.6) B | (122.934,152.071) B | 5.5 | clear_HS_vs_U0601 |
| `C0166` | (123.025,178.525) B | (123.025,183.025) B | 4.5 | clear_HS_vs_U0603 |
| `C0168` | (149.695,178.455) F | (150.195,179.321) F | 1.0 | clear_HS_vs_L0201 |
| `C0172` | (113.275,170.775) B | (113.775,170.775) B | 0.5 | clear_HS_vs_J1301 |
| `C0204` | (162.345,174.645) F | (157.781,171.576) F | 5.5 | clear_HS_vs_L0202 |
| `C0316` | (178.895,162.845) F | (179.895,162.845) F | 1.0 | clear_HS_vs_L0303 |
| `C0318` | (178.745,167.595) F | (179.249,163.123) F | 4.5 | clear_HS_vs_L0304 |
| `C0320` | (174.345,171.645) F | (176.794,172.148) F | 2.5 | clear_HS_vs_L0304 |
| `C0322` | (178.63,171.645) F | (178.63,172.145) F | 0.5 | clear_HS_vs_L0304 |
| `C0323` | (113.995,159.025) F | (113.995,159.525) F | 0.5 | clear_HS_vs_U0701 |
| `C0336` | (162.955,173.855) F | (165.874,175.786) F | 3.5 | clear_HS_vs_L0202 |
| `C0390` | (178.195,153.005) F | (179.917,154.817) F | 2.5 | clear_HS_vs_L0302 |
| `C0392` | (179.28,144.505) F | (179.898,142.603) F | 2.0 | clear_HS_vs_L0302 |
| `C0402` | (168.395,162.845) F | (170.395,162.845) F | 2.0 | clear_HS_vs_U0204 |
| `C0403` | (174.905,149.455) F | (177.048,152.832) F | 4.0 | clear_HS_vs_L0302 |
| `C0405` | (165.895,146.345) B | (165.895,146.845) B | 0.5 | clear_HS_vs_U0312 |
| `C0407` | (167.895,169.095) F | (169.395,169.095) F | 1.5 | clear_HS_vs_L0202 |
| `C0411` | (166.645,173.995) F | (169.645,173.995) F | 3.0 | clear_HS_vs_L0202 |
| `C0412` | (155.475,135.2) B | (159.269,131.943) B | 5.0 | clear_HS_vs_Y0402 |
| `C0414` | (171.895,162.345) F | (171.895,162.845) F | 0.5 | clear_HS_vs_Y0403 |
| `C0415` | (173.745,157.595) F | (171.1,153.352) F | 5.0 | clear_HS_vs_Y0403 |
| `C0417` | (173.645,167.095) F | (174.022,173.083) F | 6.0 | clear_HS_vs_L0304 |
| `C0433` | (175.505,151.455) F | (178.334,152.454) F | 3.0 | clear_HS_vs_L0302 |
| `C0446` | (165.025,155.175) F | (161.58,158.799) F | 5.0 | clear_HS_vs_U0309 |
| `C0466` | (155.025,149.775) F | (161.004,150.277) F | 6.0 | clear_HS_vs_U0308 |
| `C0477` | (154.705,154.005) F | (155.337,156.938) F | 3.0 | clear_HS_vs_U0403 |
| `C0478` | (154.255,146.205) F | (155.624,149.426) F | 3.5 | clear_HS_vs_U0308 |
| `C0489` | (160.055,136.455) B | (160.555,137.321) B | 1.0 | clear_HS_vs_Y0402 |
| `C0503` | (168.455,166.005) F | (168.955,166.005) F | 0.5 | clear_HS_vs_L0202 |
| `C0504` | (162.455,155.755) F | (162.455,156.255) F | 0.5 | clear_HS_vs_U0309 |
| `C0517` | (130.825,168.95) B | (131.076,172.942) B | 4.0 | clear_HS_vs_U0214 |
| `C0540` | (121.85,163.735) B | (122.6,162.436) B | 1.5 | clear_HS_vs_U0210 |
| `C0541` | (124.85,155.735) B | (127.244,159.545) B | 4.5 | clear_HS_vs_Y0404 |
| `C4920` | (157.425,149.725) F | (157.071,149.371) F | 0.501 | clear_HS_vs_U0403 |
| `D0113` | (141.545,176.295) F | (139.561,176.044) F | 2.0 | clear_HS_vs_L0201 |
| `D0114` | (158.945,191.395) B | (158.318,185.428) B | 6.0 | clear_HS_vs_U0117 |
| `D0401` | (128.745,165.475) F | (128.391,165.829) F | 0.501 | clear_HS_vs_U0606 |
| `D0402` | (127.995,169.475) F | (127.995,168.475) F | 1.0 | clear_HS_vs_U0205 |
| `L0305` | (170.645,128.295) B | (170.94,130.273) B | 2.0 | L0305_nudge_to_U0311 |
| `R0308` | (125.375,169.015) B | (130.875,169.015) B | 5.5 | clear_HS_vs_U0206 |
| `R0314` | (130.575,170.265) B | (131.075,170.265) B | 0.5 | clear_HS_vs_U0214 |
| `R0333` | (179.475,149.765) F | (178.718,154.707) F | 5.0 | clear_HS_vs_L0302 |
| `R0402` | (173.665,149.475) F | (169.418,147.989) F | 4.499 | clear_HS_vs_U0302 |
| `R0404` | (154.015,162.975) F | (153.511,167.447) F | 4.5 | clear_HS_vs_L0204 |
| `R0410` | (154.625,152.515) F | (159.324,149.657) F | 5.5 | clear_HS_vs_U0501 |
| `R0431` | (137.265,167.725) F | (135.122,171.102) F | 4.0 | clear_HS_vs_U0307 |
| `R0442` | (177.265,158.475) F | (177.014,154.483) F | 4.0 | clear_HS_vs_U0304 |
| `R0496` | (154.265,152.475) F | (160.181,151.474) F | 6.0 | clear_HS_vs_U0403 |
| `R0503` | (126.975,173.115) B | (131.079,175.971) B | 5.0 | clear_HS_vs_U0207 |
| `R0804` | (125.275,164.025) F | (125.275,164.525) F | 0.5 | clear_HS_vs_U0502 |

## 5. 残留（留给 Fei / 下一轮）

### hard_hard（全为豁免）

| Pair | Class |
|---|---|
| J0102 vs U0102 | LOCKED power-entry |
| U0101 vs U0102 | LOCKED power-entry |
| J1201 vs SW1203 | HMI lock |

### hard_soft 可动残留（7）

| Soft | Hard | Note |
|---|---|---|
| `R0488` | `U0308` | no local ≤6 mm slot or sticky |
| `C0401` | `L0202` | no local ≤6 mm slot or sticky |
| `C0908` | `L0305` | no local ≤6 mm slot or sticky |
| `C0542` | `U0602` | no local ≤6 mm slot or sticky |
| `C0429` | `L0305` | no local ≤6 mm slot or sticky |
| `C0568` | `U0602` | no local ≤6 mm slot or sticky |
| `C0122` | `U0602` | no local ≤6 mm slot or sticky |

### Fei eyes

| Item | Class |
|---|---|
| `J0102/U0102` | HH |
| `U0101/U0102` | HH |
| `J1201/SW1203` | HH |
| `R1321/Q1201` | HS_near_HMI_or_conn |
| `D1215/U0307` | HS_near_HMI_or_conn |
| `TP0463/U0802` | HS_near_HMI_or_conn |
| `L0305/U0311` | L_RF_boundary |

跳过（本轮未动）：`R0488` (no_local_slot_vs_U0308), `C0401` (no_local_slot_vs_L0202)

## 6. 门禁

| Gate | Status |
|---|---|
| HMI placement | **LOCKED**（本轮未改） |
| 非 HMI courtyard 清理 | **部分完成**（HS 大降） |
| 铜 GO / 高速 / RF / 入口 / 电源岛 freeze | **NO-GO** |
| Placement freeze / 发板 | **NO-GO** |
| 本轮布线 | **未做**（按 Fei：先别急） |

**TRIAL / 摆放审查 ≠ 铜 GO。** Reload Pcbnew 后跑 DRC；ratsnest 因阻容微移会变，属预期。

## 7. 建议下一步（仍不布高速/RF）

1. Fei：目视 Fei-eyes 表（尤其 D1215↔U0307、L0305↔U0311、C0401↔L0202）  
2. 可选：再开 soft-only 精修压 soft_soft（不动 HMI）  
3. 确认摆放后再谈低速续布 / S2–S3 规则草稿  
