# 人机美观审查建议落地 — 2026-10-30

> **Authority:** Fei t60u「按照建议进行调整」← [`hmi-placement-aesthetics-review-2026-10-30.md`](hmi-placement-aesthetics-review-2026-10-30.md)
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`
> **JSON:** `D:\pascal-build\pcb\hmi_placement_aesthetics_applied_20261030.json`
> **Status:** EXECUTED (write=True) — **未开 P0**；**未推送**；无新铜
> **Time:** 2026-10-30T17:01:25 Asia/Shanghai

## 0. 一句话

按审查纸面建议最小挪位 **17** 件：侧键整体 −1.5 mm X、D0115 对齐 SK6805 行、SE 屏阻容退出 1.5 mm 边带、R1321/D1215 让开 courtyard。J1102/MH4/J1201 本体未动。

## 1. Backup

- `D:\pascal-build\pcb\pascal-sdr-min.before-hmi-aesthetics-20261030-170124.kicad_pcb`
- repo: `C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\kicad\pascal-sdr-min\_bak\pascal-sdr-min.before-hmi-aesthetics-20261030-170124.kicad_pcb`

## 2. 移动清单

| Ref | before (x,y) | after (x,y) | Δx | Δy | |d| mm | reason |
|---|---|---|---:|---:|---:|---|
| `D0115` | (167.36,194.155) | (167.25,193.955) | -0.110 | -0.200 | 0.228 | align_y_with_SK6805_equal_pitch_4.09 |
| `SW1201` | (141.54,193.65) | (140.04,193.65) | -1.500 | +0.000 | 1.500 | SW_group_-1.5X_ease_J1201 |
| `SW1202` | (147.54,193.65) | (146.04,193.65) | -1.500 | +0.000 | 1.500 | SW_group_-1.5X_ease_J1201 |
| `SW1203` | (153.54,193.65) | (152.04,193.65) | -1.500 | +0.000 | 1.500 | SW_group_-1.5X_ease_J1201 |
| `R1308` | (180.475,195.515) | (178.5,193.0) | -1.975 | -2.515 | 3.198 | clear_1.5mm_gasket_priority |
| `R1307` | (180.5,190.5) | (179.0,189.0) | -1.500 | -1.500 | 2.121 | SE_bay_inward |
| `R1309` | (180.5,193.0) | (179.0,191.5) | -1.500 | -1.500 | 2.121 | SE_bay_inward |
| `R1313` | (176.0,194.5) | (175.0,192.5) | -1.000 | -2.000 | 2.236 | SE_bay_inward |
| `R1314` | (177.5,191.5) | (176.0,190.0) | -1.500 | -1.500 | 2.121 | SE_bay_inward |
| `R1315` | (179.0,191.5) | (177.5,190.0) | -1.500 | -1.500 | 2.121 | SE_bay_inward |
| `R1302` | (178.515,194.475) | (177.0,192.5) | -1.515 | -1.975 | 2.489 | SE_bay_inward_with_cluster |
| `R1310` | (178.725,189.015) | (177.5,188.0) | -1.225 | -1.015 | 1.591 | SE_tidy_with_cluster |
| `R1311` | (179.965,187.975) | (178.5,187.0) | -1.465 | -0.975 | 1.760 | SE_tidy_with_cluster |
| `R1321` | (105.515,173.225) | (104.7,172.4) | -0.815 | -0.825 | 1.160 | clear_Q1201_courtyard |
| `D1215` | (136.745,171.445) | (135.2,172.5) | -1.545 | +1.055 | 1.871 | clear_U0307_courtyard |
| `R1320` | (101.515,148.225) | (102.2,148.225) | +0.685 | +0.000 | 0.685 | left_edge_gasket_inward |
| `R1323` | (101.525,156.765) | (102.2,156.765) | +0.675 | +0.000 | 0.675 | left_edge_gasket_inward |

## 3. 校验

```json
{
  "sw_pitch_12": 6.0,
  "sw_pitch_23": 6.0,
  "led_pitch_d1202_d1201": 4.09,
  "led_pitch_d1201_d0115": 4.09,
  "d0115_y": 193.955,
  "d1201_y": 193.955,
  "sw3_to_j1201_dx": 11.12,
  "r1321_to_q1201": 2.43,
  "d1215_to_u0307": 5.412
}
```

### 边距（中心→边，mm）

| Ref | left | right | to_hmi_edge |
|---|---:|---:|---:|
| R1308 | 78.5 | 3.5 | 3.0 |
| R1307 | 79.0 | 3.0 | 7.0 |
| R1309 | 79.0 | 3.0 | 4.5 |
| R1302 | 77.0 | 5.0 | 3.5 |
| R1313 | 75.0 | 7.0 | 3.5 |
| R1320 | 2.2 | 79.8 | 47.775 |
| R1323 | 2.2 | 79.8 | 39.235 |
| D0115 | 67.25 | 14.75 | 2.045 |

## 4. 未做 / 残留

- J1102/MH4 — needs mech confirmation; not moved
- J1201 — aluminum hole / FPC budget; eased via SW −1.5 mm X instead
- C1302 reclass / pull to display island — P2 net confirm; not moved
- Left island R1316–25 grid polish — P2 optional; not moved
- J0103 edge lineup — P2 keep; not moved
- Q120* — keep; only moved soft neighbors

- Courtyard 自动复扫未跑；请 Reload Pcbnew 后 DRC / 目视 J1201↔SW1203、R1321↔Q1201、D1215↔U0307、SE 边带。
- Assembly refdes PDF：脚本后单独跑 `silk_map.py`。

## 5. 门禁

| Gate | Status |
|---|---|
| HMI 微调（本审查条目） | **已按建议落地** |
| P0 电源布线 | **未开** |
| 铜 GO / 发板 | **NO-GO** |
| Push | **未做** |


## 6. Assembly

- **Assembly sync:** `silk_map.py` exit=0 — regenerated `assembly/refdes-top.pdf` and `refdes-bottom.pdf` (2026-10-30 17:01 Asia/Shanghai).
