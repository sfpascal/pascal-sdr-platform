# Taitien VT-M 型 VCXO（料号前缀 `VTEM…`）

Taitien（泰艺电子）7.0 × 5.0 mm 6 焊盘压控晶振，内部带倍频 PLL（编码第 4 位 `M` = Multiplier Frequency）。网站上把它归在 FASTVCXO（快速交货）系列。版权属 Taitien，这里只作设计对照，不得再分发。

2026-10-06 为评估 `VTEMALJANF-122.880000` / `VTEMDLJANF-122.880000` 下载，评估见 [`docs/specs/vcxo-taitien-vtem-2026-10-06.md`](../../specs/vcxo-taitien-vtem-2026-10-06.md)。

| 文件 | 说明 | 来源 |
|------|------|------|
| [XO-0052-VT-MCMOS-Type.pdf](XO-0052-VT-MCMOS-Type.pdf) | VT-M 型 CMOS 输出规格书 XO-0052 Rev(22) 05/2024，1 页。`VTEM…J…`（第 7 位 `J` = CMOS 15 pF）适用此页 | <https://www.taitien.com/wp-content/uploads/2016/01/XO-0052-VT-MCMOS-Type.pdf> |
| [XO-0048-VT-MLVPECL-Type.pdf](XO-0048-VT-MLVPECL-Type.pdf) | VT-M 型 LVPECL / LVDS 输出规格书 XO-0048 Rev(21) 06/2023，1 页。仅作对照（差分版本） | <https://www.taitien.com/wp-content/uploads/2016/01/XO-0048-VT-MLVPECL-Type.pdf> |
| [Model-Numbering-Guide_VCXO.pdf](Model-Numbering-Guide_VCXO.pdf) | VCXO 料号编码规则 XO-0131 Rev(44) 06/2023 | <https://www.taitien.com/wp-content/uploads/2015/12/Model-Numbering-Guide_VCXO.pdf> |
| [XO-0053-VT-LVPECL-LVDS-Type.pdf](XO-0053-VT-LVPECL-LVDS-Type.pdf) | VT **标准型**（非倍频）LVPECL / LVDS 规格书 XO-0053 Rev(20) 09/2019，1 页。相噪 @153.6 MHz −85 / −115 / −130 dBc/Hz（100 Hz/1k/10k），换算到 122.88 MHz 仍不如 A0145。2026-10-06 CDI 选型时下载，见 [`vcxo-crystek-cdi-2026-10-06.md`](../../specs/vcxo-crystek-cdi-2026-10-06.md) | <https://rf.cdiweb.com/datasheets/taitien/XO-0053-VTLVPECL-Type.pdf> |

产品页：<https://www.taitien.com/product-categories/vcxo>（FASTVCXO VT-M CMOS / LVPECL 型）。

要点（详见评估文档）：

- 脚位：1 Vcon / 2 三态（高或悬空使能）/ 3 GND / 4 输出 / 5 NC（CMOS 版；差分版为反相输出）/ 6 VDD。焊盘 1.80 × 2.00 mm，列距 2.54（1–3 脚 5.08），行距 4.00，与库里 `Oscillator_Taitien_A0145_7.0x5.0mm` 焊盘一致。
- 编码表（Rev 44）第 5 位只有 `M / P / A / B / V / W`，**没有 `D`**。`VTEMDLJANF` 的第 5 位含义查不到，须问 Taitien。
- 内部是倍频 PLL：12 kHz–20 MHz 相位抖动 0.6–1.2 ps（整数模式）/ 0.8–1.5 ps（分数模式），相噪比 AD9528 手册用的 Crystek CVHD-950 和 Taitien A0145 差一个量级以上。
