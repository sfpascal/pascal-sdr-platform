# hardware

原理图与 PCB。本仓库电路设计工具为 **KiCad 10.0**（`D:\Program Files\KiCad\10.0`）。

```
hardware/
├── kicad/        # 原理图、PCB、封装、工程库
├── fabrication/  # Gerber、钻孔、贴装坐标、叠层（发布时归档）
└── imports/      # 若有 Altium / Allegro 外来资料，仅作导入源
```

最小系统框架见 [`docs/specs/minimum-system-hardware-framework.md`](../docs/specs/minimum-system-hardware-framework.md)。周边从 [`docs/specs/current_bom.xlsx`](../docs/specs/current_bom.xlsx) 抽料，对照 [`docs/specs/current-bom-min-system-map.md`](../docs/specs/current-bom-min-system-map.md)。KiCad 工程计划放 `kicad/pascal-sdr-min/`。

XAZU4EV SFVC784 数字岛对照 Trenz **TE0820-05-4DI81MA**（2 GB DDR4 SoM 公开原理图/装配图），内存改为已冻结的 LPDDR4：[`imports/trenz-te0820-05-4di81ma/`](imports/trenz-te0820-05-4di81ma/) 与 [`docs/specs/te0820-xazu4ev-lpddr4-reference.md`](../docs/specs/te0820-xazu4ev-lpddr4-reference.md)。Trenz 源文件只放 `imports/`，不要当本板原理图。

MPSoC ↔ ADRV9009 的 JESD/SPI/SYSREF 对照 ADI **ADRV9009-ZU11EG**（双 9009 RF-SOM，公开 Rev F 原理图 + HDL XDC）：[`imports/adrv9009-zu11eg/`](imports/adrv9009-zu11eg/) 与 [`docs/specs/adrv9009-zu11eg-jesd-reference.md`](../docs/specs/adrv9009-zu11eg-jesd-reference.md)。不要抄 FFVF1517 球位或 HMC7044B。

不要把 `*-backups/`、`fp-info-cache`、自动保存文件提交进 git。3D 外壳配合见 `enclosure/`。

Agent 画板 / 审板：先读 [`.cursor/skills/pascal-sdr-pcb/SKILL.md`](../.cursor/skills/pascal-sdr-pcb/SKILL.md)。工作流引擎来自 Keitark PCBA skills（MIT）；创客技能树不当规范。比较见 [`docs/specs/pcb-design-skills-comparison.md`](../docs/specs/pcb-design-skills-comparison.md)。第一版空板打样工艺：[`docs/specs/jlcpcb-hdi-prototype-process.md`](../docs/specs/jlcpcb-hdi-prototype-process.md)。
