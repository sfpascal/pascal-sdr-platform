# 2026-09-21 — ADI 双岛布局优化

**目标：** 参考 ADI ADRV9009 验证板实际分区，整板除射频模块外高度集成、美观紧凑。

## 决策与约束

- 对标 **ADRV9009-W/PCBZ**（UG-1295 / EVAL）与 **ADRV9009-ZU11EG RF-SOM**（仓库 imports）。
- 布局改为 **RF 岛（≈52 mm，留白分腔）+ DIG 岛（≈88 mm，高密度）**，取消五段散铺。
- DIG：SoC+LPDDR+电源网格；人机短边直线阵列（Type-C/开关/灯/FPC）。
- 背面：F9P@GNSS 角、M.2@GTR 下。
- 不抄：双片 9009、HMC7044、SEARAY、FFVF1517。
- 目标板框下调为 **约 140 × 68 mm**。

## 变更文件

- `docs/specs/handheld-terminal-min-system.md`：§1.2、§14（八次）、已决表、§15。
- Canvas：`handheld-board-layout.canvas.tsx`。

## 待办

- KiCad 布局开工时按 RF 岛先布原则走 DRC/腔墙。
- 壳体射频口间距复核 RF 岛宽度。
