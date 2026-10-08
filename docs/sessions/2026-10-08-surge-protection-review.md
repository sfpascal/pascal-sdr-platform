# 2026-10-08 浪涌保护方案审查

**目标**：检查现有系统输入浪涌 / 瞬态保护方案，并按用户决定落实修改（用户："检查现有系统浪涌保护方案"）。

## 决定与约束

- 原理图未绘制，按文档 + 手册数值做方案级审查。
- 发现两条 Major：
  - Nano-Fit 测试口 / VIN 节点没有正向钳位，热插振铃可能超过 `TPS259474L` 和 `TPS25730` PPHV 的 28 V。
  - Type-C VBUS 缺 `TPS25730` §8.5 推荐的对地肖特基。
- "实验室误接 24 V 不会炸"只对稳态成立。
- 用户确认四项全部按推荐执行：
  - S1：VIN 加 `TVS2200DRVR` 和 `EEE-FK1V470P` 47 µF 铝电解；测试口限 ≤ 20 V，放弃 24 V 误接。
  - S2：C1 / C2 VBUS 各加 `SS34`（C8678）。
  - S3：撤 `SQJ479EP` + `BZB84-B16`（各 ×2），反灌由 `TPS25730D` 的 RCP 阻断。
  - S4：风扇 TACH / PWM 加 `TPD1E10B06DPYR` ×2。
- 更正：TF 卡座 10-07 已定不加 ESD（`NXS0506GU` 自带），审查初稿误列，已改。
- `TPS259474L` OUT 留一个 DNP 肖特基位（手册 p63）。

## 文件

- 新增 `docs/specs/surge-protection-review-2026-10-08.md`。
- 新增 `docs/datasheet/SS34/`、`docs/datasheet/EEE-FK1V470P/`（PDF 经 LCSC 下载）。
- 改 `power-architecture`、`port-tvs`、`small-parts-lock`、`connectors-fpc-b2b-fan`、`handheld-terminal-min-system`、`bom-audit`、`current-bom-min-system-map`、`kicad-library-readiness`、`power-budget`、`tps25730-strap-eval`、`footprint-audit`、`docs/datasheet/README.md`。
- 锁料表 `.pcba-workflow/sourcing-lock.csv`：
  - `TPD1E10B06DPYR` 3 → 5。
  - 新增 `SS34`、VIN `TVS2200DRVR`、`EEE-FK1V470P` 三行。

## 待办

- 画 01 页后按网表复查浪涌链路（TVS / 肖特基贴座、GND 过孔）。
- `EEE-FK1V470P` 高 5.8 mm，布局时核对壳体限高。
- 锁料表原有行的校验错误（费用为空、3D 未核等）未在本次处理。
