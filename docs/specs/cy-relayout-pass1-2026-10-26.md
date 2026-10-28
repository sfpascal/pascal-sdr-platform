# CY 非 HMI 重布局 Pass1 — 2026-10-26

> **Authority:** Fei t40u `1.12 CY` + F05 deferred R130x  
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`  
> **Inventory:** `D:\pascal-build\pcb\cy_pass1_inventory.json`  
> **Status:** EXECUTED PASS1 (write=True; copper gates unchanged)

## Hard locks (DO NOT MOVE)

| Ref / class | Reason |
|---|---|
| **J1201, J1202** | HMI fixed (display FPC / fan) |
| **SW120\*** | HMI switches near display |
| **U0501, U0901, U0701** | MPSoC / ADRV / LPDDR mechanical keep |
| **J1301, J1302, J1303, J0601, J110\*** | storage / TF / RF connector keepouts |
| **MH\*, FID\*, BT\*** | mechanical / fiducial |
| **R0110, J0101–J0103, U0101/U0102** | power-entry / prior locks |
| **Y0402, T0401** | clock / prior protect |

Copper gates unchanged: no RF/JESD/LPDDR/SYNCIN/GTH/USB3/PCIe **final** copper; no entry/power-island freeze; no placement freeze / fab.

## Pre-pass inventory (pcbnew 10.0.6)

- Board outline ≈ **(100–182) × (100–196) mm**
- Courtyard pairs: **hard_hard 32 / hard_soft 41 / soft_soft 100** (gap 0.15 mm)
- **J1201** (163.16, 190.3) F — bottom edge; F.Cu neighborhood saturated
- **J1202** (103.5, 120.3) F rot90 — left fan

### Display R130x misplacement (F05 deferred → CY)

| Ref | Was | Side | Nets | Pass1 action |
|---|---|---|---|---|
| R1305 | near J1201 | B | LCD_SWIRE_P | **KEEP** (F05 via) |
| R1310 | east of J1201 | F | LCD.D0 / LCD_SDO | **KEEP** (F05 routes) |
| R1311 | east | B | LCD.RESET_N | KEEP unless clash |
| R1312 | north | F | LCD_IM1 | **KEEP** (F05 route) |
| R1301/03/04 | near J1201 | F/B | SGM_* | KEEP |
| **R1307** | **(105.5,185.5)** west | F | LCD_OL_EN_P | **REPARK → J1201 bay** |
| **R1309** | **(113.8,158.7)** mid | B | LCD.OL_EN | **REPARK → J1201 bay** |
| **R1313** | **(102.0,187.7)** west | B | LCD_IM1 | **REPARK → J1201 bay** |
| **R1314** | **(106.0,186.7)** west | B | LCD_IM0 | **REPARK → J1201 bay** |
| **R1315** | **(106.0,183.7)** west | B | LCD_IM0 | **REPARK → J1201 bay** |
| R1300/06 | west | B | SGM_QG / SGM_Q2G | Pass1: soft-clear only if clash; Pass2 zone |
| R1308 | SE edge | B | LCD.SWIRE | KEEP unless edge clash |
| R1316–R1325 | west fan/LED/RTC | F/B | FAN/LED/RTC | **NOT pulled to J1201** (belong left island) |

## Zone plan (Pass1 vs Pass2)

| Zone | Pass1 | Pass2 (queue) |
|---|---|---|
| **HMI island** | Lock J1201/J1202/SW120\*; repark display R1307/09/13–15 into ≤18 mm bay of J1201 (prefer B.Cu; do not flip KEPT routed parts) | Open SoC↔J1201 corridor after soft clear |
| **TF / J0601** | Soft-only clear R0714 / C0448 vs J0601 | — |
| **Clocks Y0402** | Soft-only clear C0412 / C0489 / C0129 cluster | — |
| **LPDDR U0701** | Soft-only clear R0800 / C0323 / FB0502 (do not move U0701) | — |
| **Power / L clusters** | Soft-only rehome of hard_soft softs near U03xx/L03xx | Limited NUDGE_HARD if residual |
| **hard_hard IC–IC** | **Document only** (U0501/U0402, U0310 cluster, Q1201/Q1202, U0602/U0801, …) — no IC rip | Pass2: zone floorplan if Fei authorizes IC nudge |
| **RF north of y≈130.5** | Softs must not cross RF/digital boundary carelessly | RF final copper still NO-GO |
| **Full-board auto-scatter** | **Forbidden** | Forbidden |

## Execute order

1. Backup PCB → `D:\pascal-build\pcb\pascal-sdr-min.before-cy-pass1-*.kicad_pcb`
2. Targeted park of R1307/R1309/R1313/R1314/R1315
3. Soft-only courtyard clearance rounds (hard_soft priority, then soft_soft)
4. Write JSON + this MD before/after; leave hard_hard residuals for Pass2

## After (filled by script)

_See section below after `--write`._

## After (script result)

- **Time:** 2026-10-26 12:22:12 Asia/Shanghai
- **Write:** True
- **Backup:** `D:\pascal-build\pcb\pascal-sdr-min.before-cy-pass1-write-20261026-122212.kicad_pcb`
- **JSON:** `D:\pascal-build\pcb\cy_relayout_pass1.json`
- Courtyard pairs: **{'total': 173, 'soft_soft': 100, 'hard_soft': 40, 'hard_hard': 30, 'mh': 3}** → **{'total': 156, 'soft_soft': 91, 'hard_soft': 32, 'hard_hard': 30, 'mh': 3}**
- Moved refs (**21**): `C0140, C0208, C0349, C0400, C0448, C0475, C0606, FB0502, R0313, R0339, R0401, R0471, R0714, R0800, R1101, R1307, R1309, R1313, R1314, R1315, TP1415`

### Display R130x after

| Ref | After (x,y) | Side | d→J1201 |
|---|---|---|---|
| R1313 | (176.0,194.5) | B | 13.51 |
| R1314 | (177.5,191.5) | B | 14.39 |
| R1315 | (179.0,191.5) | B | 15.89 |
| R1307 | (180.5,190.5) | B | 17.34 |
| R1309 | (180.5,193.0) | B | 17.55 |
| R1305 | (161.365,191.725) | B | 2.29 |
| R1310 | (178.725,189.015) | F | 15.62 |
| R1312 | (169.975,179.015) | F | 13.18 |
| R1300 | (104.515,178.475) | B | 59.83 |
| R1306 | (102.765,178.475) | B | 61.54 |
| R1308 | (180.475,195.515) | B | 18.08 |

### Residual hard_hard (Pass2 / manual)

- `Y0403` vs `U0204`
- `J0102` vs `U0102`
- `U0606` vs `U0402`
- `L0204` vs `L0203`
- `U0501` vs `U0402`
- `U0501` vs `U0203`
- `U0110` vs `U0402`
- `U0204` vs `U0310`
- `U0310` vs `U0308`
- `U0310` vs `L0302`
- `U0701` vs `U0502`
- `Q1201` vs `L1201`
- `Q1201` vs `Q1202`
- `U0102` vs `U0101`
- `SW1203` vs `J1201`
- `U0301` vs `L0302`
- `U0203` vs `L0203`
- `L0303` vs `U0304`
- `U0205` vs `U0208`
- `L0202` vs `L0304`
- `L0203` vs `L0304`
- `L0304` vs `U0403`
- `U0604` vs `U0209`
- `U0604` vs `U1301`
- `U0214` vs `U0603`
- `U0214` vs `U0115`
- `U0214` vs `U0207`
- `U0603` vs `U0207`
- `U0602` vs `U0801`
- `U0206` vs `U0210`

### Residual hard_soft count: **32** (sample in JSON)

### Pass2 queue

- hard_hard IC-IC (U0501/U0402, U0310 cluster, Q1201/Q1202, U0602/U0801, ...) — needs Fei IC-nudge auth
- SoC↔J1201 QSPI corridor after soft density drops
- R1300/R1306 SGM west cluster zone tidy
- SW1203 vs J1201 courtyard (HMI lock — manual/exempt)
- RF-side softs north of RF_Y only under F28/F29 rules

### DRC notes

- This pass is **placement-only** (no new tracks). Reload Pcbnew and re-run DRC.
- Expect silk/courtyard churn near moved softs; F05 stubs may need re-aim after R1307/09/13–15 move.
- Copper-GO / placement freeze / fab release **unchanged**.
