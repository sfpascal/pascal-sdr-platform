# SH8K26GZ0TB（ROHM 双 N 沟道 MOSFET）

- `sh8k26gz0tb-e.pdf`：ROHM 官方手册（2026-10-08 下载）。
- 关键值：40 V，6 A，**V<sub>GSS</sub> ±12 V**，R<sub>DS(on)</sub> 27–38 mΩ @ 10 V、35–50 mΩ @ 4.5 V；SOP-8；R<sub>thJA</sub> 62.5 °C/W。ROHM 标为 NRND（不推荐新设计），同封装替代型号为 `SH8KB6`。
- 不能配 `LM74700` / `LTC4368` 使用：两者的栅驱电压都超过 ±12 V。见 `docs/specs/vin-protection-stock-eval-2026-10-08.md`。
