# M.2 standoff FP Viewer 3D — 2026-11-01

## Problem

Footprint Viewer / Footprint Editor 3D: copper pillar not on the land.

## Root cause

KiCad 3D **model +Y is opposite** footprint +Y for this Z-up Würth STEP.

| Footprint | Pad | Wrong offset | Correct model line |
|---|---|---|---|
| `Wuerth_WA-SMSI_9774025243R` (standalone) | (0,0) | any ±28.25 | local STEP **offset (0,0,0)** |
| `Wuerth_WA-SMSI_9774025243R_3D` (MH5_3D) | origin | ±28.25 | local STEP **offset (0,0,0)** |
| `TE_M.2_…` tip pad 9 | (0,**+28.25**) | offset **+28.25** (pillar flies to far side) | centered STEP **offset (0,-28.25,0)** rotate 0 |

Verified with `kicad-cli pcb render` (box AppImage 10.0.8): −28.25 seats on STANDOFF; +28.25 does not. `M2tip.step` (body baked at +28.25, offset 0) also misses the pad for the same Y-sign reason.

## Changes

1. **Standalone** `Wuerth_WA-SMSI_9774025243R.kicad_mod`: model → `${KIPRJMOD}/../lib/pascal.3dshapes/Wuerth_WA-SMSI_9774025243R.step` offset `(0 0 0)` (was `KICAD10_3DMODEL_DIR` Mounting_Wuerth).
2. **TE_M.2** library: second model restored for Footprint Viewer — same STEP, offset `(0 -28.25 0)`.
3. **`gen_pascal_lib.py`**: standalone local STEP; TE `extra_models` with Y=−28.25.
4. **`pcb_3d.py`**: `filter_board_models` strips Würth/977402 from `pascal:TE_M.2*` so board **J1303 stays socket-only**; board 3D pillar remains **MH5_3D**.
5. Board J1303 unchanged (TE socket model only). MH5_3D unchanged (offset 0).

## How to view

1. Footprint Editor → `pascal:TE_M.2_1-2199230-x_M-Key_Socket_H4.2mm` → 3D → Zoom to Fit: steel post on tip STANDOFF.
2. Footprint Editor → `pascal:Wuerth_WA-SMSI_9774025243R` → 3D: post on Ø5.3 pad at origin.
3. PCB: `pascal-sdr-min` → MH5_3D at tip (do not Update Footprint expecting Würth on J1303).

## Box review tree

`/workspace/pascal-sdr-3d/hardware/kicad/` (pretty + 3dshapes + fp-viewer renders).
