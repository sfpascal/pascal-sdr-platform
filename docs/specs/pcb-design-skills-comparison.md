# PCB 设计 skill 比较与本仓库采用方式

日期：2026-09-19。比较对象：

1. [sjpiper145/MakerSkillTree](https://github.com/sjpiper145/MakerSkillTree)（含 PCB Design / Electronics / Embedded / Amateur Radio 树）
2. [Keitark/pcba-design-skills](https://github.com/Keitark/pcba-design-skills)（Codex / Claude 的 8 个 PCBA skill）

目的：给 `hardware/kicad/pascal-sdr-min`（XAZU4EV + ADRV9009，10 层）选 **可被 Cursor agent 执行** 的工作流，而不是再收集一份创客海报。

## 结论

**工作流引擎用 Keitark；本板法律用 `pascal-sdr-pcb`；MakerSkillTree 不当 agent skill、不入库。**

| | MakerSkillTree | pcba-design-skills | 本仓库覆盖层 |
|--|----------------|--------------------|----------------|
| 形态 | 可打印六边形能力树（人类点亮） | 8 个模块化 agent skill + 脚本 + 门禁 JSON | Cursor skill + SDR 门禁 |
| 对 agent | 几乎无步骤、无证据、无 KiCad 适配 | 有 | 有 |
| 对本板 | 入门工具意识；高速/RF/HDI 空白 | 通用 PCBA 强，SDR/MPSoC 弱，末端偏嘉立创 | 冻结器件、10 层、JESD、LPDDR4、RF |
| 许可证 | [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) | 代码与原文档 MIT；案例图 CC BY-SA | 本仓库原创 |
| 体积 | 浅克隆约 154 MB（大量无关 PDF） | 约 3 MB | 小 |

## 1. MakerSkillTree

作者 Steph Piper / Maker Queen。PCB Design 树 credits：Cyber City Circuits & Steph Piper。68 条可解析条目（SVG JSON），从「安装软件、焊 0805」到「BGA、ENIG、工厂贴片」。

对本仓库 **可借鉴**：把能力分层（工具 → 工艺 → 高速 → 射频 → 实测），避免把「会画板」和「可发 10 层 HDI」混为一谈。

对本仓库 **不能当规范**：

- 不是 SKILL.md，Cursor 不会按它做审查。
- 条目是创客经历（蚀刻、铝基板、徽章、任意阻焊色、OSHWA、在线卖板）。
- 「自动布线」是进阶格；本板 JESD/LPDDR4/RF 禁止把它当完成条件。
- 「Design a PCB with a real time clock」≠ AD9528/SYSREF。
- Amateur Radio 树是 ham 操作，不是 transceiver PCB。
- NC 许可证：产品仓库不宜二次分发其 PDF/SVG 改编树。

本地完整克隆在 gitignore 的 `.cursor/vendor/MakerSkillTree/`。仓库内只保留原创能力映射：`.cursor/skills/pascal-sdr-pcb/competency-map.md`。

## 2. pcba-design-skills

安装来源：GitHub `main` @ `d41e999`（浅克隆无 tag；README 建议生产钉 `v1.0.0`，更新时再钉）。八个 skill 已复制到 `.cursor/skills/<name>/`（各目录自带 MIT LICENSE）。

| Skill | 产物 | 对本板 |
|-------|------|--------|
| `manage-pcba-program` | `.pcba-workflow/program-state.json` | 采用。协调门禁，不替代专家 |
| `plan-electronic-product` | `product-brief.yaml`, `architecture.md` | 最小系统已冻结；只用来查缺口，不重写范围 |
| `qualify-pcba-sourcing` | `sourcing-lock.csv` | 采用，对照库存四类与外购 |
| `design-and-review-circuit` | `circuit-review.md` | 采用；须叠加电源时序/时钟/JESD |
| `schematic-humanizer` | 可读原理图 + 连通性对比 | 采用；分页按框架 §12 |
| `pcb-layout-review` | `layout-review.json` | 采用；检查单有 RF keepout/阻抗/扇出，无 9009/GTH 专项 |
| `release-pcba-fabrication` | `release-manifest.json` | 采用；归档 `hardware/fabrication/` |
| `operate-jlcpcb-order` | 报价/CPL/下单记录 | **打样采用**：按 [`jlcpcb-hdi-prototype-process.md`](jlcpcb-hdi-prototype-process.md) 填 10 层一阶 HDI。禁止降成无 HDI 标准板 |

优点（值得留下）：

- 可读原理图 ≠ 电路正确；零开路 ≠ 可发板；上传成功 ≠ 贴装正确。
- 改净表/MPN/封装/布线会作废下游。
- KiCad 有连通性脚本与发板适配。
- 替代料、贴装、最终价、付款四类批准分开。

缺口（必须覆盖层补）：

- 案例是消费电子 nescart，不是 MPSoC BGA + ADRV9009。
- 无 LPDDR4、JESD204B、SYSREF 窗口、`VCCINT_VCU`、GTH Quad 约束。
- 层数按成本试探；本板冻结 10 层。
- 末端默认国际站 4 层无 HDI；本仓库改钉嘉立创 HDI 工艺单，不是关掉该 skill。

## 3. 本仓库落地

```
.cursor/skills/
├── pascal-sdr-pcb/          # 本板法律与路由
├── manage-pcba-program/     # 以下八个来自 Keitark MIT
├── plan-electronic-product/
├── qualify-pcba-sourcing/
├── design-and-review-circuit/
├── schematic-humanizer/
├── pcb-layout-review/
├── release-pcba-fabrication/
└── operate-jlcpcb-order/
```

规则：`.cursor/rules/pcb-design.mdc`。工作区产物：`.pcba-workflow/`（gitignore）。

调用顺序：`pascal-sdr-pcb` → 已冻结规格 → 对应 Keitark 专家 → SDR 额外门禁（叠层、HDI/BGA、LPDDR4、JESD、时钟、RF、PDN、固件脚位、上电跳步）。

## 4. 覆盖对照（本板 10 项）

评分是针对 **Pascal 最小系统 PCB** 的适用度，不是上游项目质量。

| 域 | Maker PCB 树 | Keitark | 覆盖后 |
|----|--------------|---------|--------|
| KiCad / 库 / Gerber | 中 | 高 | 高 |
| 原理图架构与可读 | 低 | 高 | 高 |
| MPSoC 电源与时序 | 无 | 中 | 高 |
| LPDDR4 SI | 无 | 低 | 高 |
| JESD / GTH | 无 | 低 | 高 |
| AD9528 / SYSREF | 无 | 低 | 高 |
| 9009 RF 匹配与地 | 无 | 低 | 高 |
| 0.8 mm BGA / HDI | 低（有「用过 BGA」） | 中 | 高 |
| 发板证据与作废 | 低 | 高 | 高 |
| 嘉立创一键下单 | 低 | 高（国际站默认） | 开 HDI 打样；关标准板 |

## 5. 下一步

- 建 `hardware/kicad/pascal-sdr-min` 与 `lib/` 封装时启用 `pascal-sdr-pcb`。
- 第一张原理图用 `schematic-humanizer` + `design-and-review-circuit`，不要先布线。
- 第一版空板按嘉立创 HDI 工艺单打样；`$operate-jlcpcb-order` 只填该工艺，70×50 不当整机板框。
- 上游更新：只覆盖八个 Keitark 目录，不要改 `pascal-sdr-pcb/`。
- 一博 2006 指导书已抽象为 `$yibo-pcb-design-guide`（已校验 overlay）。原 PDF 不入库；不得用其 SDRAM/DDR1、RS-274-D、底层镜像、绿油塞孔覆盖本板 HDI/LPDDR4/JESD。
