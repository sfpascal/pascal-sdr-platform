# PCB probe trial placement — 2026-10-26

**Status:** DONE (placement only)  
**Authority:** Fei t40u confirmation package — F06 / F04 `bot尝试布线`  
**Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`  
**Tool:** `hardware/kicad/tools/place_probe_tps_f04_f06.py`  
**Backup:** `D:\pascal-build\pcb\pascal-sdr-min.before-probe-20261026-120413.kicad_pcb`  
**Coords JSON:** `D:\pascal-build\pcb\placements_probe_f04_f06.json`

## What moved

All five schematic probes were **missing from the PCB** and are now **NEW** on **B.Cu**, footprint `pascal:TestPoint_Pad_D0.5mm`. Nets assigned to match schematic. **No new tracks / vias / zone edits.** SYNCIN / JESD / LPDDR / RF / entry-power copper NO-GO flags were **not** lifted.

| Ref | Net | Anchor pad | Anchor XY (mm) | TP XY (mm) | Side | Dist (mm) |
|---|---|---|---|---|---|---|
| TP0962 | `/JSYNC.RX_SYNC_P` | U0901.M4 | 143.120, 123.100 | **144.120, 119.700** | B | 3.54 |
| TP0963 | `/JSYNC.RX_SYNC_N` | U0901.M3 | 142.320, 123.100 | **139.720, 126.100** | B | 3.97 |
| TP0964 | `/JSYNC.ORX_SYNC_P` | U0901.L4 | 143.120, 122.300 | **146.720, 122.300** | B | 3.60 |
| TP0965 | `/JSYNC.ORX_SYNC_N` | U0901.L3 | 142.320, 122.300 | **138.920, 119.700** | B | 4.28 |
| TP0463 | `/REFCLK.PS_REF_CLK` | U0501.R16 | 140.600, 146.800 | **142.400, 152.400** | B | 5.88 |

Placement rule: closest free cell within 6 mm (F06) / 8 mm (F04) of the target ball, same-side footprint courtyard clearance 0.10 mm. BGA ball AABBs of U0501/U0901 were **not** treated as blockers so under-BGA back-side probes can sit like existing TPs (`TP0561`, etc.).

## Residuals

1. **No stub / fanout route yet** from pad/via to TP — intentional. Final SYNCIN / PS_REF copper remains **NO-GO**; only pad placement for low-speed trial / probe access.
2. **TP0463** is ~5.9 mm from R16 (crowded under-BGA decap field on B.Cu: C0567/C0513/R0732…). Acceptable for COND probe placement; tighten after CY / decap park if needed.
3. **F06 COND** (per blocked-items doc): TP on PCB near U0901 — **met for placement**. CLOSE still needs P3–P5 bench PASS.
4. **F04 COND**: TP near U0501 ball — **met for placement** (not at crystal pin). CLOSE still needs ≤2.22 ns / DS925 bench.
5. **Re-open KiCad** on this board to see the five new footprints (file was writable; if Pcbnew was open elsewhere, reload from disk).
6. **Uncommitted** local change (per task: no commit unless asked).

## F05 / CY — not done this pass

- **F05** display Default trial route: **not started**. J1201 present; display-ish track count on board is separate work. Next: identify Default netclass display nets (QSPI/AMOLED to J1201), trial-route only Default class, keep high-speed freeze.
- **CY** non-HMI re-layout: **not started** (large scope; HMI fixed). Do after F02/F03 paper check + probe stub decision.

## Next recommended steps

1. Open board in Pcbnew → confirm five TPs visually near U0901 west / U0501 south-east under-BGA.
2. Optional short **trial stubs** (Default/low-speed only) pad→TP; still no SYNCIN final corridor commit.
3. F05 Default display trial if Fei still wants it this package.
4. F02/F03 paper archive checkboxes against official 2D/STEP already on disk.
