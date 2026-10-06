# Crystek VCXO 规格书

Crystek Corporation（美国 Fort Myers）VCXO 规格书，版权属 Crystek，这里只作设计对照，不得再分发。

2026-10-06 为 AD9528 PLL1 的 122.88 MHz VCXO 选型下载，评估见 [`docs/specs/vcxo-crystek-cdi-2026-10-06.md`](../../specs/vcxo-crystek-cdi-2026-10-06.md)。用户给的 CDI 页面（rf.cdiweb.com）上没有 Crystek 产品，以下文件都取自 Crystek 官网 `https://www.crystek.com/Specification/<型号>`（官网 VCXO 列表：<https://www.crystek.com/Oscillator/VCXO>）。

| 文件 | 说明 | 版本 |
|------|------|------|
| [CVHD-950.pdf](CVHD-950.pdf) | 9×14 mm 4 焊盘，3.3 V CMOS，40–130 MHz，超低相噪。p1 有 `CVHD-950X-122.880` 实测相噪曲线；p2 参数（APR ±20 ppm min，Kv +25 ppm/V，VC 输入阻抗 51 kΩ）；p3 外形与推荐焊盘。**AD9528 手册 Fig 12/14/16–18 的基准 VCXO；本次首选** | Rev Z，2019-08-26 |
| [CVPD-922.pdf](CVPD-922.pdf) | 9×14 mm 6 焊盘，3.3 V LVPECL，40–125 MHz。p1 有 `CVPD-922-122.880` 实测曲线。本次备选（差分） | Rev H，2023-01-19 |
| [CVHD-037X.pdf](CVHD-037X.pdf) | 5×7 mm 6 焊盘，3.3 V CMOS，30–170 MHz，APR ±50 ppm。脚位与 Taitien VT 型相同；相噪近端不达标，仅作同焊盘改善选项 | Rev K，2026-06-18 |
| [CVPD-037X.pdf](CVPD-037X.pdf) | 5×7 mm 6 焊盘，3.3 V LVPECL，40–170 MHz。相噪不达标，仅作对照 | Rev G，2019-12-18 |
| [CVPD-920.pdf](CVPD-920.pdf) | 9×14 mm LVPECL，50–125 MHz。规格书写明“不推荐新设计，改用 CVPD-922”，仅作对照 | Rev N，2023-01-17 |

订货号规则（摘自规格书）：`型号` + 温度代码（空 = 0~70 °C，`X` = −40~85 °C；CVHD-950 另有 `M` = −20~70 °C）+ `-` + 频率（MHz，3 或 6 位小数），例如 `CVHD-950X-122.880`。Digi-Key 上 CVHD-037X 写作 `CVHD-037X-122.88`。
