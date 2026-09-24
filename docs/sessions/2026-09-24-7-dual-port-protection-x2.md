# 2026-09-24 — 双口保护 ×2 定案

**目标：** 用户拍板双 Type-C 保护前端数量为各 ×2，回写 §13 / 电源架构 / BOM / 就绪度。

## 决策

- **每口一套**：`TPS25730DREFR` / `SQJ479EP` / `BZB84-B16` / 口级 TVS **各 ×2**
- **仍 ×1**：`V15P8HM3`（仅 Nano-Fit）；汇流后二次 OVP/UVLO/OCP 可共用
- **未锁**：`ADS7953` 是否第二片（双口 VBUS 监测通道问题另议）；口级 TVS 具体 MPN；`TPS25730D` strap 择优行为

## 变更文件

- `docs/specs/handheld-terminal-min-system.md` §13
- `docs/specs/power-architecture-2026-09-22.md` §2 / §9
- `docs/specs/bom-audit-2026-09-23.md`
- `docs/specs/schematic-readiness-2026-09-24.md`
- `docs/specs/current-bom-min-system-map.md` §5.x 外购电源行

## 下一步

选型冲刺（buck / VCXO / TVS）；电流预算；OCXO 订货码；strap 复核。
