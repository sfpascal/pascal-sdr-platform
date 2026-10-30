# 布局元件 courtyard 干涉清扫 + RX1/TX2 对齐 — 2026-10-30
> **Authority:** Fei t53u — 提交后复查仍有元件干涉；同侧 RF 中 RX1/TX2 未对齐
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`
> **JSON:** `D:/pascal-build/pcb/layout_component_interference_sweep_20261030.json`
> **Script:** `hardware/kicad/tools/layout_component_interference_sweep_20261030.py`
> **Status:** EXECUTED (write=True) — **未开 P0**；人机未动
> **Time:** 2026-10-30T16:41:07 Asia/Shanghai

## 0. 一句话

RX1(`J1003`)/TX2(`J1002`) 已与同侧顶边 RF 对齐到 **y=100.000**；可动 soft courtyard 清扫挪 **72** 件；soft_soft **206→122**，hard_soft **3→3**。人机未动；P0 未续。

## 1. RF 对齐（非 HMI）

| Ref | Net | before (x,y) | after (x,y) | Δy mm | d mm |
|---|---|---|---|---:|---:|
| `J1003` | RX1_ANT | (121.0,101.95) | (121.0,100.0) | -1.95 | 1.95 |
| `J1002` | TX2_ANT | (171.0,101.95) | (171.0,100.0) | -1.95 | 1.95 |

同侧顶边 siblings（目标 y=100.000）: J1101, J1003(RX1), J1004, J1005, J1006, J1001, J1002(TX2)。

## 2. Courtyard 计数

| | before | after_rf | after |
|---|---:|---:|---:|
| total | 210 | 210 | 126 |
| hard_hard | 0 | 0 | 0 |
| hard_soft | 3 | 3 | 3 |
| soft_soft | 206 | 206 | 122 |
| mh | 1 | 1 | 1 |

- **Moved soft:** **72**
- **Deleted orphan stubs:** **27**
- **Backup:** `D:\pascal-build\pcb\pascal-sdr-min.before-comp-interf-sweep-20261030-163810.kicad_pcb`
- **Repo bak:** `hardware/kicad/pascal-sdr-min/_bak/pascal-sdr-min.before-comp-interf-sweep-20261030-163810.kicad_pcb`

### 移动原因

| reason | n |
|---|---:|
| `clear_soft_soft` | 72 |

## 3. 移动清单（soft，节选前 80）

| Ref | before | after | d mm | reason |
|---|---|---|---:|---|
| `C0131` | (133.142,189.323) B | (139.595,193.145) B | 7.5 | clear_soft_soft |
| `C0407` | (169.395,169.095) F | (167.895,169.095) F | 1.5 | clear_soft_soft |
| `R0409` | (171.265,165.725) F | (172.414,166.689) F | 1.5 | clear_soft_soft |
| `C0466` | (161.004,150.277) F | (167.909,147.349) F | 7.5 | clear_soft_soft |
| `C0322` | (178.63,172.145) F | (179.255,177.609) F | 5.5 | clear_soft_soft |
| `C0324` | (175.955,174.005) F | (180.55,172.033) F | 5.0 | clear_soft_soft |
| `C4903` | (145.697,163.398) B | (142.781,160.66) B | 4.0 | clear_soft_soft |
| `D0105` | (111.631,194.495) B | (116.018,193.494) B | 4.5 | clear_soft_soft |
| `R0488` | (161.286,149.625) F | (154.291,149.372) F | 7.0 | clear_soft_soft |
| `R0496` | (160.181,151.474) F | (160.681,151.474) F | 0.5 | clear_soft_soft |
| `R0410` | (159.324,149.657) F | (160.824,149.657) F | 1.5 | clear_soft_soft |
| `R0202` | (152.975,180.515) F | (157.677,174.043) F | 8.0 | clear_soft_soft |
| `C0135` | (131.025,192.525) B | (129.041,192.776) B | 2.0 | clear_soft_soft |
| `C0443` | (169.646,129.784) B | (169.646,129.284) B | 0.5 | clear_soft_soft |
| `R0300` | (132.972,188.779) B | (133.099,191.776) B | 3.0 | clear_soft_soft |
| `R0720` | (133.225,189.765) B | (133.725,189.765) B | 0.5 | clear_soft_soft |
| `C0122` | (133.547,126.598) B | (129.175,124.171) B | 5.0 | clear_soft_soft |
| `C0488` | (167.005,136.455) F | (168.386,143.317) F | 7.0 | clear_soft_soft |
| `C0499` | (167.005,134.455) F | (167.005,134.955) F | 0.5 | clear_soft_soft |
| `C0433` | (178.334,152.454) F | (179.704,146.613) F | 6.0 | clear_soft_soft |
| `R0333` | (178.718,154.707) F | (173.947,156.204) F | 5.0 | clear_soft_soft |
| `R0347` | (180.96,151.475) F | (180.606,151.121) F | 0.501 | clear_soft_soft |
| `C0421` | (176.005,145.105) F | (170.01,144.854) F | 6.0 | clear_soft_soft |
| `R0440` | (176.015,145.725) F | (175.515,145.725) F | 0.5 | clear_soft_soft |
| `C0477` | (155.337,156.938) F | (154.837,156.938) F | 0.5 | clear_soft_soft |
| `R0436` | (157.067,156.224) F | (157.567,156.224) F | 0.5 | clear_soft_soft |
| `C0340` | (175.955,175.255) F | (175.328,181.222) F | 6.0 | clear_soft_soft |
| `R0437` | (167.015,132.325) F | (167.015,132.825) F | 0.5 | clear_soft_soft |
| `C0302` | (172.955,174.005) F | (166.46,174.257) F | 6.5 | clear_soft_soft |
| `C0400` | (180.205,148.255) F | (181.071,148.755) F | 1.0 | clear_soft_soft |
| `R0328` | (179.365,149.475) F | (179.365,149.975) F | 0.5 | clear_soft_soft |
| `C0403` | (177.048,152.832) F | (177.048,152.332) F | 0.5 | clear_soft_soft |
| `R0442` | (177.014,154.483) F | (177.514,154.483) F | 0.5 | clear_soft_soft |
| `C0309` | (172.955,175.255) F | (172.829,181.254) F | 6.0 | clear_soft_soft |
| `R0325` | (149.225,183.765) F | (154.79,187.124) F | 6.5 | clear_soft_soft |
| `C0208` | (180.455,167.505) F | (180.582,170.502) F | 3.0 | clear_soft_soft |
| `R0408` | (179.615,167.475) F | (180.115,167.475) F | 0.5 | clear_soft_soft |
| `C0391` | (134.505,175.195) F | (134.005,175.195) F | 0.5 | clear_soft_soft |
| `C0700` | (114.005,161.205) F | (117.241,158.854) F | 4.0 | clear_soft_soft |
| `C0710` | (112.755,161.205) F | (113.621,161.705) F | 1.0 | clear_soft_soft |
| `R0352` | (179.975,165.915) F | (180.329,166.269) F | 0.501 | clear_soft_soft |
| `C0711` | (136.955,176.755) F | (143.882,175.747) F | 7.0 | clear_soft_soft |
| `R0161` | (101.54,163.475) F | (101.04,163.475) F | 0.5 | clear_soft_soft |
| `R0132` | (123.179,194.961) B | (121.679,194.961) B | 1.5 | clear_soft_soft |
| `C0214` | (178.63,177.395) B | (179.13,177.395) B | 0.5 | clear_soft_soft |
| `C0505` | (131.4,140.5) B | (132.4,140.5) B | 1.0 | clear_soft_soft |
| `R0309` | (119.222,181.828) B | (120.351,188.229) B | 6.5 | clear_soft_soft |
| `C0516` | (134.825,158.7) B | (135.179,159.054) B | 0.501 | clear_soft_soft |
| `C0125` | (118.955,194.455) B | (119.455,194.455) B | 0.5 | clear_soft_soft |
| `C0139` | (118.025,193.025) B | (118.025,193.525) B | 0.5 | clear_soft_soft |
| `C4902` | (148.1,163.65) B | (145.184,160.912) B | 4.0 | clear_soft_soft |
| `R0343` | (179.765,133.475) B | (179.765,132.975) B | 0.5 | clear_soft_soft |
| `C0565` | (117.308,150.45) B | (116.808,150.45) B | 0.5 | clear_soft_soft |
| `C0425` | (167.595,138.525) B | (167.095,138.525) B | 0.5 | clear_soft_soft |
| `C0444` | (169.521,139.219) B | (169.521,138.719) B | 0.5 | clear_soft_soft |
| `R1114` | (138.115,121.575) B | (138.469,121.929) B | 0.501 | clear_soft_soft |
| `C0605` | (147.268,164.632) B | (148.417,163.668) B | 1.5 | clear_soft_soft |
| `C0304` | (179.95,136.245) B | (180.304,135.891) B | 0.501 | clear_soft_soft |
| `C0303` | (179.525,139.745) B | (180.025,139.745) B | 0.5 | clear_soft_soft |
| `R1400` | (113.765,186.225) B | (107.503,187.968) B | 6.5 | clear_soft_soft |
| `R0122` | (116.265,185.725) B | (116.525,187.202) B | 1.5 | clear_soft_soft |
| `R0339` | (135.441,186.657) B | (135.694,191.651) B | 5.0 | clear_soft_soft |
| `R0721` | (134.225,186.765) B | (134.725,186.765) B | 0.5 | clear_soft_soft |
| `C1403` | (157.455,188.255) B | (151.291,193.354) B | 8.0 | clear_soft_soft |
| `C0930` | (142.6,134.8) B | (141.6,134.8) B | 1.0 | clear_soft_soft |
| `C0602` | (146.6,137.6) B | (146.1,138.466) B | 1.0 | clear_soft_soft |
| `C0924` | (167.755,162.955) B | (168.255,162.955) B | 0.5 | clear_soft_soft |
| `C0610` | (125.076,161.7) B | (125.076,162.2) B | 0.5 | clear_soft_soft |
| `C0211` | (159.455,185.755) B | (155.736,187.227) B | 4.0 | clear_soft_soft |
| `C0224` | (158.455,187.005) B | (157.18,188.546) B | 2.0 | clear_soft_soft |
| `R0501` | (130.475,150.915) B | (129.065,150.402) B | 1.5 | clear_soft_soft |
| `C0519` | (130.904,171.2) B | (130.904,171.7) B | 0.5 | clear_soft_soft |

## 4. 残留（需目视 / 锁件）

### hard_soft

- `R1321` ↔ `Q1201` (soft_locked)
- `D1215` ↔ `U0307` (soft_locked)
- `TP0463` ↔ `U0802` (soft_locked)

### hard_hard（非豁免）

- （无；豁免对 J0102/U0102、U0102/U0101、SW1203/J1201 已排除）

### MH courtyard

- `J1102` ↔ `MH4`

### soft_soft 残留样本

- `C0415` ↔ `C0416` (locked=False/False)
- `C0310` ↔ `C0390` (locked=False/False)
- `C0310` ↔ `C0316` (locked=False/False)
- `C0390` ↔ `C0905` (locked=False/False)
- `D0401` ↔ `D0402` (locked=False/False)
- `C0316` ↔ `C0318` (locked=False/False)
- `C0233` ↔ `C0401` (locked=False/False)
- `C0402` ↔ `C0414` (locked=False/False)
- `C0168` ↔ `C0213` (locked=False/False)
- `C0168` ↔ `R0201` (locked=False/False)
- `C0301` ↔ `C0392` (locked=False/False)
- `C0312` ↔ `R0338` (locked=False/False)
- `C0411` ↔ `C0426` (locked=False/False)
- `C0169` ↔ `C0170` (locked=False/False)
- `C0528` ↔ `R0804` (locked=False/False)
- `R0304` ↔ `R0431` (locked=False/False)
- `D0113` ↔ `R0215` (locked=False/False)
- `D0113` ↔ `D1212` (locked=False/True)
- `C0423` ↔ `FB0302` (locked=False/False)
- `C0306` ↔ `R0338` (locked=False/False)

合计 soft_soft 残留 **122**。

## 5. 先验残留复核

- `{"pair": ["U0107", "J0101"], "still_overlap": false}`
- `{"pair": ["U1209", "J0101"], "still_overlap": false}`
- `{"pair": ["U0104", "J0103"], "still_overlap": false}`
- `{"pair": ["U0403", "J1303"], "still_overlap": false}`
- `{"mh": "MH3", "near_C13_R13": [{"ref": "C1316", "d_mm": 4.463, "pose": {"x": 104.005, "y": 187.955, "rot": 90.0, "back": false}, "locked": true}, {"ref": "C1319", "d_mm": 3.698, "pose": {"x": 102.255, "y": 188.955, "rot": 0.0, "back": false}, "locked": true}, {"ref": "C1308", "d_mm": 5.555, "pose": {"x": 101.505, "y": 187.255, "rot": 90.0, "back": false}, "locked": true}, {"ref": "C1305", "d_mm": 4.78, "pose": {"x": 105.525, "y": 188.025, "rot": 90.0, "back": false}, "locked": true}, {"ref": "C1302", "d_mm": 5.597, "pose": {"x": 109.025, "y": 193.775, "rot": 90.0, "back": true}, "locked": true}, {"ref": "C1314", "d_mm": 4.064, "pose": {"x": 105.755, "y": 188.955, "rot": 90.0, "back": true}, "locked": true}, {"ref": "C1317", "d_mm": 2.981, "pose": {"x": 101.53, "y": 190.255, "rot": 90.0, "back": true}, "locked": true}, {"ref": "C1324", "d_mm": 4.446, "pose": {"x": 103.505, "y": 187.955, "rot": 90.0, "back": true}, "locked": true}]}`
- `{"mh": "MH4", "near_C13_R13": [{"ref": "C1306", "d_mm": 4.76, "pose": {"x": 176.025, "y": 188.275, "rot": 0.0, "back": false}, "locked": true}, {"ref": "C1311", "d_mm": 4.953, "pose": {"x": 179.275, "y": 187.525, "rot": 0.0, "back": false}, "locked": true}, {"ref": "R1310", "d_mm": 3.401, "pose": {"x": 178.725, "y": 189.015, "rot": 0.0, "back": false}, "locked": true}, {"ref": "R1309", "d_mm": 2.184, "pose": {"x": 180.5, "y": 193.0, "rot": 90.0, "back": true}, "locked": true}, {"ref": "R1313", "d_mm": 3.189, "pose": {"x": 176.0, "y": 194.5, "rot": 90.0, "back": true}, "locked": true}, {"ref": "R1314", "d_mm": 1.273, "pose": {"x": 177.5, "y": 191.5, "rot": 90.0, "back": true}, "locked": true}, {"ref": "R1307", "d_mm": 2.832, "pose": {"x": 180.5, "y": 190.5, "rot": 90.0, "back": true}, "locked": true}, {"ref": "R1315", "d_mm": 1.082, "pose": {"x": 179.0, "y": 191.5, "rot": 90.0, "back": true}, "locked": true}, {"ref": "R1302", "d_mm": 2.078, "pose": {"x": 178.515, "y": 194.475, "rot": 90.0, "back": true}, "locked": true}, {"ref": "R1311", "d_mm": 4.694, "pose": {"x": 179.965, "y": 187.975, "rot": 0.0, "back": true}, "locked": true}, {"ref": "R1308", "d_mm": 3.743, "pose": {"x": 180.475, "y": 195.515, "rot": 90.0, "back": true}, "locked": true}]}`

## 6. 约束声明

- HMI（J120*/SW120*/D12*/Q120*/显示邻域 R13xx/C13xx）**未动**
- J1002/J1003 为 RF jack（非 HMI）；仅 Y 对齐到 siblings
- **P0 电源布线未恢复**
- 铜门禁 / HS/RF/entry **不变**
- assembly refdes PDF 于脚本后由 silk_map 重生成（见提交说明）
