# 2026-10-01 · 原理图开工前缺口分析

**目标**：盘点现有工程离开画原理图还差什么。

## 结论与依据

- 器件层面：主芯片、电源主链、时钟、射频、USB、屏电源都已锁；剩小器件（5 颗 LDO、7 处电平转换、比较器 / 分流、POR 监控、两颗晶体）和连接器。
- 挡全面连线的三项 P0：
  1. **MPSoC 逐脚 / bank 规划**：只有 bank 级估算，需要 Vivado I/O 规划和 AMD 封装引脚文件；
  2. **整板上电时序与 EN/PG 链**：17 颗电源器件没有统一的时序图，POR 监控器 MPN 未锁；
  3. **`LP87524-Q1` 订货变体**（本次新发现）：手册订货表只有 `LP875241J/M/S/U` 与 `LP87524T`，默认电压 / 顺序在各自 TRM，文档至今未定后缀。另需 XPE 复核。
- 工程实物：`hardware/kicad/` 无工程、无库；`.pcba-workflow/` 为空，无 `sourcing-lock.csv`。

## 文件

- 新增 `docs/specs/schematic-readiness-2026-10-01.md`（取代 09-24 版）
- 修文档漂移：`handheld-terminal-min-system.md` §13 已决表（预轨、`TPS82085` ×4、VCXO 供电）；`current-bom-min-system-map.md` §5.2 / §5.3；`minimum-system-hardware-framework.md` §12 加作废框；`schematic-readiness-2026-09-24.md` 加取代框
- 索引：`docs/specs/README.md`、`docs/CATALOG.md`

## 待决 / 下一步

1. 建 KiCad 工程，取 `xazu4evsfvc784pkg.txt`，开 Vivado I/O 规划（工程放 D:）。
2. 下载 `LP87524-Q1` 各变体 TRM 选型；跑 XPE。
3. 写上电时序文档并锁 POR 监控器。
4. 用户拍板：HD bank 是否 3.3 V；TF 3.3 V 还是 UHS-I；DF40 扩展座是否保留；5 V 维护模式做不做。
