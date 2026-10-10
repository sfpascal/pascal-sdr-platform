# ADM7154（ADI 600 mA 超低噪声高 PSRR 射频 LDO）

- `adm7154.pdf`：ADI 官网数据手册（2026-10-10 下载）。本板用固定 1.8 V 版 `ADM7154ACPZ-1.8-R7`（LFCSP-8 3×3，CP-8-21）。
- 关键值：VIN 2.3–5.5 V；600 mA；噪声 0.9 µVrms（100 Hz–100 kHz）；PSRR 90 dB（200 Hz–200 kHz）、63 dB @ 1 MHz；EN 精密门限 1.22 V 上升 / 1.13 V 下降，绝对最大 7 V；θ<sub>JA</sub> 36.7 °C/W。
- 电容：C<sub>IN</sub> / C<sub>REG</sub> / C<sub>OUT</sub> ≥ 10 µF（C<sub>OUT</sub> 加大时 C<sub>REG</sub> 同步加大），C<sub>BYP</sub> / C<sub>REF</sub> 1 µF。
- 引脚 p6：1 VREG、2 VOUT、3 BYP、4 GND、5 REF_SENSE（固定版接 REF）、6 REF、7 EN、8 VIN、EP GND。
- 用法：`docs/specs/adrv9009-supply-noise-2026-10-10.md`。
