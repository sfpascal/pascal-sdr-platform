# Layout: blank layout4 10L for hand place/route (2026-11-01)

## Intent
Fei: delete layout2 + layout3; create a **new empty PCB** on a fresh sheet using the **old outline dimensions** and **inner-layer structure** (10L stackup / layer setup / rules) from `pascal-sdr-min.kicad_pcb`, canvas-centered, empty copper for hand work.

## Deleted (backed up under D:\\pascal-build\\pcb\\)
| File | Notes |
|------|-------|
| `pascal-sdr-min-layout2.kicad_pcb` (+ .prl if present) | included Fei uncommitted hand moves; recoverable from backup |
| `pascal-sdr-min-layout3.kicad_pcb` (+ .prl if present) | prior blank board |
| orphan `.kicad_pro` for layout2/3 | none expected |

Backups: ["D:\\pascal-build\\pcb\\pascal-sdr-min-layout2.before-delete-20261101-091245.kicad_pcb", "D:\\pascal-build\\pcb\\pascal-sdr-min-layout3.before-delete-20261101-091245.kicad_pcb"]

Deleted names: ["pascal-sdr-min-layout2.kicad_pcb", "pascal-sdr-min-layout2.kicad_prl", "pascal-sdr-min-layout3.kicad_pcb", "pascal-sdr-min-layout3.kicad_prl"]

## New board
| Item | Value |
|------|-------|
| New board | `hardware/kicad/pascal-sdr-min/pascal-sdr-min-layout4.kicad_pcb` |
| Structure source | `pascal-sdr-min.kicad_pcb` (full copy then strip copper/parts) |
| Outline size preserved | **82.050 x 96.050 mm** (before 82.050 x 96.050) |
| Canvas center | �� (0.000,0.000) after translate |
| Project | `pascal-sdr-min.kicad_pro` boards → `pascal-sdr-min-layout4` only (no orphan .kicad_pro) |

## Board content (empty)
- Copper layers (signal): **10** → F.Cu, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, B.Cu
- Stackup / setup / netclasses inherited from main copy (same recipe as layout3)
- Edge.Cuts bbox after center ≈ (-41.025,-48.025)–(41.025,48.025)
- Footprints: **15** mechanical only → FID1, FID10, FID2, FID3, FID4, FID5, FID6, FID7, FID8, FID9, MH1, MH2, MH3, MH4, MH5
- Tracks / vias / zones: sexpr via=0 segment=0 zone=0
- Non-edge drawings stripped (4 removed)
- **No** parked footprint columns

## How to open (Fei)
1. Open `pascal-sdr-min.kicad_pro` (main project only).
2. Open board **`pascal-sdr-min-layout4`** / `pascal-sdr-min-layout4.kicad_pcb`.
3. If an old layout2/layout3 tab is open: close it (files deleted).
4. Hand-place: **Tools → Update PCB from Schematic** when ready to pull footprints.

- Orphan `pascal-sdr-min-layout4.kicad_pro` created by SaveBoard was deleted; only main `pascal-sdr-min.kicad_pro` remains.

## Notes
- Local commit only; **do not push** until Fei asks.
- Asia/Shanghai local time of run: 2026-11-01 09:12.
