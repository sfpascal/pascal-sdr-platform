# M.2 standoff 3D position/side + silk cleanup — 2026-11-01

## Problem (user screenshot)

Würth `9774025243R` 3D sat near the M.2 **socket** (red box), not on the SMT land at module tip `(0, +28.25)`. Side/orientation also looked wrong vs J1303 on **B.Cu**. Crosshair silk on the land was clutter.

## Root cause

1. Second model used stock STEP at origin with KiCad offset `(0, 28.25, 0)`. That did not land on the tip pad in the viewer (and board fab still had legacy tip graphics at **−28.25** while the land was at **+28.25**).
2. Relying on a large Y offset is brittle; KLC prefers geometry already at the pad with offset 0.

## Fix

1. New STEP `pascal.3dshapes/Wuerth_WA-SMSI_9774025243R_M2tip.step` — stock Würth body **pre-translated Y+28.25** so the pillar origin sits on pad `9` / tip.
2. TE_M.2 second model:
   - path: `${KIPRJMOD}/../lib/pascal.3dshapes/Wuerth_WA-SMSI_9774025243R_M2tip.step`
   - **offset `(xyz 0 0 0)`**
   - **rotate `(xyz 0 0 0)`**
   - scale `(1 1 1)`
3. Z-up SMT (flange at copper, pillar +Z). Library defined on F.Cu; J1303 on B.Cu inherits the same local frame and KiCad mirrors the pair with the socket — standoff stays on the **socket copper side**.
4. Silk: removed crosshair (`+` lines); kept circular land + short `STANDOFF` text; dropped long helper strings.
5. Board J1303: model synced; fab tip Y −28.25 → +28.25 to match land.

## Verify

1. Footprint Editor → `pascal:TE_M.2_…` → 3D → Zoom to Fit: steel pillar on tip pad, same side as socket body.
2. PCB J1303 (B.Cu): Reload / Update Footprint from Library if silk still old; 3D pillar under the board on B with the socket.
