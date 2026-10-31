# 清残留 + USB/电源/风扇/AMOLED 优先布局 — 2026-10-31

> **Authority:** Fei t83u — 板上器件未清干净；清干净后优先布局 USB、电源接插件、风扇、AMOLED
> **时区：** Asia/Shanghai（CST，UTC+8）
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`
> **Backup:** `D:/pascal-build/pcb/pascal-sdr-min.before-clean-priority-20261031-190857.kicad_pcb`
> **JSON:** `D:/pascal-build/pcb/layout_clean_priority_connectors_20261031.json`
> **Status:** EXECUTED — 本地提交不推送；tracks=0；未开 P0

## 0. 一句话

板内非优先人机杂件外置到 `12_hmi_clutter_park` 列；双 USB-C + Nano-Fit + 风扇座 + AMOLED FPC（及紧耦本地件）按历史锚点回板。

## 1. 位号认定

| 角色 | Ref | Value |
|---|---|---|
| USB-C / 电源入口 #1 | J0101 | UT12113-1240H-7H |
| USB-C / 电源入口 #2 | J0102 | UT12113-1240H-7H |
| 电源 Nano-Fit | J0103 | 105314-1204 |
| 风扇接口 | J1202 | ACES 50207-00471-001 |
| AMOLED FPC | J1201 | JST 33FXZT-SM1-GAN-TF |
| AMOLED PMIC | U1201 | SGM3833BYTQ16G |
| AMOLED 电感 | L1201/L1202/L1203 | — |
| 风扇负载开关 | U1203 | TPS22918DBVR |
| 风扇 PWM MOSFET | Q1202 | Si2302CDS |
| 风扇磁珠 | FB1201 | BLM18KG121TN1D |

说明：BT1201 为扣式电池，**不是**风扇；风扇板端为 **J1202**。

## 2. 清理

- 备份：`pascal-sdr-min.before-clean-priority-20261031-190857.kicad_pcb`
- copper strip: {'segments_before': 0, 'vias_before': 0, 'removed': {'segment': 0, 'via': 0, 'filled_polygon': 0}, 'skipped': True}
- tracks left: **0**
- 外置残留（原板内非优先）: **96** → 列原点 X≈910.7（`12_hmi_clutter_park`）
- MH/FID 保留: **15**

## 3. 优先件最终位姿

| Ref | Side | X | Y | Rot | Value |
|---|---|---:|---:|---:|---|
| FB1201 | B | 110.5 | 130.5 | 0.0 | BLM18KG121TN1D |
| J0101 | F | 112.0 | 193.7 | 180.0 | UT12113-1240H-7H |
| J0102 | F | 125.0 | 193.7 | 180.0 | UT12113-1240H-7H |
| J0103 | F | 136.0 | 182.57 | -90.0 | 105314-1204 |
| J1201 | F | 163.16 | 190.3 | 0.0 | 33FXZT-SM1-GAN-TF |
| J1202 | F | 103.5 | 120.3 | 90.0 | 50207-00471-001 |
| L1201 | F | 160.5 | 184.5 | 90.0 | 4.7uH |
| L1202 | B | 151.5 | 178.5 | 90.0 | 4.7uH |
| L1203 | B | 154.555 | 174.645 | 90.0 | 10uH |
| Q1202 | F | 110.5 | 116.5 | 90.0 | Si2302CDS-T1-GE3 |
| U1201 | B | 157.995 | 174.645 | 180.0 | SGM3833BYTQ16G |
| U1203 | B | 110.5 | 126.0 | 90.0 | TPS22918DBVR |

## 4. 板上剩余 vs 外置

- on-board footprints: **27**
- outside (parked): **1139**
- stray non-priority still on board: **0**（应为空）
- pad-overlap warnings (same-side keep set): **0**
- local parts touching 1.5 mm edge gasket band: none

### on-board list

FB1201, FID1, FID10, FID2, FID3, FID4, FID5, FID6, FID7, FID8, FID9, J0101, J0102, J0103, J1201, J1202, L1201, L1202, L1203, MH1, MH2, MH3, MH4, MH5, Q1202, U1201, U1203

## 5. Assembly

- `assembly/fp-positions.csv` + `fp-positions-clean-priority-connectors-20261031.csv`（1166 rows）

## 6. 约束 / 下一步

- 未推送；未开 P0；高速/RF/入口铜仍 NO-GO。
- **请 Reload Pcbnew** 核对 USB/电源底边、风扇左边、AMOLED 人机边；可手微调。
- 板边 ≥1.5 mm 屏蔽带：连接器断口处允许，其余勿占。
- SW/LED/传感器等人机外设已外置，待优先连接器确认后再拖回。

