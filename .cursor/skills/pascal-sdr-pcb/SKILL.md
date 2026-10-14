---
name: pascal-sdr-pcb
description: Coordinates Pascal SDR minimum-system PCB work in KiCad 10 with frozen XAZU4EV / ADRV9009 / AD9528 / 10-layer constraints and Keitark PCBA specialist skills. Use when designing, reviewing, or releasing schematics, PCB layout, stackup, BGA fanout, LPDDR4, JESD204B/GTH, RF matching, BOM, Gerber, or fabrication packages under hardware/kicad or docs/specs.
---

# Pascal SDR PCB

本仓库的 PCB 法律在规格文档，不在通用创客技能树。Keitark 八件套提供门禁与证据格式；本技能覆盖 **SDR / MPSoC / 10 层 HDI** 约束，并覆盖通用 skill 会踩的坑。

开始前读：

1. [`docs/specs/pcb-layout-handbook-2026-10-11.md`](../../../docs/specs/pcb-layout-handbook-2026-10-11.md) — 画 PCB 的现行约束（本技能、门禁、一博 overlay 的取舍都收在这里）
2. [sdr-gates.md](sdr-gates.md) — 本板额外门禁
3. [competency-map.md](competency-map.md) — 人类能力 vs 本板实际工作
4. [`docs/specs/minimum-system-hardware-framework.md`](../../../docs/specs/minimum-system-hardware-framework.md)
5. [`docs/specs/xazu4ev-min-system-feasibility.md`](../../../docs/specs/xazu4ev-min-system-feasibility.md)
6. [`docs/specs/jlcpcb-hdi-prototype-process.md`](../../../docs/specs/jlcpcb-hdi-prototype-process.md) — 打样 DFM（源：`docs/manuals/嘉立创PCB工艺信息.txt`）

EDA：**KiCad 10.0**（`D:\Program Files\KiCad\10.0`）。工程：`hardware/kicad/pascal-sdr-min/`。不要用 Altium 当源。

## 冻结基线（不得在 layout 里改）

| 项 | 值 |
|----|----|
| MPSoC | `XAZU4EV-1SFVC784Q`，PL GTH Quad **224**，收发各 4 通道全部接上（2026-10-10 更正，原「4 lane 2TX+2RX」作废） |
| JESD204B | profile 200 MHz / 245.76 MSPS：RX L=2 × 9.8304 Gb/s、TX L=4 × 4.9152 Gb/s、ORx L=2 × 4.9152 Gb/s，全部 **QPLL0**（VCO 9.8304 GHz）；SYSREF 768 kHz |
| 内存 | **1 × D9WRW**（`MT53D512M32D2DS-053 AUT:D`）LPDDR4 ×32 单 rank，2 GB（2026-09-21 改定） |
| 射频 | 1 × ADRV9009BBCZ；TX1/2、RX1/2 接出，**ORx1/2 座保留** |
| 时钟 | AD9528 + 122.88 MHz VCXO；DEV_CLK **245.76 MHz**；外参考 AD9545 + ROM1490X OCXO 38.88 MHz（CMOS 3.3 V） |
| 射频座 | **`GPPO-JHD12` ×8**（2026-10-05 改锁；第二货源 `JL-SSMP-JHD02B` 同外形，共用封装 `pascal:RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm`）：7 个射频短边 + 1 个铷钟对边，板边开槽嵌入，跳线到壳体 SMA；板上不做 SMA |
| 板框 | **82 × 96 mm**（10-11 定；~~100 × 98~~、~~86 × 93~~）；坐标与禁布见 [`pcb-layout-handbook-2026-10-11.md`](../../../docs/specs/pcb-layout-handbook-2026-10-11.md) |
| PCB | **10 层**一阶 HDI，叠层 **`JLCH101611Y1-2116`**（1.55 mm）；激光孔 0.125 / 0.275 mm，埋孔 0.15 / 0.30 mm；netclass 按 [`stackup-impedance-10l`](../../../docs/specs/stackup-impedance-10l-2026-09-22.md) §6.2；沉金 |
| 输入 | **双 Type-C PD 9–15 V**（无 12 V 桶座、无网口/PHY）；`VCCINT_VCU` 必须接 |

对照板：数字岛看 Trenz TE0820（不要抄 DDR4/B2B）；JESD 看 ADRV9009-ZU11EG（不要抄 FFVF1517 球位或 HMC7044B）。

## 路由到专家技能

