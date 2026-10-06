# Taitien VL 系列低相噪 VCXO（14×9 mm）

Taitien（泰艺电子）VL 系列：14.0 × 9.0 mm 4 焊盘，AT 三次泛音晶体，低相噪、低 g 灵敏度。版权属 Taitien，这里只作设计对照，不得再分发。

2026-10-06 为 122.88 MHz VCXO 选型从 CDI 页面下载，评估见 [`docs/specs/vcxo-crystek-cdi-2026-10-06.md`](../../specs/vcxo-crystek-cdi-2026-10-06.md)。

| 文件 | 说明 | 来源 |
|------|------|------|
| [XO-0171-VLEU-Type.pdf](XO-0171-VLEU-Type.pdf) | VLEU 型：3.3 V CMOS，50–125 MHz（标准频点含 122.88），总稳定度 ±25 ppm（含 10 年老化），Pulling ±25 ppm min，VC 0–3.3 V、中心 1.65 V，相噪 Max @100 MHz −115 / −140 / −160 / −168 dBc/Hz（100 Hz/1k/10k/100k），g 灵敏度 1.5 ppb/g。订货号 `VLEUWLJTNF-频率`（−40~85 °C）。XO-0171 Rev(7) 06/2023 | <https://rf.cdiweb.com/datasheets/taitien/XO-0171-VLEU.pdf> |
| [XO-0121-VLCU-Type.pdf](XO-0121-VLCU-Type.pdf) | VLCU 型：5 V 正弦输出，同外形，122.88 MHz 有单独相噪列。5 V 供电，本板不用，仅作对照。XO-0121 Rev(11) 06/2023（CDI 上的原文件名是 `XO-0121-VL-SERIES-Rev207-2015.pdf`） | <https://rf.cdiweb.com/datasheets/taitien/XO-0121-VL-SERIES-Rev207-2015.pdf> |

料号编码见 [`../VTEM/Model-Numbering-Guide_VCXO.pdf`](../VTEM/Model-Numbering-Guide_VCXO.pdf)（XO-0131 Rev 44）：第 2 位 `L` = 14.0×9.0 4 焊盘；第 4 位 `U` = 相对牵引（以中心电压为基准）；第 5 位 `W` = ±25/±30；第 8 位 `T` = AT 三次泛音。牵引量在规格书、编码表和 CDI 页面上三处说法不一致，须问 Taitien。
