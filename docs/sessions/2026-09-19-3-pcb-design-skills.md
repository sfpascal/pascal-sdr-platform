# 2026-09-19 PCB 设计 skill 比较与落地

- 日期：2026-09-19
- 标题：下载并比较 MakerSkillTree 与 pcba-design-skills
- 目标：为本仓库 SDR PCB（KiCad 10，XAZU4EV + ADRV9009 最小系统）选择可执行的 Cursor skill，而不是再收集创客海报。

## 决策

- **工作流引擎**：Keitark/pcba-design-skills（MIT，`main` @ `d41e999`）。八个 skill 复制进 `.cursor/skills/`。
- **本板法律**：新建 `pascal-sdr-pcb`（冻结 10 层、JESD、LPDDR4、RF、PDN、固件脚位、上电跳步）。产品板默认不走嘉立创 skill。
- **MakerSkillTree**：人类能力分层可参考；不是 agent skill。CC BY-NC-SA 4.0，全仓约 154 MB，**不入库**。PCB 树偏创客（蚀刻、徽章、自动布线进阶格），无 GTH/JESD/SYSREF/9009。
- 本地克隆放 gitignore 的 `.cursor/vendor/`。工作区产物 `.pcba-workflow/` 也不提交。

## 改动文件

- 新增 `.cursor/skills/`：Keitark 八件套 + `pascal-sdr-pcb/`
- 新增 `.cursor/rules/pcb-design.mdc`
- 新增 `docs/specs/pcb-design-skills-comparison.md`
- 更新 `docs/specs/README.md`、`hardware/README.md`、`hardware/kicad/README.md`、`.gitignore`

## 下一步

- 建 `hardware/kicad/pascal-sdr-min` 时启用 `pascal-sdr-pcb`
- 第一张原理图走 schematic-humanizer + design-and-review-circuit
- 10 层阻抗 + HDI 向板厂询价，不要把 `$operate-jlcpcb-order` 当产品路径
- 上游更新只覆盖八个 Keitark 目录，钉 tag 后替换