协调用 `$manage-pcba-program`，产物默认 `.pcba-workflow/`，状态只允许 `PASS` / `BLOCKED` / `USER_REVIEW`。

| 用户在做什么 | 调用 | 本仓库源文件 |
|--------------|------|----------------|
| 重开产品范围 | `$plan-electronic-product` | 已冻结框架优先；不要另写一套 brief 覆盖它 |
| 锁料 / 替代 | `$qualify-pcba-sourcing` | `docs/specs/current-bom-min-system-map.md` + `current_bom.xlsx` |
| 电路对错 | `$design-and-review-circuit` | 原理图分页见框架 §12 |
| 原理图可读 | `$schematic-humanizer` | 只改画法，连通性必须可 diff |
| 布局布线 | `$pcb-layout-review` | 叠加 [sdr-gates.md](sdr-gates.md)；DFM/间距/fanout 可叠加 `$yibo-pcb-design-guide`（已校验，不得覆盖本表冻结项） |
| 发板包 | `$release-pcba-fabrication` | 归档 `hardware/fabrication/` |
| 嘉立创下单 | `$operate-jlcpcb-order` | **允许**：对照 HDI 工艺单的空板打样。禁止降成无 HDI/无阻抗标准板 |

`product_definition` 对最小系统应直接映射已冻结文档，而不是从空白 idea 再规划一遍。

## 明确禁止

- 用嘉立创 **标准 4–8 层、无 HDI、无盘中孔、无阻抗** 工艺发本板。打样必须对齐 [`jlcpcb-hdi-prototype-process.md`](../../../docs/specs/jlcpcb-hdi-prototype-process.md)（10 层、一阶盲孔、`JLCH101611Y1-2116` 1.55 mm、1 oz、沉金、塞树脂）。`$operate-jlcpcb-order` 按该工艺填表，不得用网站默认 4 层覆盖。
- 把工艺单上的 **70 mm × 50 mm** 当成整机板框。那是下单栏，不是最小系统轮廓。
- 对 JESD lane、LPDDR4、GTH REFCLK、SYSREF、RF 匹配网络跑自动布线并当作完成。
- 用磁珠把数字地和射频地割成两块孤岛。
- PS-GTR 接到 9009 SERDES。
- 把库存 AD936、SI5345、LPDDR2/DDR3、ZU15EG 画进本板。
- 在封装库外手画 MPSoC / 9009 / AD9528 焊盘直接铺铜。
- 把 MakerSkillTree 的创客条目（蚀刻、铝基板、徽章、任意颜色阻焊、OSHWA）当成发板门禁。
- 把一博 2006 指导书的 Allegro 出图、RS-274-D、底层镜像、默认喷锡、BGA 绿油塞孔、SDRAM/DDR1 等长，当成本板 DRC 或发板门禁。

## 工作顺序

1. 确认冻结器件与分页还有效。
2. 库存锁料：采用 / 实验室 / 禁用 / 外购四类不得混。
3. 原理图按框架 00–11 页；封面写死第一版 RF 匹配频段。
4. 电路审查：电源时序、`POR_B`、9009 `RESETB` 晚于 DEV_CLK 锁定、SPI 片选分离。
5. 封装与扇出：SFVC784 与 9009 均为 0.8 mm 球；**一阶盲孔 + 盘中孔 + 塞树脂**（嘉立创 HDI 打样）。激光孔径以板厂 HDI 表为准，不要把 0.25/0.3 mm 机械孔当成微孔。
6. 布局：数字岛 / 射频岛；中间星形接地点加密过孔；完整地参考。叠加 `mech_clearance`：安装孔/卡槽出口/热焊盘投影、左右板边 1.5 mm 铺铜缝合。
7. 布线：JESD 内层（建议 L3）成对过孔；LPDDR4 与时钟不跨分割；RF 50 Ω 对称；**RF 走线与功率背面散热铜阻焊开窗**。
8. 发板：叠层阻抗报告 + Gerber + BOM（库存写 C1-xxxx）+ 上电点位。
9. 上电按框架 §13 跳步禁止。

每步留下 `.pcba-workflow/` 证据。净表、MPN、封装、布线变化必须作废下游门禁。

## 与固件的契约

改球、改 SPI 片选、改 GTH lane、改 DEV_CLK 频率时，同步更新框架 §14 与 `firmware/no-OS` 对接表。硬件审查 PASS 不代替 Talise 建链实测。
