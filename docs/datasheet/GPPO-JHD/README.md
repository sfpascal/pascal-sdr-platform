# GPPO-JHD（Gwave GPPO / Mini-SMP 公头，板边端射）

Gwave Technology 产品摘要页（含外形与 PCB 布局），版权属原厂，仅作设计对照。评估见 [`docs/specs/rf-connector-gppo-jhd-eval-2026-10-05.md`](../../specs/rf-connector-gppo-jhd-eval-2026-10-05.md)。

| 文件 | 型号 | 要点 |
|------|------|------|
| [GPPO-JHD10.pdf](GPPO-JHD10.pdf) | GPPO-JHD10 | 长 6.8，方体 3 × 3；板边槽 3.2 × 5.1，**槽壁建议金属化**；VSWR 1.5（至 26.5 GHz） |
| [GPPO-JHD12.pdf](GPPO-JHD12.pdf) | GPPO-JHD12 | 长 5.6，3 × 3；板边槽 3.15 × 4.2；信号焊盘 0.4、净空 1.3；VSWR 1.5。**外形与 `JL-SSMP-JHD02B` 相同**。**本板锁定 ×8（2026-10-05）** |
| [GPPO-JHD20R.pdf](GPPO-JHD20R.pdf) | GPPO-JHD20R | 长 7，圆柱 Ø4 / Ø3.4 + 两片焊脚；板边槽 3.15 × 3.2；信号焊盘 0.4、净空 1.3；VSWR 1.2 |

源：`https://api.onetimepim.com/v1/products/summary/pdf/129/<型号>?designSystemId=DES-129-104`（2026-10-05 下载）。三份都**没写擒纵类型**（全擒纵 / 光孔 / 半擒纵）。

## 3D appearance

GPPO-JHD12 body is copper. The KiCad STEP (`RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm.step`) embeds AP214 `COLOUR_RGB ≈ (0.86, 0.58, 0.22)` so the 3D viewer shows **金色** (copper/brass), not grey. Rebuild with `hardware/kicad/lib/pascal.3dshapes/_sw_build/make_gppo_precise.py`.
