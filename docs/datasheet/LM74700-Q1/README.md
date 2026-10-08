# LM74700-Q1（TI 理想二极管控制器）

- `lm74700-q1.pdf`：SNOSD17G（2020-12），ti.com 下载（2026-10-08）。
- 库存件丝印 **M747**，`LM74700QDBVRQ1`（SOT-23-6 DBV）。
- 关键值：工作电压 3.2–65 V（推荐 4–60 V），ANODE 可承受 −65 V；正向压降调节 20 mV；反向关断 < 0.75 µs；电荷泵 VCAP − ANODE 最高 13.9 V（要求外部 MOSFET V<sub>GS</sub> 额定 ≥ 15 V）；静态电流 80 µA，关断 1 µA。
- 评估：`docs/specs/vin-protection-stock-eval-2026-10-08.md`。
