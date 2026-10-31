# U0306/U0309/U0310 LDO cluster thermal-window clear — 2026-10-31

> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`
> **Scope:** LDO island only. J1303 / HMI / MH / P0 copper untouched.
> **Backup:** `D:\pascal-build\pcb\pascal-sdr-min.before-u0306-ldo-cluster-20261031-105159.kicad_pcb` (pre-change) + later timestamped copies under the same folder.
> **Parent:** follows `layout-bothside-overlap-clear-2026-10-31.md` leftover #2.

## Goal
Clear mutual opposite-side thermal EP window overlaps among:
- `U0306` ADM7154 (B.Cu DFN-8 + ThermalBack)
- `U0309` / `U0310` NCV59744 (F.Cu QFN-20)
- `C0450` 3V6_PRE bulk (B.Cu 0603)

## Method
1. Spreading U0309/U0310 vertically was tried first but collided with `U0204` / `U0401` — abandoned.
2. Parked `U0312` SW to `(164.5, 135.75)`; **froze `U0306` at `(166.5, 140.0)` B.Cu** south of the U0310 body/EP so neither sits on the other's window.
3. Re-placed `C0450` to `(167.371, 149.517)` B.Cu off U0310's EP window (still near 3V6_PRE island).
4. Soft-nudged passives off new/residual windows; resolve loop **never moves** frozen U0306/09/10.
5. Left `U0312`↔`U0401` as **structural** thermal (huge LFCSP); do not chase by pushing U0312 into new hard pad/cy.

## Cluster thermal occupancy

| Owner | Before | After |
|---|---|---|
| U0306 | U0309, U0310 | *(clear)* |
| U0309 | J1303 | J1303 *(structural, unchanged)* |
| U0310 | C0450, U0306 | *(clear)* |

- Cluster mutual leftovers (U0306/09/10/C0450): **none**
- Full-board thermal unique FAIL: **21 → 20** (movable thermal **2 → 0**)
- Movable hard pad / courtyard after: **0 / 0**

## Key moves
- `U0306`: (166.794, 148.256) B → **(166.5, 140.0) B** (frozen)
- `C0450`: (167.084, 145.305) B → **(167.371, 149.517) B**
- `U0312`: (166.627, 139.953) B → **(164.5, 135.75) B** (room for U0306)
- `U0309` / `U0310`: **unchanged** at (165, 152) / (163.945, 145.195) F

## Leftovers / next
- **J1303** still structural on U0309 and other top PMICs — needs structure decision.
- **U0312** window still has **U0401** (structural).
- HMI locks / J1102↔MH4 / P0 copper unchanged.
- Please **Reload Pcbnew** and check U0306 south of U0310 + C0450 beside the LDO gap.

## Tooling
- `hardware/kicad/tools/layout_u0306_ldo_cluster_clear_20261031.py`
- Audit JSON: `D:/pascal-build/pcb/layout_bothside_final_audit_20261031.json`
