# 2026-09-21 — M.2/外接口背面就近布局

**目标：** 收紧分散的顶视分区；评估 M.2 2230 贴 XAZU 就近或背面；外接口排线改背面。

## 决策与约束

- **M.2 2230（非 2330）**：优先 **板背面、贴 XAZU / PS-GTR 就近**——PCIe Gen2×2 SI；底盖开盖换盘。
- **外接口排线座**（USB-C、TF、FPC20、DF40、UART 等）改 **背面**；顶面只留射频/时钟/数字芯/电源/风扇/键灯。
- USB3 SS 与 PCIe 同属 Bank 505，USB-C 亦宜同侧近 GTR。
- 顶面取消独立「人机/IO 32 mm」条带 → 目标板框下调为 **约 145 × 68 mm**。

## 变更文件

- `docs/specs/handheld-terminal-min-system.md`：§1.2、§8.3/8.5、§14（七次）、已决表、§15。
- Canvas：`handheld-board-layout.canvas.tsx`（顶/背双视图）。

## 待办

- 底盖换盘行程与背面风道/导热在 `enclosure/` 核对。
- 布局评审：GTR 差分过孔与 LPDDR 过孔区错开。
