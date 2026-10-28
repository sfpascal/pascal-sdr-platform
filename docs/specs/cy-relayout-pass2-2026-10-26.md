# CY 非 HMI 重布局 Pass2 — 2026-10-26

> **Authority:** Fei t40u `1.12 CY` full non-HMI + confirmation package
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`
> **JSON:** `D:\pascal-build\pcb\cy_relayout_pass2.json`
> **Status:** EXECUTED PASS2 (write=True) — copper gates unchanged

## Hard locks

| Ref / class | Reason |
|---|---|
| **J1201, J1202, SW120\*** | HMI fixed |
| **U0501 / U0901 / U0701** | Prefer not move; tiny nudge only if sole HH fix |
| Copper gates | RF/JESD/LPDDR/SYNCIN/GTH final, entry/power-island, fab — **NO-GO** |

## Courtyard counts

| | before | after | Δ |
|---|---:|---:|---:|
| total | 156 | 119 | -37 |
| hard_hard | 30 | 9 | -21 |
| hard_soft | 32 | 36 | 4 |
| soft_soft | 91 | 72 | -19 |
| mh | 3 | 2 | -1 |

- **Time:** 2026-10-26 12:45:15 Asia/Shanghai
- **Write:** True
- **Backup:** `D:\pascal-build\pcb\pascal-sdr-min.before-cy-pass2-write-20261026-124515.kicad_pcb`
- **Moved (59):** `C0136, C0188, C0221, C0227, C0315, C0420, C0465, C0473, C0505, C0605, C0706, C0905, C1302, C1322, C4908, C4920, FB0801, L0204, L0303, Q1201, R0125, R0163, R0192, R0315, R0316, R0319, R0321, R0327, R0334, R0340, R0345, R0347, R0405, R0443, R0479, R0500, R0502, R0503, R0727, R1206, R1300, R1306, R1320, TP1425, U0110, U0205, U0206, U0207, U0209, U0301, U0308, U0403, U0501, U0502, U0602, U0603, U0606, U1301, Y0403`

### Moves by phase

- **A_west_sgm** (2): `R1300, R1306`
- **B_hh_push** (18): `L0204, L0303, Q1201, U0110, U0205, U0206, U0207, U0209, U0301, U0308, U0403, U0501, U0502, U0602, U0603, U0606, U1301, Y0403`
- **C_qspi_soft** (5): `C0473, C4908, R0316, R0319, R0405`
- **D_soft_clear** (34): `C0136, C0188, C0221, C0227, C0315, C0420, C0465, C0505, C0605, C0706, C0905, C1302, C1322, C4920, FB0801, R0125, R0163, R0192, R0315, R0321, R0327, R0334, R0340, R0345, R0347, R0443, R0479, R0500, R0502, R0503, R0727, R1206, R1320, TP1425`

### Anchor tiny nudges

- `U0501` 0.2 mm — {'x': 141.0, 'y': 145.6, 'rot': -90.0, 'back': False} → {'x': 141.0, 'y': 145.4, 'rot': -90.0, 'back': False}

### R1300/R1306 after

| Ref | (x,y) | Side | d→Q1201 |
|---|---|---|---|
| R1300 | (105.245,178.275) | B | 4.12 |
| R1306 | (103.745,178.275) | B | 4.72 |

### QSPI corridor softs left: **77** (bbox x[138.0,165.2] y[159.1,182.3])

### Residual hard_hard

- `J0102` vs `U0102`
- `U0204` vs `U0310`
- `U0310` vs `L0302`
- `U0102` vs `U0101`
- `SW1203` vs `J1201`
- `U0203` vs `L0203`
- `L0202` vs `L0304`
- `L0203` vs `L0304`
- `U0214` vs `U0115`

### Residual hard_soft: **36**

## F25-PWR (U0203 TPS65400) — placement only

- Target: datasheet **11.2 Layout Example**. **No** pour / freeze lift.
- IC: (149.245,162.245) rot=0.0 F
- Pulled: `(none)`

| Ref | d(mm) | Value |
|---|---:|---|
| L0203 | 7.84 | 10uH |
| L0304 | 7.85 | 2.2uH |
| L0201 | 8.06 | 6.8uH |
| C0477 | 9.88 | 100nF/50V |

## Pass3 queue

- Remaining HH needing floorplan / Fei decision
- F05 E2E QSPI after corridor OK
- F25-PWR SW/VIN copper (still NO-GO)
- SW1203 vs J1201 (HMI exempt)

## Reload

- Placement-only. **Reload Pcbnew from disk** and re-run DRC.
- Copper-GO / placement freeze / fab **unchanged**.

## Residual HH classification

| Pair | Class | Action |
|---|---|---|
| J0102 vs U0102 | LOCKED (power entry) | Exempt — do not move |
| U0102 vs U0101 | LOCKED (power entry) | Exempt — do not move |
| SW1203 vs J1201 | HMI lock | Exempt — manual/silk only |
| U0203 vs L0203 | Power cluster (TPS65400) | **Pass3** coordinated L020x/L0304 floorplan |
| L0203 vs L0304 | Power cluster | Pass3 with above |
| L0202 vs L0304 | Power cluster | Pass3 with above |
| U0310 vs L0302 | LDO/buck bay | Pass3 with U0301 |
| U0204 vs U0310 | MPM3860 vs LDO | Pass3 bay shift |
| U0214 vs U0115 | Back-side IC | Pass3 / check J0601 clearance |

Actionable residuals after exempt: **6** (need cluster floorplan, not micro-nudge).

## F25-PWR note

U0203 (TPS65400) Cin/Cout/L pull was **blocked** this pass because `L0203` courtyard still clashes with U0203 — F25 placement alignment deferred to Pass3 after power-inductor cluster unlock. **No copper pour / freeze lift.**

