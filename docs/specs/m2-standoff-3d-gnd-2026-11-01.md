# M.2 standoff 3D + GND — 2026-11-01

## Root cause (3D missing Würth)

1. **Board J1303** had a **corrupt 3D model block**: only orphan `(scale)/(rotate)` after `(embedded_fonts no)` — **no** `(model "…")` for TE or Würth, so PCB 3D showed neither.
2. Library FP used `${KIPRJMOD}/../lib/pascal.3dshapes/Wuerth_…step`. Prefer **`${KICAD10_3DMODEL_DIR}/Mounting_Wuerth.3dshapes/Mounting_Wuerth_WA-SMSI-M2_H2.5mm_9774025243.step`** (KiCad 10 stock).
3. Standoff body is at **footprint Y = +28.25 mm** — use **Zoom to Fit**.

## Fix

- TE_M.2 second model → KiCad stock Mounting_Wuerth …9774025243, offset `(0, 28.25, 0)`.
- Local mirror: `pascal.3dshapes/Wuerth_WA-SMSI_9774025243R.step`.
- `pcb_3d.py` rewrote J1303 models.
- Standoff land pad number **`9`** (=GND on `Bus_M.2_Socket_M`); silk still says STANDOFF.

## Verify in Footprint Editor 3D

1. Open `pascal-sdr-min.kicad_pro`.
2. Footprint Editor → `pascal:TE_M.2_1-2199230-x_M-Key_Socket_H4.2mm`.
3. 3D view → **Zoom to Fit** — spacer at +Y module tip.
4. Properties → 3D Models: TE + Mounting_Wuerth both shown.
