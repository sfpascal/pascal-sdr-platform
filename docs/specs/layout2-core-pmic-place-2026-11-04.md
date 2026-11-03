# layout2: place MPSoC / LPDDR4 / ADRV + power ICs (2026-11-04)

> **Authority:** Fei t170u — 修复封装库后，将 MPSoC、LPDDR4、RF 移到 layout2 合理位置并确认朝向，再摆电源类芯片开始元件布局  
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min-layout2.kicad_pcb`  
> **Reference topology:** `pascal-sdr-min.kicad_pcb` + handbook freeze (U0501/U0701/U0901)  
> **Backup:** `D:\pascal-build\pcb\pascal-sdr-min-layout2.before-core-pmic-place-20261104-014636.kicad_pcb`  
> **Status:** EXECUTED — local commit only, **not pushed**; copper still **NO-GO** / TRIAL; no routing  
> **Time:** 2026-11-04 Asia/Shanghai

## 0. One-liner

Copied 27 footprints from the min board onto layout2 using outline transform **dx=-36, dy=+0.5** (MH1/Edge align). Core BGA orientations match handbook freeze; two backside PMICs nudged to clear B2B. USB/GPPO unchanged + `locked` kept. HMI / MH / Edge shield / GPPO U-notches untouched.

## 1. Transform

| Item | Value |
|------|-------|
| min Edge | (100,100)–(182,196) |
| layout2 Edge | (64.0,100.5)–(146.0,196.5) |
| map | `x' = x - 36`, `y' = y + 0.5` |
| Footprints before → after | 36 → 63 |

## 2. Core placement (F.Cu)

| Ref | Value | X | Y | Rot | Notes |
|-----|-------|---|---|-----|-------|
| U0501 | XAZU4EV-1SFVC784Q | 105.000 | 145.900 | -90 | MPSoC center; GTH toward ADRV / DDR toward LPDDR4 |
| U0701 | MT53D512M32D2DS-053 AUT:D | 85.100 | 150.100 | 0 | LPDDR4 left of MPSoC |
| U0901 | ADRV9009BBCZ | 109.920 | 120.000 | 0 | RF island near top GPPO edge |

## 3. Power ICs placed

### Entry / PD (01)
U0101, U0102 (TPS25730) near USB neighborhood (above Type-C, no courtyard hit).

### Digital power (02)
U0201 (TPS72012 B), U0203 (TPS65400), U0204 (MPM3860), U0205–U0211 (TPS82085).

### RF / clk power (03)
U0301–U0312 (TPS6291x / ADM7154 / NCV59744 / ADP1763).

### Nudges vs pure transform
| Ref | Reason | New at |
|-----|--------|--------|
| U0210 | clear J1301 B2B + U0206 | (86.000, 164.000, 180) B |
| U0306 | clear J1302 B2B corner | (128.500, 138.500, 180) B |

## 4. Self-check

| Check | Result |
|-------|--------|
| Paren balance | 0 |
| Edge 1.5 mm gasket vs new ICs | PASS |
| New IC ↔ HMI/USB/GPPO courtyard | PASS |
| U0210/U0306 after nudge | PASS |
| Residual same-side courtyard | J1302↔J1303 only (pre-existing B2B/M.2; left) |
| USB J0101/J0102 + GPPO locked + XY | unchanged |
| Orphan `pascal-sdr-min-layout2.kicad_pro` | absent |
| Copper / zones / tracks added | none |

## 5. Assembly

- `assembly/fp-positions-layout2-core-pmic-20261104.csv` (63 rows)
- PDF silk maps not regenerated this pass (no silk_map run; refs already 0.6/0.09 on copied ICs)

## 6. Open / next

- Fei Reload layout2 3D / courtyard eye-check; confirm freeze before any copper
- Passives / clocks / GNSS / remaining ICs still off-board
- P0 routing still awaits placement freeze + Fei confirm
