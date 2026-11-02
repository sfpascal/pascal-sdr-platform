# layout2 vertical edge shield — mask open + Cu to edge (2026-11-02)

Board: `hardware/kicad/pascal-sdr-min/pascal-sdr-min-layout2.kicad_pcb` only  
Scope: left + right **vertical** edges (竖边). Top/bottom edges not opened in this change.

## Owner asks
- t129u: vertical shield needs soldermask windows (gold plating / Al gasket), copper extend to board edge.
- t130u: vertical strips must stop **8 mm** short of top and bottom Edge.Cuts; keep clear of MH1–MH4 pads/courtyards.

## Geometry (A4-centered outline)
| Item | Value |
|------|-------|
| Edge.Cuts bbox | x=64..146, y=100.5..196.5 |
| TB inset | 8 mm → strip Y = **108.5 .. 188.5** |
| Strip width | **1.5 mm** |
| Left Cu/Mask | x=63.975..65.475 (0.025 past left edge) |
| Right Cu/Mask | x=144.525..146.025 (0.025 past right edge) |

MH1/MH2 at y=104.1 and MH3/MH4 at y=192.9 sit inside the top/bottom 8 mm bands, so the shortened strip clears pad R=2.2 and courtyard ~R=2.45.

## Before → after
| Check | Before | After |
|-------|--------|-------|
| EDGE_* zone Y | ~100.775..196.225 (full height) | **108.5..188.5** |
| Zone fill Cu → Edge.Cuts gap | **~0.5005 mm** | Zones cleared for refill; **F.Cu/B.Cu gr_rect** flush to/past edge |
| F.Mask / B.Mask gasket windows | **0** | **4** (L+R × F+B), continuous 1.5×80 mm |
| F.Cu / B.Cu gasket bars | 0 | **4** (L+R × F+B), same rects |
| Edge stitch vias | 36 (18+18) | **36 kept**, all inside strip Y; none in MH pads |
| Parts in 1.5 mm band | — | none |

## Implementation
1. Re-polygon `EDGE_SHIELD_{LEFT,RIGHT}_{F,B}` and `EDGE_KEEPOUT_{LEFT,RIGHT}` to the shortened strip; drop stale `filled_polygon` (refill in KiCad: Edit → Fill All Zones).
2. Add filled `gr_rect` on **F.Cu, B.Cu, F.Mask, B.Mask** (same coords as main-board gasket style) so bare Cu reaches Edge.Cuts for ENIG/gasket even before zone refill / despite `min_copper_edge_clearance` 0.3 mm in the shared project rules.
3. Do **not** edit `pascal-sdr-min.kicad_pcb`, `.kicad_pro`, or `.kicad_dru` in this change.
4. Backup: `pascal-sdr-min-layout2.kicad_pcb.bak-edge-shield-20261102-224154`

## Reload notes
- Reload layout2 in KiCad and **Fill All Zones** so EDGE_SHIELD_* pours refresh inside the new polygons.
- Cu gr_rects are board graphics (not net objects); they overlap the GND strip/vias so the etched bar is continuous to the outline.
- Top/bottom edges remain mask-covered for now (out of this ask).

## Verify
Scripted checks: zone Y/width, 8 Cu/Mask rects to edge, TB 8 mm clear, MH clearance, 36 vias in strip, no footprints in band — **PASS**.
