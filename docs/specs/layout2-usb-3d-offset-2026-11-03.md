# layout2 USB 3D offset — 2026-11-03

PCB: `hardware/kicad/pascal-sdr-min/pascal-sdr-min-layout2.kicad_pcb`  
Refs: **J0101**, **J0102** (`pascal:USB_C_Receptacle_FIT_UT12113-1240H-7H`)  
Model: `pascal.3dshapes/USB_C_Receptacle_FIT_UT12113-1240H-7H.step` (= ATTEND 217B-BA08 lookalike)

## Footprint placement (unchanged)

| Ref | at (mm) | rot |
|-----|---------|-----|
| J0101 | 77.3, 194.2 | 180° |
| J0102 | 91.7, 194.2 | 180° |

Edge.Cuts bottom Y = **196.5**. Local −Y is toward the edge in the footprint file; with rot 180° pads map correctly onto the board.

## Old vs new 3D transform

| | offset (xyz mm) | rotate (xyz °) | scale |
|--|-----------------|----------------|-------|
| **Old** | 0, 2.26, 3.03 | 0, 90, 0 | 1,1,1 |
| **New** | 0, **−4.5**, **−1.25** | 0, 90, 0 | 1,1,1 |

Also cleaned orphan `(scale)/(rotate)` siblings after `(embedded_fonts no)` in `pascal.pretty` USB footprint (same class of parse hazard as layout2 orphan fix).

## Error hypothesis (verified)

For a **180°** footprint, KiCad’s 3D/STEP placement effectively maps model local Y as `pcb_y ≈ at_y + model_y` (board Y-up flip + footprint rotation), while copper pads use `pcb_y ≈ at_y − local_y`.  

With the old offset, kicad-cli STEP export measured both shells at **PCB Y ≈ [193.4, 203.6]** (~7.1 mm past Edge.Cuts) while pads/silk stayed on-board — matching Fei’s screenshot (shells floating outside the bottom edge).

Native ATTEND STEP after KiCad `Ry` (file `rotate Y=90` → matrix `Ry(−90)`): width on X (~9.4 mm), depth on Y (~10.18 mm). Retuning **offset Y** by about **−7.1 mm** (2.26 → −4.5) seats the shell on the fab strip; **offset Z −1.25** targets ATTEND C/H ≈ 1.78 mm above copper (lookalike vs FIT 1.60).

## Verification (box KiCad AppImage 10.0.8 `kicad-cli pcb export step`)

After new offset, single-ref probe at J0101 pose:

- X center **77.30** (pads aligned)
- PCB Y **[186.65, 196.83]** — **+0.33 mm** past Edge.Cuts (mouth at edge, body on board)
- Z **[−1.44, 3.40]** with oz=−1.25 (mid-mount straddle)

## Files touched

- `pascal-sdr-min-layout2.kicad_pcb` — J0101/J0102 model offset
- `pascal.pretty/USB_C_Receptacle_FIT_UT12113-1240H-7H.kicad_mod` — same offset + orphan cleanup

## PASS criteria

- Shell sits on silk/pads, not floating off-board
- Receptacle opening at bottom Edge.Cuts
- Board still loadable (no orphan scale/rotate)
