# layout2 USB move + silk font shrink — 2026-11-02

Board: `pascal-sdr-min-layout2.kicad_pcb` only (per Fei: subsequent PCB edits stay on layout2).

## USB (J0101 / J0102)
- Fab body width 9.4 mm; clear gap set to **5.0 mm** → center pitch **14.4 mm** (was 13.0).
- Pair midpoint shifted **+2.0 mm** in X.
- Before: J0101=(-29.0, 45.7), J0102=(-16.0, 45.7), rot 180.
- After: J0101=(-27.7, 45.7), J0102=(-13.3, 45.7), rot 180.

## Silk / overlay text size
- All footprint `Reference` + `Value` fonts on layout2: **1.0×1.0 / 0.15 → 0.6×0.6 / 0.09** (72 fields).
- Policy: when more parts are placed onto layout2, shrink their refdes/value fonts the same way (`hardware/kicad/tools/shrink_layout2_refdes_font.py`).

## Not touched
- `pascal-sdr-min.kicad_pcb`
- Untracked `_tmp/`, `docs/datasheet/M.2/`, bak files
