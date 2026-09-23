# 2026-09-21 — 人机口改正面

**目标：** Type-C、灯、开关、屏幕排线固定在正面（操作面）。

## 决策与约束

- **正面**：Type-C、灯、开关（按键/BOOT）、屏幕 20P FPC；另含射频/时钟/MPSoC/电源/风扇。
- **背面不变**：M.2 2230（近 GTR）、ZED-F9P（近 GNSS）；TF / DF40 / UART 默认背面。
- Type-C 在正面时，USB3 SS 由 PS-GTR **短过孔**到座，仍须靠近 XAZU。
- 板框目标仍约 **145 × 68 mm**（短边约 20 mm 人机区）。

## 变更文件

- `docs/specs/handheld-terminal-min-system.md`：§1.2、§4.8、§8.5、§9.1、§14、已决表。
- Canvas：`handheld-board-layout.canvas.tsx`。

## 待办

- 壳体：正面 Type-C / 键 / 灯开窗与屏 FPC 折弯路径。
