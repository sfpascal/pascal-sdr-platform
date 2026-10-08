# BZT52C15（Diodes BZT52C 系列 SOD-123 稳压管）

- `ds18004.pdf`：Diodes Inc. 数据手册 DS18004（经 LCSC C177014 下载，2026-10-08）。
- 选用 `BZT52C15-7-F`：V<sub>Z</sub> 13.8–15.6 V @ 5 mA，I<sub>R</sub> 0.1 µA @ 10.5 V，500 mW，SOD-123。
- 用途：Nano-Fit 口保护 Q1（`SQJQ900E` A 管）G–S 钳位。`LTC4368` 栅驱最高 13.1 V 不会触发导通；Q2 反向关断时把 V<sub>GS</sub> 限在 ±20 V 以内。
- 评估：`docs/specs/vin-protection-stock-eval-2026-10-08.md`。
