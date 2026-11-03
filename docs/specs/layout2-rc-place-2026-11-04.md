# layout2: non-power R/C place + relayout (2026-11-04)

> **Authority:** Fei t171u — 阻容器件未电源阻容器件全部上pcb后重新布局
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min-layout2.kicad_pcb`
> **Backup:** `D:\pascal-build\pcb\pascal-sdr-min-layout2.before-rc-nonpower-20261104-070641.kicad_pcb`
> **Status:** EXECUTED — local commit only, **not pushed**; copper still **NO-GO**
> **Time:** 2026-11-04 Asia/Shanghai

## 0. One-liner

Placed **612** non-power R/C (199 R + 413 C) onto layout2 (546 from min transform dx=-36/dy=+0.5, 66 sch-only clones). Deferred **356** power-path passives. USB/GPPO locked+geometry unchanged. No copper.

## 1. Counts

| Item | Count |
|------|------:|
| Schematic R+C (on_board, non-DNP considered) | 968 |
| Placed non-power | 612 |
| — Resistors | 199 |
| — Capacitors | 413 |
| Deferred power / DNP | 356 |
| layout2 footprints after | 675 |

## 2. Placed by sheet

| Sheet | R | C |
|-------|--:|--:|
| 01_power_entry.kicad_sch | 10 | 0 |
| 01b_vin_efuse.kicad_sch | 5 | 0 |
| 01c_supervisor_mcu.kicad_sch | 12 | 4 |
| 02_power_digital.kicad_sch | 1 | 0 |
| 02b_power_core.kicad_sch | 12 | 0 |
| 03_power_rf_clk.kicad_sch | 6 | 0 |
| 04_clocks.kicad_sch | 35 | 73 |
| 05_mpsoc_power_cfg.kicad_sch | 18 | 90 |
| 05b_mpsoc_pl_io.kicad_sch | 10 | 20 |
| 06_ps_mio.kicad_sch | 37 | 19 |
| 07_lpddr4.kicad_sch | 5 | 29 |
| 08_gth_gtr.kicad_sch | 3 | 36 |
| 09_adrv9009_digital.kicad_sch | 2 | 79 |
| 10_adrv9009_rf.kicad_sch | 15 | 16 |
| 11_gnss.kicad_sch | 7 | 8 |
| 12_hmi.kicad_sch | 19 | 29 |
| 13_storage_m2.kicad_sch | 2 | 10 |

## 3. Deferred power passives (summary)

Left unplaced this pass (PMIC SW/Cin/Cout/FB/bootstrap/entry bulk, plus DNP):

- **01_power_entry.kicad_sch**: 36  
  - e.g. C0120=10nF/50V (power_C_bulk_or_near_L), C0121=4.7uF/35V (power_C_bulk_or_near_L), C0122=10uF/10V (power_C_bulk_or_near_L), C0123=10uF/6.3V (power_C_bulk_or_near_L), C0124=10uF/10V (power_C_bulk_or_near_L), C0125=220pF C0G (power_sheet_C_deferred), C0126=220pF C0G (power_sheet_C_deferred), C0127=100nF/50V (power_C_bulk_or_near_L)
- **01b_vin_efuse.kicad_sch**: 28  
  - e.g. C0160=1uF/50V (power_C_bulk_or_near_L), C0161=22nF/16V (power_sheet_C_deferred), C0162=3.3nF/50V (power_sheet_C_deferred), C0163=100nF/25V (power_sheet_C_deferred), C0164=3.3nF/50V (power_sheet_C_deferred), C0165=2.2nF/16V (power_sheet_C_deferred), C0166=100nF/50V (power_sheet_C_deferred), C0167=1uF/50V (power_C_bulk_or_near_L)
- **02_power_digital.kicad_sch**: 51  
  - e.g. C0200=10uF/50V (power_C_bulk_or_near_L), C0201=4.7uF/50V (power_C_bulk_or_near_L), C0202=4.7uF/10V (power_C_bulk_or_near_L), C0203=100nF/10V (power_sheet_C_deferred), C0204=10uF/50V (power_C_bulk_or_near_L), C0205=10uF/50V (power_C_bulk_or_near_L), C0206=10uF/50V (power_C_bulk_or_near_L), C0207=10uF/50V (power_C_bulk_or_near_L)
- **02b_power_core.kicad_sch**: 96  
  - e.g. C0300=22uF/25V (power_C_bulk_or_near_L), C0301=22uF/25V (power_C_bulk_or_near_L), C0302=100nF/10V (power_sheet_C_deferred), C0303=22uF/10V (power_C_bulk_or_near_L), C0304=22uF/10V (power_C_bulk_or_near_L), C0305=22uF/10V (power_C_bulk_or_near_L), C0306=22uF/10V (power_C_bulk_or_near_L), C0307=39pF C0G (power_sheet_C_deferred)
- **03_power_rf_clk.kicad_sch**: 100  
  - e.g. C0400=100nF/10V (power_C_bulk_or_near_L), C0401=10uF/50V (power_C_bulk_or_near_L), C0402=10uF/50V (power_C_bulk_or_near_L), C0403=470nF/10V (power_C_bulk_or_near_L), C0404=47uF/10V (power_C_bulk_or_near_L), C0405=47uF/10V (power_C_bulk_or_near_L), C0406=10uF/50V (power_C_bulk_or_near_L), C0407=10uF/50V (power_C_bulk_or_near_L)
- **04_clocks.kicad_sch**: 6  
  - e.g. C0470=100nF/50V (dnp/off_board), C0490=330nF/10V (dnp/off_board), C0504=8pF/50V (dnp/off_board), C0505=8pF/50V (dnp/off_board), R0467=100 1% (dnp/off_board), R0480=0 (dnp/off_board)
- **06_ps_mio.kicad_sch**: 1  
  - e.g. R0715=4.70k (dnp/off_board)
- **10_adrv9009_rf.kicad_sch**: 28  
  - e.g. C1104=DNP (dnp/off_board), C1105=DNP (dnp/off_board), C1111=DNP (dnp/off_board), C1112=DNP (dnp/off_board), C1113=DNP (dnp/off_board), C1114=DNP (dnp/off_board), C1120=DNP (dnp/off_board), C1121=DNP (dnp/off_board)
- **11_gnss.kicad_sch**: 2  
  - e.g. C1206=DNP (dnp/off_board), C1208=DNP (dnp/off_board)
- **12_hmi.kicad_sch**: 8  
  - e.g. R1302=10k DNP (dnp/off_board), R1304=10k DNP (dnp/off_board), R1305=10k DNP (dnp/off_board), R1308=0 DNP (dnp/off_board), R1309=0 DNP (dnp/off_board), R1310=0 DNP (dnp/off_board), R1313=10k DNP (dnp/off_board), R1315=10k DNP (dnp/off_board)

Full deferred ref list in backup JSON.

## 4. Clusters

- **U0501 MPSoC**: bank decap / pulls from 05 / 05b / 06 (incl. under-BGA B.Cu where min had them)
- **U0701 LPDDR4**: 07 sheet C/R + 6 sch-only 0402 ring
- **U0901 ADRV**: 09/10 digital+RF R/C; sch-only 09 caps ring around ADRV
- **Clocks (04)**: transformed near future Y04/U04 sites; 7 sch-only near clock island
- **HMI (12)**: remapped via nearest HMI landmark (LEDs/SW/J1201) so zone stays coherent
- **Power-sheet pulls only**: sparse EN/I2C-style R from 01/01b/02/02b/03 — no SW-loop C/L

## 5. Self-check

| Check | Result |
|-------|--------|
| Paren balance | PASS |
| Edge 1.5 mm gasket vs new R/C | PASS |
| USB/GPPO XY/rot/fp unchanged + locked | PASS |
| Hard courtyard leftovers (USB/GPPO/HMI/B2B/M.2) | 0 (after nudge clear) |
| Orphan layout2.kicad_pro | absent |
| Copper / zones / tracks added | none |

## 6. Assembly

- `hardware\kicad\pascal-sdr-min\assembly\fp-positions-layout2-rc-nonpower-20261104.csv`

## 6b. Nudge clear

Post-place: spiral nudge cleared USB/HMI row overlaps, then B2B/M.2 keepout clear for 66 more. Final hard leftovers: **0**; gasket hits: **0**.

## 7. Open / next

- Fei Reload layout2 目视阻容簇与禁区；confirm freeze before copper
- Next: clocks/GNSS/remaining ICs + power-loop L/C around PMICs
- P0 routing still awaits placement freeze + Fei confirm

