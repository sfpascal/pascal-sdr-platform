# Layout: new blank 10-layer PCB for hand place/route (2026-10-31)

## Intent
Fei: layout2 parts already moved aside; **regenerate a new empty PCB**, 10 layers, structure same as original, placed in canvas center, empty for hand routing.

## File
| Item | Value |
|------|-------|
| New board | `hardware/kicad/pascal-sdr-min/pascal-sdr-min-layout3.kicad_pcb` |
| Structure source | `pascal-sdr-min.kicad_pcb` (b6e7be9-era 10L stackup/rules/outline) |
| layout2 | **untouched** (Fei hand moves preserved; not part of this commit) |
| Project | registered in `pascal-sdr-min.kicad_pro` → boards `pascal-sdr-min-layout3` |
| Orphan `.kicad_pro` | removed `pascal-sdr-min-layout2.kicad_pro` = True |
| Backup of prior L3 | D:\pascal-build\pcb\pascal-sdr-min-layout3.before-regen-20261101-001744.kicad_pcb |

## Board content (empty)
- Copper layers (signal): **10** → F.Cu, In1.Cu, In2.Cu, In3.Cu, In4.Cu, In5.Cu, In6.Cu, In7.Cu, In8.Cu, B.Cu
- Stackup / setup inherited from main copy
- Edge.Cuts outline: bbox after center ≈ (-41.025,-48.025)–(41.025,48.025); center ≈ (0.000,0.000)
- Footprints: **15** mechanical only → FID1, FID10, FID2, FID3, FID4, FID5, FID6, FID7, FID8, FID9, MH1, MH2, MH3, MH4, MH5
- Tracks / vias / zones: sexpr via=0 segment=0 zone=0
- Non-edge drawings stripped for a clean canvas (4 removed)
- **No** parked footprint columns

## How to open (Fei)
1. Open `pascal-sdr-min.kicad_pro` (main project only).
2. Open board **`pascal-sdr-min-layout3`** / `pascal-sdr-min-layout3.kicad_pcb`.
3. If an old tab is open: **Revert** or reopen so you see the blank centered board.
4. Hand-place: **Tools → Update PCB from Schematic** when ready to pull footprints, or copy/place from layout2 as needed.
5. layout2 remains available for reference / parts already moved.

## Notes
- Local commit only; **do not push** until Fei asks.
- Asia/Shanghai local time of run: 2026-11-01 00:17.
