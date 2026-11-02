# layout2 fiducials — temp shrink + top-left park (2026-11-03)

PCB: `pascal-sdr-min-layout2.kicad_pcb` only. Fei: re-adjust after routing.

## Change

| | Old | New |
|--|-----|-----|
| Footprint | `Fiducial:Fiducial_1mm_Mask2mm` | `Fiducial:Fiducial_0.75mm_Mask1.5mm` (one size smaller, same 2× mask ratio) |
| Pad / mask | 1.0 / 2.0 (margin 0.5) | 0.75 / 1.5 (margin 0.375) |

## Positions (temporary top-left cluster)

Board Edge.Cuts ≈ (64,100.5)–(146,196.5). Parked inset ~6 mm from TL corner, 5×2 grid @ 3.5 mm pitch.

| Ref | Old XY | New XY |
|-----|--------|--------|
| FID1 | 84.500, 144.000 | 70.000, 107.000 |
| FID2 | 138.048, 132.546 | 73.500, 107.000 |
| FID3 | 103.798, 190.296 | 77.000, 107.000 |
| FID4 | 70.500, 192.000 | 80.500, 107.000 |
| FID5 | 99.500, 185.125 | 84.000, 107.000 |
| FID6 | 68.500, 133.000 | 70.000, 110.500 |
| FID7 | 99.015, 129.655 | 73.500, 110.500 |
| FID8 | 91.455, 163.436 | 77.000, 110.500 |
| FID9 | 119.240, 108.892 | 80.500, 110.500 |
| FID10 | 124.420, 120.000 | 84.000, 110.500 |
