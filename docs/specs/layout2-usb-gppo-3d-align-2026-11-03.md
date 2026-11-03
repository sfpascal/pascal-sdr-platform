# layout2 USB + GPPO 3D align — 2026-11-03

Asia/Shanghai. Board: `pascal-sdr-min-layout2.kicad_pcb` only. Local commit; no push. No new `.kicad_pro`.

## Fei ask
Screenshot red boxes: top GPPO row hanging off north; bottom-left USB mouths inward / shells off pads; bottom-right GPPO hanging off south.

## Root cause (verified via `kicad-cli pcb export glb` mesh AABBs)

### GPPO (`RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm.step`)
CadQuery STEP CARTESIAN_POINT Y is `[-1.55,+5.6]` (mate off-board … pin into board), but KiCad import presents the solid with **Y flipped** (`board-local Y [-5.60,+1.55]` at identity). With prior `(offset 0,0,0)(rotate 0,0,0)` the mating body sat ~5.6 mm off the Edge.Cuts U-notch and the pin missed the SMT pad.

**Fix:** board + library model `rotate (0 0 180)` (Rz), offset `(0 0 0)`. After fix GLB: overhang 1.55 mm, into-board 5.60 mm for J1001–06 / J1101 / J1102 — PASS.

Also cleaned orphaned `scale`/`rotate` fragments and broken model path in the `.kicad_mod`.

### USB (`USB_C_Receptacle_FIT_UT12113-1240H-7H` / ATTEND 217B-BA08 STEP)
1. Footprint convention is **mating face toward +Y**. Instances were at **rot 180** on the bottom edge, so pads/silk had the mouth facing **into** the board while Edge.Cuts is at Y=196.5 — proven wrong vs edge access (mouth was at board Y≈185.8).
2. Prior 3D `(0, 4.5, 1.25)+(180,90,0)` did not seat on the fab box after the placement fix.

**Fix:**
| Ref | at (mm) | rot | 3D offset | 3D rotate |
|-----|---------|-----|-----------|-----------|
| J0101 | 77.3, **188.14** | **0** | **(0, -1.23, 1.80)** | **(180, 90, 0)** |
| J0102 | 91.7, **188.14** | **0** | same | same |

`188.14 = 196.5 − 8.36` (fab mouth at local +Y). GLB after fix: mouth at board Y=196.50, depth 10.17 mm into board, shell Hmin on board top — PASS.

## Verification
- `kicad-cli` 10.0.8 AppImage: `pcb export glb --component-filter J0101,J0102,J1001-06,J1101,J1102 --include-pads --include-silkscreen`
- Per-ref world AABB checks all PASS (see agent run). Preview: box `/workspace/usb-gppo-fix/after2_top.png`.

## Caveats
- ATTEND STEP is a lookalike for FIT 1240H; shell height span ~4.8 mm vs datasheet 4.20 — visual only.
- GPPO STEP remains handbook/CadQuery approx, not vendor OEM.
- USB A1/B12 left-right swap vs previous rot-180 placement (layout2 still largely unrouted).
