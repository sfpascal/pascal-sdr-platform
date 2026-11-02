# layout2 Fei asks — verification checklist (2026-11-03 Asia/Shanghai)

PCB only: `hardware/kicad/pascal-sdr-min/pascal-sdr-min-layout2.kicad_pcb`  
No new `.kicad_pro`. Local commits only.

## Summary

| # | Ask | Result | Evidence |
|---|-----|--------|----------|
| 1 | USB J0101/J0102 3D top-side flush, mouth at bottom Edge.Cuts | **PASS (transform)** / **PENDING visual** | offset `(0, 4.5, 1.25)` rotate `(180, 90, 0)`; Reload + 3D viewer confirm |
| 2 | GPPO brass STEP from datasheet / SolidWorks | **PARTIAL** | Datasheet brass solid STEP rewritten (19 674 B); SW2019 COM blocked on license/UI — see `_sw_build/README.md` |
| 3 | GPPO wired on layout2 + lib, EdgeNotch align | **PASS** | J1001–J1006, J1101, J1102 → `RF_GPPO_…JHD12….step`, offset `(0,0,0)` |
| 4 | Alps SKRTLAE010 official STEP for SW1201–03 | **FAIL (none retrieved)** | Alps STEP **members only**; Digi-Key / SnapEDA / UL need login (prior fetches HTML/`not_logged_in`). Still datasheet box 6257 B |
| 5 | FID one size smaller + temp top-left | **PASS** | `Fiducial_1mm_Mask2mm` → `Fiducial_0.75mm_Mask1.5mm`; XY grid below |
| 6 | Keys SW1201–03 spacing 1.5 mm | **PASS (mech)** | Center pitch **6.000**; body W 4.5 → clear **1.500**. F.Fab outline W 4.65 → Fab clear **1.350** |
| 7 | LED/LCD row: RG leftmost, 2 mm to SW1203, RG–RGB–RGB 2 mm | **PASS** | Fab edge clears all **2.000** (SW1203→D0115→D1202→D1201). No 2nd LCD panel on board |
| 8 | B2B clear of vertical edge shield | **PASS** | J1301/J1302 at x=72.2/137.8; pad-to-1.5 mm-shield clear **≈1.05 mm** each side |
| 9 | Vertical edge shield Y inset 8 mm, avoid MH | **PASS** | Zones/Cu X strips 1.5 mm; Y **[108.5, 188.5]** on board Y **[100.5, 196.5]** → inset **8.0** top & bottom |

## 1. USB 3D

| Ref | at | rot | offset | rotate |
|-----|----|-----|--------|--------|
| J0101 | 77.3, 194.2 | 180° | 0, 4.5, 1.25 | 180, 90, 0 |
| J0102 | 91.7, 194.2 | 180° | 0, 4.5, 1.25 | 180, 90, 0 |

Model: ATTEND 217B-BA08 lookalike as `USB_C_Receptacle_FIT_UT12113-1240H-7H.step`.  
Prior `(0,-4.5,-1.25)/(0,90,0)` left shells under the board; **Rx=180** + Y/Z sign flip seats top-side SMT. **Please Reload layout2 and confirm 3D.**

## 2–3. GPPO STEP

**Datasheet (`docs/datasheet/GPPO-JHD/GPPO-JHD12.pdf`):** Body Material **Brass**, Gold plating; body **3×3**, length **5.6**, overhang **1.4**, notch **3.15×4.2**, pin Ø**0.3** / **1.4**.

