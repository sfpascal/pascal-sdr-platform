# assembly sync — USB/GPPO 3D + USB place (2026-11-03)

Board: `pascal-sdr-min-layout2.kicad_pcb`.

## USB J0101 / J0102
Placement changed so mating face faces bottom Edge.Cuts (footprint +Y = mouth):

| Ref | X | Y | Rot |
|-----|---|---|-----|
| J0101 | 77.3 | 188.14 | 0 |
| J0102 | 91.7 | 188.14 | 0 |

Prior: Y=194.2, Rot=180 (mouth faced into board).

3D: offset `(0, -1.23, 1.80)`, rotate `(180, 90, 0)`.

## GPPO J1001–J1006 / J1101 / J1102
Footprint XY/rot unchanged. 3D only: rotate `(0, 0, 180)`, offset `(0,0,0)`.
