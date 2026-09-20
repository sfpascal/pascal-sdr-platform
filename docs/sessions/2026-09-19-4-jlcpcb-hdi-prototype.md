# 2026-09-19 嘉立创 HDI 打样工艺钉入

- 日期：2026-09-19
- 标题：把嘉立创 PCB 工艺信息接到最小系统打样 DFM
- 目标：用 `docs/manuals/嘉立创PCB工艺信息.txt` 作为第一版空板打样标准，纠正「嘉立创=无 HDI 标准板」的假设。

## 决策

- 该文件是 **10 层一阶 HDI 盲埋孔 + 自定义阻抗 + 盘中孔 + 沉金**，不是 4–8 层标准板。打样允许 `$operate-jlcpcb-order`，但必须逐项对齐工艺单。
- 采用：S1000-2M TG170、1.6 mm、内外 1 oz、绿阻焊白字符、塞树脂、AOI+飞针、钢网、生产稿多次确认。
- **不冻结** 70 mm × 50 mm。TE0820 数字岛已是 40×50，整机再加 9009/SMA/电源，不能塞进该下单栏。
- 0.25/0.3 mm 是机械通孔；激光微孔直径工艺单未写，layout 前 `USER_REVIEW`。
- 「工业/消费/其他」只是下单分类，不是 IPC Class 3。

## 改动文件

- 新增 `docs/specs/jlcpcb-hdi-prototype-process.md`
- 更新 `pascal-sdr-pcb` skill / `sdr-gates.md`（`fab_jlc_hdi_proto`）、`.cursor/rules/pcb-design.mdc`
- 更新最小系统框架 §11、可行性 §6.2、skill 比较、hardware/manuals README

## 下一步

- 向嘉立创要一阶激光孔径与 10 层 S1000-2M 阻抗线宽表，再布 0.8 mm BGA
- 整机板框在 layout 冻结后回填工艺单，不要按 70×50 画
