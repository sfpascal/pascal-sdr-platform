# layout2 USB 3D offset — 2026-11-03

PCB: `hardware/kicad/pascal-sdr-min/pascal-sdr-min-layout2.kicad_pcb`
Refs: **J0101**, **J0102** (`pascal:USB_C_Receptacle_FIT_UT12113-1240H-7H`)
Model: `pascal.3dshapes/USB_C_Receptacle_FIT_UT12113-1240H-7H.step` (= ATTEND 217B-BA08 lookalike)

## Footprint placement (unchanged)

| Ref | at (mm) | rot |
|-----|---------|-----|
| J0101 | 77.3, 194.2 | 180° |
| J0102 | 91.7, 194.2 | 180° |

Edge.Cuts bottom Y = **196.5**.

## 3D transform (current)

| | offset (xyz mm) | rotate (xyz °) | scale |
|--|-----------------|----------------|-------|
| **2026-11-03 a.m.** (Y seat only) | 0, −4.5, −1.25 | 0, 90, 0 | 1,1,1 |
| **Now (orient fix)** | 0, **+4.5**, **+1.25** | **180**, 90, 0 | 1,1,1 |

Fei reported shells hanging **below** the board with pins up after the Y-only retune. Added **Rx=180** and flipped offset Y/Z signs so the body sits on **F.Cu** (top-side SMT) with receptacle mouth at bottom Edge.Cuts. Model path normalized to `${KIPRJMOD}/../lib/pascal.3dshapes/...`.

## Files

- `pascal-sdr-min-layout2.kicad_pcb` — J0101/J0102 model transform
- `pascal.pretty/USB_C_Receptacle_FIT_UT12113-1240H-7H.kicad_mod` — same

## PASS criteria

- Shell on top copper / silk, not under the board
- Mouth at bottom Edge.Cuts
- Board loadable
