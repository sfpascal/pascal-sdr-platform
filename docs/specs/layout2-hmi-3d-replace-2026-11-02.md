# layout2 HMI 3D replace — 2026-11-02

PCB scope: `hardware/kicad/pascal-sdr-min/pascal-sdr-min-layout2.kicad_pcb` only (+ shared `pascal.3dshapes` / footprints).

## Board frame note

After Fei A4 recenter, Edge.Cuts bbox ≈ `(64, 100.5)–(146, 196.5)`, **center `(105, 148.5)`** (A4 sheet center). Absolute footprint `at` coords moved with the board; **3D model offsets stay footprint-local** and are unaffected by the sheet translate.

HMI refs after recenter (approx):

| Ref | at (mm) |
|-----|---------|
| J1101 | 75, 100.5 |
| J1102 | 135.5, 196.5, 180° |
| J0101 | 77.3, 194.2, 180° |
| J0102 | 91.7, 194.2, 180° |
| SW1201/02/03 | 104.04 / 110.04 / 116.04, 194.15 |
| J1201 | 127.16, 190.8 |

## Summary

| Part | Ref | Model used | Source | Offset / rotate | Notes |
|------|-----|------------|--------|-----------------|-------|
| JST 33FXZT-SM1-GAN-TF | J1201 | `pascal.3dshapes/JST_33FXZT-SM1-GAN-TF.step` | Official JST STEP archived under `docs/datasheet/connectors/J1201/33FXZT-SM1-GAN-TF/` (JST FXZT product page) | `(xyz 1.2 0.185 0.75)` / `(0 0 0)` | STEP bbox X[-7.6,5.2] Y[-1.66,1.29] Z[-0.75,2.95]; shift to footprint centre and seat Z=0 |
| USB-C FIT UT12113-1240H-7H | J0101/J0102 | `USB_C_Receptacle_FIT_UT12113-1240H-7H.step` (= ATTEND `217B-BA08`) | ATTEND official 3D RAR https://www.attend.com.tw/data/download/file/217B-BA08.rar (also `docs/datasheet/USB-TYPE-C/217b-ba08_c_1.stp`) | `(xyz 0 2.26 3.03)` / `(0 90 0)` | **Not FIT PN.** Lookalike R/A SMD Type-C; ATTEND CH 1.78 mm vs FIT C/H 1.60 mm. FIT STEP still email-only |
| Alps SKRTLAE010 | SW1201/02/03 | datasheet box `SW_Push_…SKRTLAE010.step` | Alps/DigiKey/CSE advertise STEP; CF/login blocked automation | `(0 0 0)` / `(0 0 0)` | Official STEP not retrieved. Local `Button_Switch_SMD.pretty` + fp-lib-table override keeps pascal box on Update Footprint |
| GPPO-JHD12 | J1101/J1102 | datasheet box `RF_GPPO_…JHD12….step` | Gwave: datasheet PDF only, no public STEP (sales@gwavetech.com) | `(0 0 0)` | Envelope from GPPO-JHD12 F.Fab / DS (3×3×5.6) |
| AMOLED panel | — | none | `docs/datasheet/amoled/...` drawings/PDF only | — | LCD request covered by J1201 connector 3D; panel body 3D not found |

## Lib / board wiring

- `pascal.pretty` models updated for JST / USB / GPPO.
- `Button_Switch_SMD.pretty/SW_Push_1P1T-MP_NO_Horizontal_Alps_SKRTLAE010.kicad_mod` added; `fp-lib-table` lists it **before** `pascal`.
- Provenance copy: `pascal.3dshapes/USB_C_Receptacle_ATTEND_217B-BA08.step`.
- Silk fonts on these refs remain 0.6×0.6 / 0.09 (no shrink re-run needed).

## Blockers

1. Alps SKRTLAE010 official STEP — DigiKey/SnapEDA/UL/CSE gated.
2. FIT UT12113-1240H-7H official STEP — email request only; ATTEND lookalike used.
3. Gwave GPPO-JHD12 STEP — not published.
4. AMOLED glass/module STEP — not in repo / no clear public CAD.

## Follow-ups

- Reload layout2 → 3D viewer; tweak USB `(0 90 0)` / `(0 2.26 3.03)` if shell/mouth misaligned vs F.Fab.
- Drop official Alps/FIT/Gwave STEP onto the same filenames when available.
