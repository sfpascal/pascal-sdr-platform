# layout2 B2B clear edge shield + SW 1.5 mm gap (2026-11-02)

> Board: `pascal-sdr-min-layout2.kicad_pcb` only. Local commit; not pushed.

## Buttons SW1201-SW1203

- Footprint Fab body width: **4.5 mm** (`F.Fab` +/-2.25 on Alps SKRTLAE010).
- Target clear gap (edge-to-edge body): **1.5 mm** -> center pitch **6.0 mm**.
- Positions (Y=194.15): SW1201 **104.04**, SW1202 **110.04**, SW1203 **116.04** (tidied floats; pitch unchanged from prior 6.0 mm correction).

## LCD / AMOLED

- On layout2 HMI, only **J1201** (`JST_33FXZT-SM1-GAN-TF`) is the AMOLED FPC seat.
- No second LCD/AMOLED body footprint is placed, so a **2.0 mm adjacent LCD clear gap** is **N/A** until a second module is placed.

## B2B J1301 / J1302 vs EDGE_SHIELD

- Vertical edge GND strip (1.5 mm): Left X **63.975-65.475**, Right X **144.525-146.025** (Y 108.5-188.5).
- FX23L at rot 90: pad extent in board-X approx +/-5.65 from center.
- Old: J1301 **(70.5, 158.5, 90)** / J1302 **(139.5, 158.5, 90)** -> pad overlapped shield by **~0.625 mm**.
- New: J1301 **(72.2, 158.5, 90)** / J1302 **(137.8, 158.5, 90)** -> pad clear to shield **~1.075 mm** (CrtYd clear **~0.825 mm**).
- Footprint/nets unchanged; no copper segments on layout2 to rewrite.

Reload PCB and run **Fill All Zones** if needed.
