# CY — HMI 重布局 Pass3 — 2026-10-26

> **Authority:** Fei t40u `1.12 CY` + parent CY Pass3 brief (authorized non-HMI re-layout)
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`
> **JSON:** `D:/pascal-build/pcb/cy_relayout_pass3.json`
> **Status:** EXECUTED PASS3 (write=True) — copper gates unchanged

## Hard locks (untouched)

| Ref / class | Reason |
|---|---|
| **J1201, J1202, SW120\*** | HMI fixed |
| **J0102 / U0102 / U0101** | Power-entry structural |
| **U0501 / U0901 / U0701** | Prefer not move |
| Copper gates | RF/JESD/LPDDR/SYNCIN/GTH final, entry/power-island, fab → **NO-GO** |

## Courtyard counts

| | before | after | Δ |
|---|---:|---:|---:|
| total | 119 | 150 | 31 |
| hard_hard | 9 | 3 | -6 |
| hard_soft | 36 | 73 | 37 |
| soft_soft | 72 | 72 | 0 |
| mh | 2 | 2 | 0 |

- **Time:** 2026-10-26T12:57:01 Asia/Shanghai
- **Write:** True
- **Backup:** `D:\pascal-build\pcb\pascal-sdr-min.before-cy-pass3-write-20261026-125701.kicad_pcb`
- **Moved (17):** `L0201, L0202, L0203, L0204, L0302, L0304, R0312, R0436, R0463, R0493, U0204, U0214, U0303, U0307, U0309, U0403, Y0403`
- **Actionable HH after:** **0** (exempt locked pairs only if 0)

## Cluster results

### A — SSD inductor out of TPS bay
`L0304` nets `U0304_SW` / `3V3_SSD` — **not** TPS65400. Moved toward `U0304`.

### B — TPS65400 L0201–04 (§11.1/11.2)
U0203 **fixed**. West SW1/SW2 blocked by `U0402` (AD9545) → L0201/L0202 south/SE wrap. L0203/L0204 east of SW3/SW4.
Helpers nudged: `U0403`, `U0303`, `U0307`, `Y0403` (placement only).

| Ref | before (x,y) | after (x,y) | d(U0203) mm | role |
|---|---|---|---:|---|
| `L0201` | (148.675,170.285) | (148.0,171.0) | 8.84 | SW1→5V_DIG |
| `L0202` | (163.035,162.175) | (164.0,170.0) | 16.67 | SW2→1.1V |
| `L0203` | (155.595,166.845) | (157.0,165.0) | 8.23 | SW3→1.8V_DIG |
| `L0204` | (160.545,169.095) | (157.0,160.0) | 8.07 | SW4→3.3V_DIG |
| `L0304` | (157.095,162.095) | (176.0,168.0) | 27.37 | SSD→U0304 (not TPS) |

### C — U0310 / L0302 / U0204
- `L0302` → near `U0302` (3V6_PRE)
- `U0204` (MPM3860/VCCINT) → south; **placement only**, VCCINT zone **not** re-poured / freeze **not** lifted
- `U0310` **left in place** (no empty west slot without RF/`U0308` clash); bay HH cleared by U0204+L0302 moves

| Ref | before | after |
|---|---|---|
| `U0310` | (163.945,145.195) F | (163.945,145.195) F |
| `L0302` | (168.695,144.895) F | (177.0,149.0) F |
| `U0204` | (167.095,151.845) F | (166.0,159.0) F |

### D — U0214 vs U0115 (back)
`U0115` kept; `U0214` moved west.

| Ref | before | after |
|---|---|---|
| `U0214` | (131.745,174.645) B | (128.0,170.0) B |
| `U0115` | (135.295,178.355) B | (135.295,178.355) B |

## HH before → after

### Before (9)
| `J0102` vs `U0102` | LOCKED/EXEMPT |
| `U0204` vs `U0310` | actionable |
| `U0310` vs `L0302` | actionable |
| `U0102` vs `U0101` | LOCKED/EXEMPT |
| `SW1203` vs `J1201` | LOCKED/EXEMPT |
| `U0203` vs `L0203` | actionable |
| `L0202` vs `L0304` | actionable |
| `L0203` vs `L0304` | actionable |
| `U0214` vs `U0115` | actionable |

### After (3)
| `J0102` vs `U0102` | LOCKED/EXEMPT |
| `U0102` vs `U0101` | LOCKED/EXEMPT |
| `SW1203` vs `J1201` | LOCKED/EXEMPT |

### Actionable residual
- **none** (only LOCKED/EXEMPT pairs remain)

## Skipped

- `C0569`: hard ['L0203']
- `C0401`: hard ['L0201', 'U0203', 'L0203']

## F25-PWR note
Placement-only inductor/Cin alignment toward datasheet **11.1 Layout Guidelines** / **11.2 Layout Example**.
West of U0203 occupied by `U0402` clock — SW1/SW2 inductors wrap south (documented compromise).
**No** copper pour, **no** power-island freeze lift, **no** entry-current GO.

## Gates unchanged
RF / JESD / LPDDR / SYNCIN / GTH final · entry大电流 · power-island final · placement freeze / 发板 → still **NO-GO**.

## Reload
Placement-only. **Reload Pcbnew from disk** and re-run DRC. Ratsnest expected after inductor/IC moves.
