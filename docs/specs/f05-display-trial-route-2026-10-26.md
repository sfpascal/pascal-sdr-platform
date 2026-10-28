# F05 显示 Default 试布 — 2026-10-26

**Status:** TRIAL DONE (partial)
**Authority:** Fei t40u `1.3 F05` bot尝试布线
**Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`
**Tool:** `hardware/kicad/tools/f05_display_trial_route.py`
**JSON:** `D:\pascal-build\pcb\placements_f05_display_trial.json`
**Backup:** `D:\pascal-build\pcb\pascal-sdr-min.before-f05-20261026-121621.kicad_pcb`
**Time:** 2026-10-26 12:16:21 Asia/Shanghai

## Scope / gates

- J1201 / J1202 **not moved** (HMI fixed).
- Display Default / low-speed CONDITIONAL GO trial only.
- **No** RF / JESD / LPDDR / SYNCIN / GTH / USB3 / PCIe final copper.
- Copper-GO / placement freeze / fab release **unchanged**.
- F05 SI CLOSE (40 MHz) still **OPEN** (`f05-display-dynamic-plan-2026-10-23.md`).

## Placement finding (why no mass R re-park)

- Board outline bottom ≈ **196.025 mm** — cannot park south of J1201.
- F.Cu within ~15 mm of J1201 is courtyard-saturated; coarse 2.05 mm grid found **0** free 0402 cells.
- Fine east band had only a single 0402-sized hole (already occupied by R1310).
- Therefore resistor re-park / Flip mass-move is **deferred to CY** (non-HMI re-layout), not forced this pass.

## What was routed

### Same-side F.Cu pairs

| Net | Status | A | B | Dist mm |
|---|---|---|---|---|
| `/M5_PERIPH/12_hmi/LCD_SDO` | ROUTED | J1201.13 | R1310.1 | 16.408 |
| `/LCD.D0` | ROUTED | J1201.14 | R1310.2 | 16.978 |
| `/M5_PERIPH/12_hmi/LCD_IM1` | ROUTED | J1201.26 | R1312.2 | 11.323 |

### Via + cross-side (R1305 pullup)

| Net | Status | Detail |
|---|---|---|
| `/M5_PERIPH/12_hmi/LCD_SWIRE_P` | VIA_ROUTED | J1201.9(F)-via@[161.317, 191.488]-R1305.2(B) dist=1.212 |

### Escape stubs (J1201 → +X on F.Cu)

| Net | Status | Pad | To |
|---|---|---|---|
| `/LCD.TE` | STUB | J1201.11 | [167.36, 191.25] |
| `/LCD.D1` | STUB | J1201.15 | [168.56, 191.25] |
| `/LCD.SCLK` | STUB | J1201.16 | [168.86, 189.35] |
| `/LCD.CSN` | STUB | J1201.17 | [169.16, 191.25] |
| `/LCD.D2` | STUB | J1201.18 | [169.46, 189.35] |
| `/LCD.D3` | STUB | J1201.19 | [169.76, 191.25] |
| `/LCD.RESET_N` | STUB | J1201.12 | [167.66, 189.35] |
| `/M5_PERIPH/12_hmi/LCD_OL_EN_P` | STUB | J1201.10 | [167.06, 189.35] |
| `/M5_PERIPH/12_hmi/LCD_IM0` | STUB | J1201.27 | [170.5, 191.25] |
| `/M5_PERIPH/12_hmi/LCD_SWIRE_P` | STUB | J1201.9 | [166.76, 191.25] |

## Left OPEN

- U0501 BGA signal escape for /LCD.* — not done
- End-to-end SoC↔J1201 QSPI — OPEN (corridor dense; CY first)
- R1307/R1308/R1309/R1311/R1313-15 re-park — deferred to CY
- F05 SI CLOSE (40 MHz / first-board) — OPEN
- New stubs may DRC against nearby courtyards — cleanup after reload

## Frozen / not touched

- J1201/J1202 positions
- RF/JESD/LPDDR/SYNCIN/GTH/USB3/PCIe final copper
- entry high-current / power-island final copper
- placement freeze / fab release

## Next

1. Reload Pcbnew; run DRC on new F.Cu stubs / via (expect cleanup vs courtyard silk).
2. **CY** non-HMI re-layout to open SoC↔J1201 corridor + park R1307/R1308/R1309/R1311/IM straps.
3. Then BGA escape for `/LCD.*` and end-to-end QSPI.
4. F05 CLOSE still needs first-board 40 MHz margin.
