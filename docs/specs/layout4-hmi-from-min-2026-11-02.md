# layout4 HMI from pascal-sdr-min (2026-11-02)

> **Authority:** Fei t116u — regenerate `pascal-sdr-min-layout4` from HMI placement in `pascal-sdr-min.kicad_pcb`
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min-layout4.kicad_pcb`
> **Source:** `pascal-sdr-min.kicad_pcb` (map `x' = x - 141`, `y' = y - 148`)
> **Backup:** `D:\pascal-build\pcb\pascal-sdr-min-layout4.before-hmi-from-min-20261102-113522.kicad_pcb`
> **Status:** EXECUTED + self-check PASS — local only, **not pushed**
> **Time:** 2026-11-02 11:36:59 Asia/Shanghai

## 0. One-liner

`layout4` now carries Fei HMI set 1–7 from `pascal-sdr-min` (LEDs / AMOLED FPC / keys / USB / B2B / fan / M.2+standoff3D / RF / MH / FID / vertical-edge GND+keepout+stitch). Non-HMI modules left off for hand place. SW1201 X corrected to restore 6.0 mm key pitch.

## 1. Transform / outline

| Item | Value |
|------|-------|
| min Edge.Cuts | (100,100)–(182,196), center (141,148) |
| layout4 Edge.Cuts | (-41.025,-48.025)–(41.025,48.025) |
| map | `x' = x - 141`, `y' = y - 148` |
| Stackup | 10L inherited (unchanged) |

## 2. Placed HMI (22)

### 1 LEDs + AMOLED FPC
| Ref | X | Y | Rot | Layer | Footprint |
|-----|---|---|-----|-------|-----------|
| `D0115` | 26.250 | 45.955 | 0.0 | F.Cu | `pascal:LED_Kingbright_APHB1608_1.6x0.8mm` |
| `D1201` | 22.160 | 45.955 | 0.0 | F.Cu | `pascal:LED_SK6805-1515_1.5x1.5mm` |
| `D1202` | 18.070 | 45.955 | 0.0 | F.Cu | `pascal:LED_SK6805-1515_1.5x1.5mm` |
| `J1201` | 22.160 | 42.300 | 0.0 | F.Cu | `pascal:JST_33FXZT-SM1-GAN-TF` |

### 2 Buttons (6.0 mm pitch)
| Ref | X | Y | Rot | Layer | Footprint |
|-----|---|---|-----|-------|-----------|
| `SW1201` | -0.960 | 45.650 | 0.0 | F.Cu | `Button_Switch_SMD:SW_Push_1P1T-MP_NO_Horizontal_Alps_SKRTLAE010` |
| `SW1202` | 5.040 | 45.650 | 0.0 | F.Cu | `Button_Switch_SMD:SW_Push_1P1T-MP_NO_Horizontal_Alps_SKRTLAE010` |
| `SW1203` | 11.040 | 45.650 | 0.0 | F.Cu | `Button_Switch_SMD:SW_Push_1P1T-MP_NO_Horizontal_Alps_SKRTLAE010` |

### 3 USB / B2B / Fan / M.2
| Ref | X | Y | Rot | Layer | Footprint |
|-----|---|---|-----|-------|-----------|
| `J0101` | -29.000 | 45.700 | 180.0 | F.Cu | `pascal:USB_C_Receptacle_FIT_UT12113-1240H-7H` |
| `J0102` | -16.000 | 45.700 | 180.0 | F.Cu | `pascal:USB_C_Receptacle_FIT_UT12113-1240H-7H` |
| `J1301` | -34.500 | 10.000 | 90.0 | B.Cu | `pascal:Hirose_FX23L-60S-0.5SV` |
| `J1302` | 34.500 | 10.000 | 90.0 | B.Cu | `pascal:Hirose_FX23L-60S-0.5SV` |
| `J1202` | -37.500 | -27.700 | 90.0 | F.Cu | `pascal:ACES_50207-004_1x04_P0.80mm_Vertical` |
| `J1303` | 16.195 | 12.950 | 90.0 | B.Cu | `pascal:TE_M.2_1-2199230-x_M-Key_Socket_H4.2mm` |
| `MH5_3D` | -12.055 | 12.950 | 90.0 | B.Cu | `pascal:Wuerth_WA-SMSI_9774025243R_3D` |

### 4 RF seats
| Ref | X | Y | Rot | Layer | Footprint |
|-----|---|---|-----|-------|-----------|
| `J1001` | 20.000 | -48.000 | 0.0 | F.Cu | `pascal:RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm` |
| `J1002` | 30.000 | -48.000 | 0.0 | F.Cu | `pascal:RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm` |
| `J1003` | -20.000 | -48.000 | 0.0 | F.Cu | `pascal:RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm` |
| `J1004` | -10.000 | -48.000 | 0.0 | F.Cu | `pascal:RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm` |
| `J1005` | 0.000 | -48.000 | 0.0 | F.Cu | `pascal:RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm` |
| `J1006` | 10.000 | -48.000 | 0.0 | F.Cu | `pascal:RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm` |
| `J1101` | -30.000 | -48.000 | 0.0 | F.Cu | `pascal:RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm` |
| `J1102` | 30.500 | 48.000 | 180.0 | F.Cu | `pascal:RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm` |

### 5–6 MH + FID
Present: FID1, FID10, FID2, FID3, FID4, FID5, FID6, FID7, FID8, FID9, MH1, MH2, MH3, MH4, MH5_3D — positions match min transform (MH5_3D added with M.2 tip).

## 3. Vertical edge shield (category 7)

| Feature | Spec / result |
|---------|----------------|
| Open window | 1.5 mm from left/right Edge.Cuts |
| Copper | GND `EDGE_SHIELD_LEFT/RIGHT_F/B` on F.Cu + B.Cu |
| Keepout | `EDGE_KEEPOUT_LEFT/RIGHT` on F.Cu+B.Cu — tracks/pads/footprints blocked; vias + copperpour allowed |
| Via stitch | 36 × Ø0.45/0.2 GND, inset ~0.725 mm, pitch ~2.5 mm |
| Zones seen | [('EDGE_SHIELD_RIGHT_F', 'F.Cu', False), ('EDGE_SHIELD_LEFT_F', 'F.Cu', False), ('EDGE_KEEPOUT_RIGHT', 'multi', True), ('EDGE_KEEPOUT_LEFT', 'multi', True), ('EDGE_SHIELD_RIGHT_B', 'B.Cu', False), ('EDGE_SHIELD_LEFT_B', 'B.Cu', False)] |

## 4. Self-check checklist

| Check | Result |
|-------|--------|
| HMI 1–4 placed | **PASS** 22/22 |
| HMI–HMI hard pad overlap | **PASS** none (structural accept: MH5_3D ∩ J1303 courtyard) |
| Courtyard soft | J1102↔J1201 / J1102↔D0115 (same as min edge GPPO vs HMI bay) |
| SW pitch | **PASS** 6.0 / 6.0 mm |
| MH1–4 + FID1–10 | **PASS** |
| Edge.Cuts closed | **PASS** bbox (-41.025, -48.025, 41.025, 48.025) |
| Edge shield Cu+KO+vias | **PASS** 6 named EDGE_* zones, 36 board vias |
| J1303 + MH5_3D | **PASS** B.Cu |
| RF seats present | **PASS** 8× GPPO |
| Bytes | 279135 |

Assembly CSV: `hardware/kicad/pascal-sdr-min/assembly/fp-positions-layout4-hmi-20261102.csv`

## 5. How to open (Fei)

1. Open `pascal-sdr-min.kicad_pro` (boards include both `pascal-sdr-min` and `pascal-sdr-min-layout4`).
2. Open board **`pascal-sdr-min-layout4`** / Reload if already open.
3. Confirm HMI at edges, M.2 on B.Cu with MH5_3D tip, left/right shield vias.
4. Hand-place remaining modules; use **Update PCB from Schematic** when pulling the rest.
5. Not a copper GO / placement freeze.

## 6. Gates

| Gate | Status |
|------|--------|
| layout4 HMI categories 1–7 | **DONE** |
| Non-HMI place | hand (Fei) |
| P0 / copper GO | **NO-GO** (unchanged) |
| Push | **not done** |
