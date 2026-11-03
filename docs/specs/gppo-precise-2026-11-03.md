# GPPO precise STEP + Edge.Cuts notches (2026-11-03)

Asia/Shanghai. Board: `pascal-sdr-min-layout2.kicad_pcb` only. Local commit; no push.

## Ask from Fei
- Prior SW-native / brick STEP too coarse — need handbook-accurate arcs, bores, flats.
- Board edge at GPPO sites looked solid (mouth closed); notches must be real Edge.Cuts voids.

## Precise STEP (CadQuery / OCCT)

| Item | Value |
|------|-------|
| File | `hardware/kicad/lib/pascal.3dshapes/RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm.step` |
| Size | 93140 B |
| Script | `hardware/kicad/lib/pascal.3dshapes/_sw_build/make_gppo_precise.py` |
| Backup of prior SW-native | `*.step.bak-sw-native-20261103` (16003 B, untracked) |

Handbook-driven features (approx JHD12 end-launch, brass look in 3D):

- Body length 5.6 mm (Y −1.4 off-board … +4.2 on-board); width 3.0; height 3.0
- Mating dome Ø4 arc top; bottom flat 2.6 with R0.3 corners
- Side tabs ~0.18 thick, 0.3 below shoulder
- Face lip recess + mating bore (Ø~2.7 lip / Ø2.0 cavity)
- Center interface pin Ø0.3; PCB signal strip 0.4 × to Y=5.6
- KiCad offset `(0,0,0)` — model origin at edge / footprint origin

Not vendor OEM CAD — geometric approx from datasheet dims for visual / fit check.

## Edge.Cuts before → after

Backup: `pascal-sdr-min-layout2.kicad_pcb.bak-edgecuts-20261103073146`

| | Before | After |
|--|--------|-------|
| Edge.Cuts `gr_line` | 20 | 36 |
| Vertical ~4.2 mm notch walls | 0 | 16 (8 connectors × 2) |
| Horizontal ~3.15 mm notch backs | (mouths closed on outline) | 8 |

U-notch 3.15 × 4.2 mm; mouths open (no closed Edge.Cuts chord across mouth):

| Ref | at | Notch |
|-----|-----|-------|
| J1101 | (75, 100.5) | Y 100.5→104.7, X 73.425–76.575 |
| J1003 | (85, 100.5) | same pattern |
| J1004 | (95, 100.5) | |
| J1005 | (105, 100.5) | |
| J1006 | (115, 100.5) | |
| J1001 | (125, 100.5) | |
| J1002 | (135, 100.5) | |
| J1102 | (135.5, 196.5) rot 180 | mouth X 133.925–137.075, back Y 192.3 |

## Footprint 3D bind (unchanged path)

All of J1001–J1006, J1101, J1102:

```
(model "${KIPRJMOD}/../lib/pascal.3dshapes/RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm.step"
  (offset (xyz 0 0 0))
  (scale  (xyz 1 1 1))
  (rotate (xyz 0 0 0)))
```

## Fei check

1. Reload `pascal-sdr-min-layout2` in KiCad.
2. 3D: GPPO should show dome arc, bore/pin, tabs — not a brick.
3. Board edge: eight U-notches empty (FR4 cut out), not filled solid under the connectors.
4. If STEP looks stale, clear KiCad 3D cache / force reload model.

## Out of scope

- Vendor original STEP (still unavailable without login)
- Push to origin
- Copper / routing GO changes


## Appearance (Fei 金色)

Body is copper hardware — STEP must carry gold/brass `COLOUR_RGB(0.86, 0.58, 0.22)` so KiCad 3D shows 金色, not default grey plastic. Export via CadQuery Assembly color (see `_sw_build/make_gppo_precise.py`).
