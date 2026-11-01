# M.2 standoff 3D flip / tip-side fix — 2026-11-01

## Symptom

After commit `2b8f2f9` (offset `Y=-28.25`), Fei: 螺柱 3D 还是反的 / still inverted. Earlier shots also had 正反不对 (wrong end vs socket).

## Root cause (not a Z-flip of the STEP)

1. **J1303 is on B.Cu.** Connector pads were correctly Y-mirrored (even row ≈ `Y=-2.275`).
2. **STANDOFF land + tip Fab/CrtYd stayed at library `Y=+28.25`** — opposite the module/even-pad side. Hybrid module outline (`+1.75`…`+28.25`) made tip copper/graphics sit on the **socket-rear** end in board space.
3. Prior “STEP +Y opposite pad +Y” fix (`offset -28.25`) was chasing that inconsistency. Stock Würth STEP is fine: flange at **Z=0**, post **+Z** to 2.5, cosmetic NPTH boss to **Z=-1.4** (KiCad Mounting_Wuerth / rotate `0 0 0`). No X/Y 180° needed.

## Fix

| Item | Change |
|------|--------|
| Library `TE_M.2_…kicad_mod` | Wuerth model `offset (xyz 0 28.25 0)` (pad tip `+28.25`) |
| `gen_pascal_lib.py` `extra_models` | same `(0, 28.25, 0)` |
| Board J1303 (B.Cu) | STANDOFF pad + tip Fab/CrtYd/glue → **`Y=-28.25`** (same sign as even pads); model offset **`+28.25`** (library-local; B flip by KiCad) |
| Rotate / path | still `Wuerth_WA-SMSI_9774025243R.step`, rotate `(0 0 0)` |

No P0 copper net change beyond moving the already-GND pad#9 land to the mirrored tip.

## Verify

1. Pcbnew → J1303 → **Reload / Update Footprint from Library** if silk still stale; then 3D.
2. Standoff cylinder on **module tip** land (same side as even-row pads / SSD), flange on **B.Cu**, post away from board.
3. Footprint Editor (F.Cu lib): pillar on `+Y` tip with offset `+28.25`.

Local commit only — do not push.
