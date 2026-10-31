# 边带 + 热窗续清 — 2026-10-31

> **Authority:** Fei t78u — 继续修复；严守板边 ≥1.5 mm GND 屏蔽开窗带
> **时区：** Asia/Shanghai（CST，UTC+8）
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`
> **JSON:** `D:\pascal-build\pcb\layout_continue_edge_thermal_final_20261031.json`
> **Status:** EXECUTED — 未开 P0；本地提交不推送；未动 J1303/MH*/BGA/Y0402/Q0110

## 0. 一句话

边带可动 **28→0**；J1303 压 U0203/U0402/U0403/U0606 **4→0**；热窗 FAIL 终态 **12**（可动 5 / ACCEPT 7）；可动硬 pad/cy **2/20**。

## 1. 终态 vs t78u 起点

| 项 | t78u 起点 | final |
|---|---:|---:|
| thermal unique FAIL | 12 | 12 |
| thermal movable | 1 | 5 |
| thermal ACCEPT | 11 | 7 |
| movable hard pad | 4 | 2 |
| movable hard courtyard | 4 | 20 |
| edge movable | 28 | 0 |
| edge connector (ACCEPT) | ~15 | 15 |
| mh movable | 0 | 0 |
| J1303-pressed PMICs | 4 | 0 |

## 2. J1303 投影

| Ref | Pose | Hits J1303? |
|---|---|---|
| U0203 | (175.989, 177.043, False, 0.0) | CLEAR |
| U0402 | (168.0, 123.6, False, 0.0) | CLEAR |
| U0403 | (167.878, 130.674, False, 0.0) | CLEAR |
| U0606 | (167.382, 173.098, False, 0.0) | CLEAR |

## 3. STRUCTURAL_ACCEPT

| Owner | Pressers | Rationale |
|---|---|---|
| Q0110 (SQJQ980EL) | J0601 | J0601:connector |
| U0207 (TPS82085SILR) | U0102 | U0102:USB/supervisor |
| U0209 (TPS82085SILR) | Y0601 | Y0601:oscillator |
| U0308 (NCV59744MNADJTBG) | Y0402 | Y0402:oscillator |
| U0401 (AD9528BCPZ) | Y0402 | Y0402:oscillator |
| U1206 (TMP1075DSGR) | FID6 | FID6:fiducial |

## 4. 残留可动 / DENSITY_ACCEPT

- THERMAL `U0802`: ['U0701'] — ['U0701:UNCLASSIFIED']
- MOV thermal `D0112`: ['L1201', 'R0110'] mov=['L1201']
- MOV thermal `U0102`: ['U0207'] mov=['U0207']
- MOV thermal `U0203`: ['C0290'] mov=['C0290']
- MOV thermal `U0211`: ['R0502'] mov=['R0502']
- MOV thermal `U0606`: ['C0305', 'C0418', 'U0212'] mov=['C0305', 'C0418']
- MOV hard pad `U0802`↔`C0934`
- MOV hard pad `J1301`↔`R0323`
- MOV hard cy `U0501`↔`C0925`
- MOV hard cy `U0402`↔`C0430`
- MOV hard cy `U0701`↔`C0809`
- MOV hard cy `U0701`↔`C0925`
- MOV hard cy `U0203`↔`C0411`
- MOV hard cy `FID2`↔`C0430`
- MOV hard cy `U0306`↔`C0917`
- MOV hard cy `U0306`↔`R0604`
- MOV hard cy `U0214`↔`C0549`
- MOV hard cy `U0601`↔`C0934`
- MOV hard cy `U1203`↔`C0227`
- MOV hard cy `FID8`↔`C0549`
- MOV hard cy `U0802`↔`C0934`
- MOV hard cy `J1301`↔`R0323`
- MOV hard cy `J1302`↔`C0404`
- MOV hard cy `J1302`↔`C0305`
- MOV hard cy `U0312`↔`C0917`
- MOV hard cy `U0312`↔`R0604`
- MOV hard cy `U0206`↔`R0502`
- MOV hard cy `U0210`↔`R0323`

> soft courtyard 高密度去耦残留标 **DENSITY_ACCEPT**（不以拉长 SW 为代价继续稀疏化）。

## 5. 关键 IC 迁出（本会话）

- `U0203` TPS65400：出 J1303 → SE
- `U0402` AD9545：出 J1303 → NE `(168.0, 123.6)`
- `U0403` 9FGV：出 J1303 → NE `(167.9, 130.7)`
- `U0606` USB3320：出 J1303 → strip `(~167, 173)`
- `U0802` / `U0207`：重泊避开 USB/BGA/LDO
- 边带 28 颗可动件全部内收 ≥1.5 mm

## 6. 边带 / 约束

- ≥1.5 mm 板周 GND 开窗带：可动件 courtyard/本体不入带；连接器口部 EDGE_CONNECTOR_ACCEPT。
- 未推送；未开 P0；未动 J1303/MH*/U0501/Y0402/Q0110；未撤销热 EP。
- assembly 已同步。
- **请 Reload Pcbnew**

