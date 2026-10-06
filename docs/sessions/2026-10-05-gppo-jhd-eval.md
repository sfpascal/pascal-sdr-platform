# 2026-10-05：板端 SSMP 座三选一评估（GPPO-JHD10 / 12 / 20R）

**目标**：用户给出 Gwave 三款 GPPO（Mini-SMP）板端公头，要求结合应用与板子现状评估。

## 结论与决定

- 推荐 **`GPPO-JHD12`**：外形与已锁 `JL-SSMP-JHD02B` 相同，可互为备份；图纸有 PCB 布局（槽 3.15 × 4.2、信号 0.4 / 1.3），解决了 SSMP 缺封装数据的问题。
- `GPPO-JHD20R` 备选：VSWR 1.2、槽最浅，但伸出板边约 1.8，焊脚落点不清；本板只到 6 GHz，用不上这点回损优势。
- `GPPO-JHD10` 不用：最长、槽最深，焊接区 5 mm 宽且槽壁要金属化，挤占 7 口射频边。
- **更正**：`JL-SSMP-JHD02B` 也是板边开槽嵌入式（槽壁为焊接区），不是“板边表贴”；“壳体高 4.2”实为槽深。
- 仍待确认（未拍板）：
  - Gwave 三款擒纵类型（本板要求全擒纵）。
  - 嘉立创 10 层 HDI 能否做板边开槽 + 槽壁金属化。
  - 用户最终选型。

## 改动文件

- 新增：
  - `docs/datasheet/GPPO-JHD/`（三份 PDF + README）
  - `docs/specs/rf-connector-gppo-jhd-eval-2026-10-05.md`
- 修改：
  - `docs/specs/rf-connector-jlink-ssmp-2026-09-25.md`（顶部更正）
  - `docs/specs/kicad-library-readiness-2026-10-01.md` §8.3 SSMP 行
  - `docs/specs/README.md`、`docs/CATALOG.md`

## 下一步

1. 问 Gwave 擒纵 / 交期 / MOQ。
2. 问极连槽壁金属化要求与焊接区形状。
3. 问嘉立创槽壁金属化工艺。
4. 拍板后按 JHD12 图纸建 `pascal:` 封装。
