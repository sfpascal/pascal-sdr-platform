# XAZU4EV-SFVC784 去耦核实（2026-10-10）

## 依据

- AR39033 / UG583 v1.19 表 1-9（XCZU4EV-SFVC784 行，按约 80% 资源满载假设），XA 与 XC 同硅片同封装。
- GTH：UG576；PS-GTR：UG583 v1.29 PS-GTR 检查表；VCC_PSDDR_PLL：UG583 磁珠 + 10 µF 方案。
- PDM 2025.2 的 UltraScale+ XA 去耦模型仅 GUI 可用（Tcl 未暴露），本次未自动运行。
- 验证 PL 工程仅约 394 LUT，PDM 导入会严重低估，故以 AR39033 满载表为保守基线；完整 HDL 后用 PDM（导入 `report_power -xpe`）复算，只做删减。

## 每轨核实结果（原理图网表，含稳压器输出电容）

| 电源轨 | 基线要求 | 原理图 | 结论 |
|---|---|---|---|
| VCCINT | 330 µF 1210 + 4×100 µF 0805 + 47 µF 0603 + 10 µF 0402 | 330 µF 1210、4×100 µF、47 µF、10 µF 0402，另 220 µF 聚合物、4×22 µF、9×100 nF | 满足 |
| VCCINT_IO + VCCBRAM | 47 µF + 10 µF 0402 | 47 µF、10 µF 0402、22 µF、4×100 nF | 满足 |
| VCC_PSINTFP + PSINTFP_DDR | 2×(100 µF + 10 µF) | 2×100 µF、2×10 µF 0402、68 µF 聚合物、22 µF | 满足 |
| VCC_PSINTLP | 100 µF + 10 µF | 100 µF、10 µF 0402、22 µF | 满足 |
| VCC_PSPLL（TPS72012） | 100 µF + 10 µF | 100 µF、10 µF 0402、2.2 µF、1 µF | 满足；TPS720 仅要求 Cout ≥ 2.2 µF、ESR < 250 mΩ |
| 1.8V_DIG：VCCAUX/AUX_IO | 47 µF + 10 µF | 合计 2×47 µF、2×100 µF 0805、9×10 µF 0402 | 满足 |
| 1.8V_DIG：VCC_PSAUX | 100 µF + 10 µF | 同上 | 满足 |
| 1.8V_DIG：VCCO_PSIO0–3 | 100 µF + 4×10 µF | 同上 | 满足 |
| 1.8V_DIG：HP bank 64/65/66 | 47 µF + 3×10 µF | 同上 | 满足 |
| VCCO_HD_3V3：HD bank 43–46 | 47 µF + 4×10 µF（额定 ≥ 10 V） | 47 µF/10 V 0805、4×10 µF/10 V 0402 | 满足 |
| VCCO_PSDDR（1.1V） | 100 µF + 10 µF | 网上 2×100 µF 1210、10 µF | 容量满足，位置见布局约束 |
| VCC_PSDDR_PLL | 磁珠 + 10 µF 0603 + 10 µF 0402 | 已按此 | 满足 |
| MGTAVCC / MGTAVTT | 每组 ≥ 4.7 µF | 各 22 µF + 10 µF | 满足 |
| PS_MGTRAVCC | 10 µF | 22 µF + 10 µF | 满足 |
| PS_MGTRAVTT + MGTVCCAUX | 10 µF + 4.7 µF | 10 µF + 4.7 µF | 满足（本次补 4.7 µF） |
| VCCINT_VCU | VCU 未用 | 22 µF、4.7 µF、3×100 nF | 满足 |

稳压器输出电容上限：PSINTFP 由 `TPS82085` 供电，合计约 315 µF 超过手册推荐 150 µF；手册只要求启动期降载。按 0.8 ms 软启动算峰值约 1.15 A，低于 I<sub>LIM</sub> 最小 3.7 A，可接受（详见 `passive-cap-policy` §3.2）。PSINTLP 约 132 µF、VCCINT_IO 约 80 µF，均在 150 µF 内。料号已锁定（含 LCSC 编号与库存），见 `passive-cap-policy` §4.2。

## 仍需外部条件的项

- PDM 复算：需完整 PL 设计导出 XPE，并在 PDM GUI 中运行。
- 布局核对：需 `.kicad_pcb`，按下节约束逐颗核对。

100 nF 不在 Xilinx 表内（封装内已有高频去耦），保留但优先级最低。

## PCB 布局约束（无 `.kicad_pcb`，布局时按此核对）

| 电容 | 位置 |
|---|---|
| 10 µF 0402 | BGA 正下方背面，紧贴对应电源球扇出过孔（0–1 英寸） |
| 47 µF 0603 | 距 BGA 0.5–2 英寸 |
| 100 µF 0805 | 距 BGA 0.5–3 英寸 |
| 330 µF 1210 / 聚合物 | 距 BGA 1–4 英寸，靠近稳压器与 BGA 之间的平面通路 |

- BGA 背面位置先给 10 µF 0402，再放 100 nF；不够时删 100 nF，不删 10 µF。
- 每个电容 GND 与电源各自独立过孔，过孔紧贴焊盘；不共用过孔。
- VCC_PSDDR_PLL 走独立 planelet（≥ 2 mm），磁珠后 10 µF 0402 紧贴球。
- VCCO_PSDDR 的 100 µF 放在 MPSoC 与 LPDDR4 之间，10 µF 0402 在 bank 504 球下。
- 布局完成后：按上表逐颗核对距离；有完整 HDL 后在 PDM GUI 导入 XPE 复算并记录差异。

**10-10 已落到 PCB**：`tools/pdn_mpsoc.py` 按上表放置（全部 10 µF / 2.2 µF / 1 µF 0402 在球下，100 nF 不够时移外圈），并建 L6 电源分割；结果、VCCINT 压降预算与待决项见 [`mpsoc-pdn-layout-2026-10-10.md`](mpsoc-pdn-layout-2026-10-10.md)。
