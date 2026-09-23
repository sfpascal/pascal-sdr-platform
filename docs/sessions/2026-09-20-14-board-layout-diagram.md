# 2026-09-20 — 板载布局示意图

**目标：** 输出最终板载元件布局概念示意图（155×68 mm，六次修订冻结前提）。

## 决策与约束

- 顶视五区轴向：射频 38 → 时钟 16 → 数字 42 → 电源/风 28 → 人机/IO 32（mm）。
- M.2 2230 可插拔在右端；AMOLED 经 FPC 外置，不占主板。
- 图为概念分区，非焊盘坐标冻结。

## 变更文件

- `docs/specs/handheld-terminal-min-system.md`：新增 §14.9 ASCII 布局示意。
- Cursor canvas：`handheld-board-layout.canvas.tsx`（交互顶视图）。

## 待办

- 壳体口位定稿后把示意改成带安装孔的布局草图。
