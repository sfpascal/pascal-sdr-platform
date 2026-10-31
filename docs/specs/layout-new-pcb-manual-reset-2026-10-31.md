# Layout: new PCB for manual reset (2026-10-31)

## Intent
Fei asked to roll the PCB back to **b6e7be9**, add a **new** PCB file in the KiCad project, and export footprints into it for **manual re-placement** (人工重设置).

## What changed
| Item | Result |
|------|--------|
| Backup (pre-change HEAD) | `D:\pascal-build\pcb\pascal-sdr-min.before-manual-reset-20261031-223946.kicad_pcb` (5021156 bytes) |
| Main board `pascal-sdr-min.kicad_pcb` | Restored to git blob **b6e7be9** (hash match=True, `9e81bd443745`) |
| New board | `pascal-sdr-min-layout2.kicad_pcb` (5017030 bytes) |
| Project register | `pascal-sdr-min.kicad_pro` → `boards` includes `pascal-sdr-min-layout2` |
| Schematic | Untouched (no sch diff since b6e7be9) |

## New board content
- Source: same component set / stackup / outline / netclasses / zones(outline) as **b6e7be9**
- Copper cleared: 92 segments + 1127 vias + 131 zone fills removed (zone outlines kept unfilled)
- Footprints: **1166** total
- Parked outside board (right of outline, by module columns): **1151**
- Left on board (MH/FID structural): **15** → FID1, FID10, FID2, FID3, FID4, FID5, FID6, FID7, FID8, FID9, MH1, MH2, MH3, MH4, MH5
- On-board refs after park: ['FID1', 'FID10', 'FID2', 'FID3', 'FID4', 'FID5', 'FID6', 'FID7', 'FID8', 'FID9', 'MH1', 'MH2', 'MH3', 'MH4', 'MH5']
- Tracks/vias after clear: **0** (seg=0, via=0)

## How to open & place (Fei)
1. If Pcbnew still has the old file open: **File → Revert** / close without saving unsaved edits, or close KiCad and reopen the project (discard in-memory park/clean state).
2. Open project `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pro`.
3. **Reference (b6e7be9 placement+copper):** open `pascal-sdr-min.kicad_pcb`.
4. **Manual re-layout:** open `pascal-sdr-min-layout2.kicad_pcb` (project boards name `pascal-sdr-min-layout2`).
5. Drag footprints from the right-side Dwgs module columns back onto the board.
6. Optional later: Tools → Update PCB from Schematic if the sch changes (none pending vs b6e7be9).

## Notes
- Local commit only; **do not push** until Fei asks.
- Later park/clean commits (b1b8c29, eba1573) remain in git history; only the main `.kicad_pcb` file content was reverted to b6e7be9.
- Asia/Shanghai box-local time of run: 2026-10-31 ~22:39.
