# Cursor skills for Pascal SDR PCB

本目录是 **Cursor 工程技能**。做原理图、PCB、BOM、发板时先读 [`pascal-sdr-pcb/SKILL.md`](pascal-sdr-pcb/SKILL.md)，再按需调用下列 Keitark 专家技能。

## 采用决策（2026-09-19）

| 来源 | 角色 | 是否进仓库技能 |
|------|------|----------------|
| [Keitark/pcba-design-skills](https://github.com/Keitark/pcba-design-skills) `d41e999` | Agent 工作流引擎：门禁、证据、KiCad 适配、发板清单 | 是（MIT，整目录复制） |
| [sjpiper145/MakerSkillTree](https://github.com/sjpiper145/MakerSkillTree) PCB Design tree | 人类能力地图；偏创客/手工，不是 agent skill | 否（CC BY-NC-SA 4.0，且覆盖面不够 SDR） |

完整比较见 [`docs/specs/pcb-design-skills-comparison.md`](../../docs/specs/pcb-design-skills-comparison.md)。本板约束见 [`pascal-sdr-pcb/sdr-gates.md`](pascal-sdr-pcb/sdr-gates.md)。

## Keitark 八件套（已安装）

来源：`.agents/skills/<name>/` → 本目录同名文件夹。许可证见各目录 `LICENSE`（MIT）。

| Skill | 本仓库用途 |
|-------|------------|
| `plan-electronic-product` | 对照已冻结的最小系统框架，不要重写产品定义 |
| `qualify-pcba-sourcing` | 对照 `docs/specs/current-bom-min-system-map.md` 锁料 |
| `design-and-review-circuit` | 电源树、复位、时钟、JESD 电气审查 |
| `schematic-humanizer` | KiCad 分页可读性；不得改连通性 |
| `pcb-layout-review` | 10 层叠层、BGA 扇出、差分/RF；禁止对 JESD/LPDDR4 自动布线当完成 |
| `release-pcba-fabrication` | Gerber/钻孔/BOM/CPL/`hardware/fabrication/` |
| `operate-jlcpcb-order` | 打样按嘉立创 HDI 工艺单填表；禁止无 HDI/无阻抗标准板 |
| `manage-pcba-program` | 门禁协调；产物默认 `.pcba-workflow/` |

## 更新上游

不要在复制来的八个目录里改业务规则。Pascal 约束只写在 `pascal-sdr-pcb/`。

```powershell
git clone --depth 1 https://github.com/Keitark/pcba-design-skills.git
# 核对 LICENSE 仍为 MIT 后，覆盖 .cursor/skills 下同名八个目录
# 保留 pascal-sdr-pcb/
```

本地完整克隆（含 MakerSkillTree PDF，不入库）在 gitignore 的 `.cursor/vendor/`。

## 仓库本地技能（非 Keitark）

| Skill | 本仓库用途 |
|-------|------------|
| `pascal-sdr-pcb` | 本板冻结约束与专家技能路由 |
| `yibo-pcb-design-guide` | 一博 2006 指导书的 **已校验** DFM/布局 overlay。原 PDF 机密且过时，不入库；线宽、Gerber 镜像、SDRAM/DDR1、绿油塞孔不得覆盖 HDI/LPDDR4/JESD 门禁 |
