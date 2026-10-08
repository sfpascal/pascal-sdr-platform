# 2026-10-09 原理图开画复查

- **标题**：重新检查原理图开画卡点、器件就绪与校验
- **目标**：在 10-08 之后三处变更（`NCV59744`、VIN MLCC、Option A 测试口保护）基础上，复查能否开画、器件符号 / 封装 / 手册 / 锁料是否就绪。

## 决定与约束

- 结论：**01–14 页无开画卡点**。BOM 冻结（`AD9545` 货源、41 项主料未锁）和 PCB 布局（RF 口坐标、板框、天线频段）仍 BLOCKED，但不挡原理图。
- 锁料表 21 行 `pinout_verified = no` 是标记滞后：焊盘在 `footprint-audit-2026-10-08` 已核。本次逐颗对照 KiCad 符号脚号、封装焊盘和手册，确认后回填为 `yes`，证据写进 `notes`；U0110 补填 WLCSP-25 封装。
- 01 页 Option A 还剩 `LTC4368` RETRY / FAULT、`LM74700` VCAP / EN 四处接法，列为画图时补。
- 10-08 文档把晶体、晶振、磁珠、`BAT54S/J`、电感手册列为"缺"，是旧脚本没登记已有目录导致的误报。这些手册都已在 `docs/datasheet/` 下。

## 文件

- 新增 `docs/specs/schematic-readiness-2026-10-09.md`（现行结论与门禁）
- `docs/specs/schematic-readiness-2026-10-08.md`：顶部加取代说明
- `docs/specs/README.md`：索引改为 10-09 现行
- `.pcba-workflow/sourcing-lock.csv`：21 行引脚核验回填，U0110 封装
- 本地工具（不入库）：`D:\pascal-build\bom_cover2.py`、`pin_check_small.py`、`lock_pinout_backfill.py`

## 待办

- 画 02 / 03 页时算 21 路反馈电阻，回填 `power-budget` §6。
- 画 04 页时定 `AD9528` OUTn 和 `AD9545` → `AD9528` REFA 的耦合方式。
- 画 01 页时定 Option A 四个控制脚，回填 `vin-protection-stock-eval` §5。
- 采购：`AD9545` 走 ADI 分销；确认 `ML414H IV01E` 客供数量；BOM 冻结前把 41 项主料补进锁料表。
- 用户：RF 口坐标、板框、主天线频段、GNSS 天线方案。
