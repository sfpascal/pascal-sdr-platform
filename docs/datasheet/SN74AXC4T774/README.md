# SN74AXC4T774

TI 4 位双电源电平转换器，逐位方向控制，OE 低有效，Ioff。本板订货号 **`SN74AXC4T774RSVR`**（UQFN-16 RSV，嘉立创 C1849454）×2。版权归 TI。

用途：`AD9528` SPI / 控制脚 3.3 V ↔ HP bank 65 1.8 V（缺陷 D1，[`docs/specs/small-parts-lock-2026-10-07.md`](../../specs/small-parts-lock-2026-10-07.md) §4.1）。

| 文件 | 说明 |
|------|------|
| [sn74axc4t774.pdf](sn74axc4t774.pdf) | 手册 SCES898C，2026-10-08 由 ti.com 下载。Table 4-1 p3 RSV 列（A1–A4 = 1–4，B1–B4 = 12–9，DIR1–4 = 15 / 16 / 5 / 6，OE̅ = 7，GND = 8，VCCB = 13，VCCA = 14）已与 `pascal:SN74AXC4T774RSVR` 核对；Function Table p21：DIR 高 = A → B |
