# layout2 orphan 3D scale/rotate fix (2026-11-02)

## Symptom
Opening `pascal-sdr-min-layout2.kicad_pcb` failed with:
`Unexpected 'scale' at line 1549` (footprint keyword expected).

## Cause
After `(embedded_fonts no)`, some footprints had orphaned 3D fragments
`(scale)/(rotate)` plus dangling model closers, without a preceding
`(model "...")` / `(offset ...)`. Likely left by a prior 3D model replace
that stripped the model path line but kept scale/rotate.

## Fix
Script: `_tmp/fix_orphan_3d_scale_rotate.py`
- Removed orphan scale/rotate (+ dangling `)`) after `embedded_fonts`.
- Kept every legitimate `(model ...)` block intact.
- Backup: `pascal-sdr-min-layout2.kicad_pcb.bak-orphan-3d-20261102`

## Cleaned refs (8 sites, 15 orphan blocks)
- J1102, J1101 — GPPO edge
- J0101, J0102 — USB-C
- SW1201, SW1202, SW1203 — Alps push
- J1201 — JST FXZT (1 orphan block; others had 2)

## Verify
- `(embedded_fonts no)` no longer followed by `(scale`
- model block count unchanged (21)
- sexpr paren depth balanced (final=0)
- No new `.kicad_pro` created; existing `pascal-sdr-min` project only.

