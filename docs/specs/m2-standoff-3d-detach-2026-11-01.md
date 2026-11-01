# M.2 standoff 3D — detach to pad-centered FP — 2026-11-01

## Why offset tweaks kept failing

KiCad `GetFootprintMatrix` for flipped footprints applies **Ry(180)·Rz(180) ⇒ (x,y,z)→(x,−y,−z)** after footprint rotation. Empirically:

| Board model offset | World dXY to STANDOFF pad | Post axis |
|--------------------|---------------------------|-----------|
| `(0, −28.25, 0)` + centered STEP | **0** | board normal |
| `(0, +28.25, 0)` | **56.5 mm** (off board) | board normal |
| M2tip body at `Y=+28.25`, offset 0 | **56.5 mm** | board normal |

So **98729a2’s `(0,−28.25,0)` was mathematically correct** on disk. Fei’s “刷新后还是不行” fits **Update Footprint from Library**: lib still had F.Cu tip offset `+28.25`, which overwrites the board instance back to the **56.5 mm wrong side**. Screenshot “sideways” was almost certainly the far-away vertical cylinder / view angle (rot `±90` would be needed for a true horizontal axis; file had `0 0 0`).

STEP itself is KiCad stock Z-up (md5 match); no rotate needed.

## Fix (survives Update Footprint on J1303)

1. **Remove** Würth `(model …)` from `TE_M.2_…` (lib + J1303). Copper STANDOFF pad#9 stays on J1303.
2. New **3D-only** footprint `pascal:Wuerth_WA-SMSI_9774025243R_3D` — no pads, model  
   `Wuerth_WA-SMSI_9774025243R.step` **offset/rotate `(0 0 0)`**.
3. Board instance **`MH5_3D`** on **B.Cu** at STANDOFF world **`(128.945, 160.95, 90)`** (= J1303 tip pad). pcbnew: `dXY fp→pad = 0`.

## Before → after (J1303)

```
- (model ".../Wuerth_WA-SMSI_9774025243R.step" (offset (xyz 0 -28.25 0)) … (rotate (xyz 0 0 0)))
+ (only TE socket model remains)
```

## Fei verify

1. Open **`hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`** (not layout4). **Close/reopen** if Update Footprint was used earlier.
2. Confirm footprint **MH5_3D** on tip; 3D → pillar on STANDOFF land, flange on B, post away from board.
3. Updating J1303 from library must **not** delete MH5_3D.

Local only — do not push.
