# 2026-09-25 — 板端射频座取舍

**目标：** 在极连 `JL-SSMP-JHD02B`（全擒纵）与 `JL-SMP-JHD01B-L`（半擒纵）之间取舍。

## 决策

- **锁 `JL-SSMP-JHD02B` ×8**（SSMP 公、全擒纵、板边）。替代原 `GPPO-JHD1`，同族换厂号。
- **否决 `JL-SMP-JHD01B-L`**：这是标准 **SMP**，不是 SSMP 的半擒纵版；跳线不互通，本体更宽，半擒纵也不适合机内常驻跳线。
- 6 GHz 上两款电气都够；取 SSMP 是密排、厚度、互配、留线。
- 跳线必须 SSMP 母 → SMA，料号仍 USER_REVIEW。

## 文件

- 选型：`docs/specs/rf-connector-jlink-ssmp-2026-09-25.md`
- 官网图：`docs/datasheet/JL-SSMP-JHD02B/`、`JL-SMP-JHD01B-L/`（对照）
- 回写 handheld §9.5 / 就绪度 / 壳体口评法 / CATALOG

## 未决

SSMP→SMA 跳线订货号；壳体口坐标。布局仍 BLOCKED。
