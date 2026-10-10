# ADP1763（ADI 3 A 低压输入低噪声 LDO）

- `adp1763.pdf`：ADI 官网数据手册（2026-10-10 下载）。本板用固定 1.3 V 版 `ADP1763ACPZ-1.3-R7`（LFCSP-16 3×3，CP-16-22）。
- 关键值：VIN 1.10–1.98 V；3 A；噪声 2 µVrms（100 Hz–100 kHz）；PSRR（3 A，VIN 1.7 V）59 dB @ 10 kHz / 43 dB @ 100 kHz / 37 dB @ 1 MHz；压差 95 / 145 mV @ 3 A；EN / PG 绝对最大 3.96 V；θ<sub>JA</sub> 51 °C/W。
- 引脚 p7：1–4 VIN、5 REFCAP、6 VREG、7 GND、8 VADJ（固定版悬空）、9–12 VOUT、13 SENSE、14 SS、15 PG、16 EN、EP GND。
- 用法：`docs/specs/adrv9009-supply-noise-2026-10-10.md`。
