# Murata DFE201610E 金属合金功率电感（2016）

| 文件 | 内容 |
|------|------|
| `DFE201610E.pdf` | 系列一页规格：2.0 × 1.6 × 1.0 mm（max）；推荐焊盘 1.6（长）× 外沿 2.0、内间隙 0.9；`DFE201610E-100M=P2` 10 µH，I<sub>sat</sub> 1.0 A（30 %），I<sub>temp</sub> 0.65 A，R<sub>DC</sub> 780 mΩ max |

- 来源：Murata 中英文系列页（经 mectronic 镜像，2026-10-10 下载；murata.com 规格页需 JS）。版权归 Murata。
- 用途：`SGM3833` L3（L1203，10-10 由 `LQH3NPN100MMEL` 改），见 `docs/specs/compact-parts-eval-2026-10-10.md` §2.4。
- 封装：推荐焊盘与 KiCad 自带 `Inductor_SMD:L_Murata_DFE201610P`（0.55 × 1.6，中心 ±0.725）一致，直接用自带封装与 3D。