**SolidWorks:** 2019 SP04 (`27.4.0.0072`) at `D:\Program Files\SOLIDWORKS Corp\SOLIDWORKS\`. Scripts in `pascal.3dshapes/_sw_build/`. COM `SldWorks.Application.27` **hangs** at splash/license from agent Shell — parent must run `build_gppo.ps1` in an interactive SW session to replace STEP with native SW AP214 + Brass material.

**Interim STEP:** brass-coloured datasheet solid (body + pin + mate collar), KiCad offset `(0,0,0)` for EdgeNotch origin (Y-flipped model space Y∈[−4.2,+1.4]).

**Refs:** J1001–J1006 (top edge), J1101 (75,100.5), J1102 (135.5,196.5,180°).

## 4. Switch official 3D

- Product: https://tech.alpsalpine.com/e/products/detail/SKRTLAE010/ (3D CAD STEP = members)
- Digi-Key models page lists STEP but guest/login wall
- SnapMagic / Ultra Librarian / CSE: no anonymous file
- **Keep** `SW_Push_…SKRTLAE010.step` box until Fei drops an official file on the same path

## 5. Fiducials

| Ref | Old XY | New XY |
|-----|--------|--------|
| FID1 | 84.500, 144.000 | **70.000, 107.000** |
| FID2 | 138.048, 132.546 | **73.500, 107.000** |
| FID3 | 103.798, 190.296 | **77.000, 107.000** |
| FID4 | 70.500, 192.000 | **80.500, 107.000** |
| FID5 | 99.500, 185.125 | **84.000, 107.000** |
| FID6 | 68.500, 133.000 | **70.000, 110.500** |
| FID7 | 99.015, 129.655 | **73.500, 110.500** |
| FID8 | 91.455, 163.436 | **77.000, 110.500** |
| FID9 | 119.240, 108.892 | **80.500, 110.500** |
| FID10 | 124.420, 120.000 | **84.000, 110.500** |

Old fp `Fiducial_1mm_Mask2mm` → new `Fiducial_0.75mm_Mask1.5mm` (pad 0.75 / mask 1.5). Temp park for routing; Fei will re-place.

## 6–9. Spacing / shield (measured)

- SW1201–03 centers: **104.04 / 110.04 / 116.04**, pitch **6.0** → mech clear **1.5**
- D0115 / D1202 / D1201 Fab clears to neighbours: **2.000** each; SW1203→D0115 Fab clear **2.000**
- Edge shield: F.Cu/B.Cu zones **X[63.975,65.475]** & **[144.525,146.025]**, **Y[108.5,188.5]** (8 mm inset)
- B2B pad clear to shield inner: **≈1.05 mm** (J1301 left, J1302 right)

## Commits (local)

- `cadb6f6` USB Rx=180 transform (+ FID doc draft)
- `44fd589` FID shrink + TL park
- *(this)* checklist note + GPPO brass interim STEP + SW build blocker README

## GPPO native SolidWorks STEP (2026-11-03 Asia/Shanghai)

- **Status: PASS** — exported from SolidWorks Premium 2019 SP4.0 (Rev 27.4.0) via COM `GetObject` attach to already-open instance (PID was 10564); PowerShell `New-Object`/`GetActiveObject` fails with `TYPE_E_ELEMENTNOTFOUND` — use `cscript` + VBS `GetObject`.
- STEP path: `hardware/kicad/lib/pascal.3dshapes/RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm.step`
- Size: **16003 B** (native AP203); previous handbook rewrite backup `*.step.bak-handbook-20261103` was 19674 B
- SLDPRT: `hardware/kicad/lib/pascal.3dshapes/_sw_build/GPPO_JHD12_EdgeNotch.SLDPRT` (~65 KB)
- Geometry: body X±1.5 / Y[-4.2,+1.4] / Z±1.5 mm + center pin dia 0.3 to Y=-5.6 (approx datasheet); Brass material attempted
- layout2 J1001–J1006 / J1101 / J1102 still bound to that STEP at offset `(xyz 0 0 0)` — no PCB edit needed this step
- Runner scripts: `_sw_build/build_gppo_run.vbs` (build), `_sw_build/export_step.vbs` (STEP export). Log: `_sw_build/sw_ps.log`
- **Fei: Reload layout2 3D** to pick up the new STEP file

