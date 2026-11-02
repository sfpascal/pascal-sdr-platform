# layout2 LED row — RG left + 2 mm gaps — 2026-11-03

Fei: 红绿lcd改为最左侧，距离最右侧开关2mm，然后是两个rgb lcd，之间距离2mm排列.

## Mapping (no separate LCD panel footprints on layout2)

| Fei term | Ref | Part | Role |
|----------|-----|------|------|
| 红绿lcd | **D0115** | Kingbright APHB1608CGKSURKC | bi-color R/G LED |
| rgb lcd | **D1202**, **D1201** | SK6805-1515 | RGB LEDs |
| 最右侧开关 | **SW1203** | Alps SKRTLAE010 | rightmost of SW1201–03 |

AMOLED remains **J1201** FPC only (no second panel body on board).

## Placement (F.Fab clear gap = 2.000 mm), Y unchanged 194.455

Left → right: `SW1203` —2mm— `D0115` —2mm— `D1202` —2mm— `D1201`

| Ref | old at (mm) | new at (mm) |
|-----|-------------|-------------|
| D0115 | 131.25, 194.455 | **121.34**, 194.455 |
| D1202 | 123.07, 194.455 | **125.09**, 194.455 |
| D1201 | 127.16, 194.455 | **128.79**, 194.455 |

Measured fab X edges / gaps after move:

- SW1203 fab right 118.290 → D0115 left 120.290 (**gap 2.000**)
- D0115 right 122.140 → D1202 left 124.140 (**gap 2.000**)
- D1202 right 125.840 → D1201 left 127.840 (**gap 2.000**)

Silk fonts not touched (remain 0.6 / 0.09 on HMI refs).
