# layout4 Edge.Cuts continuous outline

Date: 2026-11-01T09:18:56 (Asia/Shanghai)

## Cause
`pascal-sdr-min-layout4.kicad_pcb` copied board-level Edge.Cuts from `pascal-sdr-min.kicad_pcb`, which leaves **~3.15 mm gaps** on the top/bottom edges for **GPPO edge-notch connectors**.

On the original board those gaps are closed by **8 footprints**:
`pascal:RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm` (J1001–J1006, J1101, J1102) that carry U-shaped Edge.Cuts.

layout4 is an empty hand-layout sheet (MH+FID only), so those footprints were omitted → top/bottom outline looked discontinuous. **Not a centering/transform bug.**

Gaps that were open (after centering to origin):
- Bottom y=-48: 7 gaps of 3.15 mm between the listed segments
- Top y=+48: 1 gap (30.425 → 33.575)

## Fix
Added 8 straight `gr_line` Edge.Cuts segments to close the notches into a continuous rectangular outline for empty-board hand work.

No push.
