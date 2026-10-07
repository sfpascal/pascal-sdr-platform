# Hirose FX23 / FX23L 0.5 mm 浮动板对板连接器

| 文件 | 内容 |
|------|------|
| `hirose-FX23_FX23L-catalog.pdf` | 系列目录（2024-09）：浮动 ±0.6 mm、4 路 3 A 电源触点、订货号规则、各型号外形与推荐焊盘 |
| `FX23L-60S-0.5SV_2d-EDC-358066.pdf` | 主板插座 `FX23L-60S-0.5SV`（CL0573-2303-4-00）2D 图：外形、推荐焊盘（t = 1.6）、PCB 间距 8/10/12 mm、托盘包装 |
| `FX23L-60P-0.5SV12_2d-EDC3-358059.pdf` | 扩展板插针 `FX23L-60P-0.5SV12`（CL0573-2203-0-00）2D 图：外形、推荐焊盘、12 mm 配合 |
| `FX23L-60S-0.5SV_spec.pdf` | 插座产品规格书 |
| `FX23_FX23L_design-guideline.pdf` | FX23 / FX23L 设计指南（布局、浮动、固定） |

- 本板扩展 B2B：主板 `FX23L-60S-0.5SV`（LCSC C598071）×2，扩展板 `FX23L-60P-0.5SV12`（LCSC C6563523）×2，板宽边左右各一、同向，12 mm 堆叠。多座安装规则见设计指南 §3-8 / §4-3。
- 2D 图无文字层（矢量线条），尺寸按高分辨率渲染读取。
- 3D STEP 授权仅限个人非商业使用、**不得再分发**，不入库；需要时从 [CL0573-2303-4-00 产品页](https://www.hirose.com/en/product/p/CL0573-2303-4-00) 下载，改名 `Hirose_FX23L-60S-0.5SV.step` 放到 `hardware/kicad/lib/pascal.3dshapes/`（已 `.gitignore`）。
- 下载于 2026-10-07；版权归原厂。
- 见 `docs/specs/connectors-fpc-b2b-fan-2026-10-07.md` §2。
