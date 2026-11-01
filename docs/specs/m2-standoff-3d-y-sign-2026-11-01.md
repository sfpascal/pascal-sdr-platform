# M.2 standoff 3D Y-sign fix — 2026-11-01

## Symptom (user screenshot after 03f19fa)

Copper STANDOFF pad at module tip OK (crosshair gone). Würth metal ring floated **past the socket** (opposite tip), looking reversed.

## Root cause

1. Pad / Fab tip is footprint **Y = +28.25**.
2. Tried stock STEP + KiCad offset `(0, +28.25, 0)` and pre-translated `…_M2tip.step` (geometry Y=+28.25, offset 0). **Both** placed the pillar on the **socket** side of the origin.
3. Empirically, for this Z-up KiCad Würth STEP, **3D model +Y maps opposite to footprint pad +Y**. Baking +28.25 into the STEP is the same sign error as a +28.25 offset.
4. TE socket STEP is unrelated (Creo axes + `rotate -90 X` + offset `(0,-2.5,2.21)`). J1303 on **B.Cu** mirrors with the footprint; wrong tip/socket placement was the Y sign, not a missing B-side flip.
5. `M2tip.step` did translate CARTESIAN_POINT Y to +28.25 correctly — the translation sign itself was the bug.

## Fix

Prefer **original centered** STEP + footprint offset (parent guidance):

```
(model ".../Wuerth_WA-SMSI_9774025243R.step"
  (offset (xyz 0 -28.25 0))
  (scale (xyz 1 1 1))
  (rotate (xyz 0 0 0)))
```

- Library: `pascal.pretty/TE_M.2_…kicad_mod`
- Generator: `gen_pascal_lib.py` `extra_models`
- Board J1303 synced with `pcb_3d.py`
- Flange at Z=0, post +Z (SMT copper side). No extra rotate for 正反 once XY is on the tip pad.

## Verify

1. Footprint Editor → TE_M.2 → 3D → Zoom to Fit: steel post **on** tip pad, same side as socket body.
2. PCB J1303 (B.Cu): Reload / Update Footprint from Library if needed; 3D post under board on B with socket, on tip land.
3. Read model lines: path `Wuerth_WA-SMSI_9774025243R.step`, offset Y **-28.25** (not M2tip / not +28.25).