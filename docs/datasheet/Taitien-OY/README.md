# Taitien OY 型

Taitien OY 型 2.5 × 2.0 mm SMD **固定频率晶振（XO）**，CMOS 输出，1.8 / 2.5 / 3.3 V，1.25–125 MHz。版权属 Taitien，仅作设计对照。

| 文件 | 说明 |
|------|------|
| [XO-0079-OY-Type.pdf](XO-0079-OY-Type.pdf) | 规格书（1 页），用户 2026-10-05 提供链接 |

**注意：不是 VCXO。** 4 个脚是 1 三态 / 2 GND / 3 输出 / 4 VDD，没有压控（VC）脚，不能接 AD9528 的 `VCXO_VT` 做 PLL1 的压控振荡器。相位抖动 1 ps rms（12 kHz–20 MHz），也比 AD9528 手册里参考 VCXO 的水平差很多。评估见 `docs/sessions/2026-10-05-4-vcxo-oy-check.md`。
