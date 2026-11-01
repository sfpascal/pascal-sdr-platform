# M.2 standoff 3D B.Cu offset frame — 2026-11-01

## Screenshot (after 1c1cbad)

Würth body floated **off the board** (opposite the STANDOFF land) and looked **sideways**. Silk/pad at tip OK.

## Root cause

Not a bad STEP axis and not “needs rotate 90°”.

1. Local STEP **md5 = KiCad stock** `Mounting_Wuerth_WA-SMSI-M2_H2.5mm_9774025243.step`. Cylinder axis = **Z** (flange Z=0, post +Z to 2.5, cosmetic NPTH boss to −1.4). Stock FP uses **rotate (0 0 0)**.
2. J1303 is **B.Cu / IsFlipped**, orient **90°**. Tip pad is stored at local **Y = −28.25** (mirrored).
3. 3D **model offsets are applied in that same stored local frame** (empirically: board XY of offset `(0, −28.25, 0)` == STANDOFF pad board XY).
4. Commit `1c1cbad` kept library-style offset **`+28.25`** on the board → model landed **~56 mm** on the far side of the origin (socket-rear / off-board). A far-away vertical cylinder reads as “漂着 / 横着” in the 3D view.

TE socket offset `(0, −2.5, 2.21)` + `rotate −90 X` stays as-is (Creo calibration); do **not** blindly mirror every model on flip.

## Fix

| Location | Wuerth transform |
|----------|------------------|
| Lib `TE_M.2_…kicad_mod` / `gen_pascal_lib.py` | path `…/Wuerth_WA-SMSI_9774025243R.step`, **offset (0, +28.25, 0)**, scale 1, **rotate (0 0 0)** |
| Board J1303 (B.Cu) | same path, **offset (0, −28.25, 0)**, scale 1, **rotate (0 0 0)** |
| `pcb_3d.py` | if `IsFlipped` and `TE_M.2*`, mirror **only** Würth offset XY when syncing from lib |

Verified with pcbnew: Wuerth model board XY == STANDOFF pad XY (delta 0).

## Verify

1. Close/reopen or Reload `pascal-sdr-min.kicad_pcb` (not layout4).
2. 3D → Zoom to J1303: steel post **on** STANDOFF circle, flange on B copper, post away from board.
3. Footprint Editor (F.Cu lib): tip at +Y with offset +28.25.

Local only — do not push.
