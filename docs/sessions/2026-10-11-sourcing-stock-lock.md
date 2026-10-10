# 2026-10-11 手头有料，采购不再挡锁定

- 日期：2026-10-11
- 会话：锁料表按手头库存锁定
- 目标：用户确认各器件手头都有料，采购和库存不再作为锁定的阻塞。

## 决定

- 锁料表里仍停在采购上的 8 行改为客供：`supplier_part_number` 记 `customer stock (user-confirmed ≥ order, 2026-10-11)`，库存数等于本批订货量，单价和费用记 0，状态改为 PASS。
- 涉及：`STM32G071EBY6TR`、`CVHD-950X-122.880`、`MT53D512M32D2DS-053 AUT:D`、`RV-3028-C7`、`SGM3833BYTQ16G/TR`、`ROM1490X`、`UT12113-1240H-7H`、`GPPO-JHD12`。
- 型号不改。LPDDR4 仍记厂家 EOL，SGM3833 仍记 NRND。这是生命周期事实，不是缺货。
- 10 板物料合计由约 USD 32 377 降到 31 277（这 8 行不再计入购买费用）。

## 校验

- `validate_sourcing_lock.py`（`--as-of 2026-10-11T02:47:00+08:00`）：216 行、976 个位号，状态字段全部 PASS。
- 剩余 3 条错误都在生命周期：第 159 行 LPDDR4「不可订 / PASS 要求 active」，第 213 行 SGM3833「PASS 要求 active」。没有库存低于订货量的错误。

## 改动文件

- `.pcba-workflow/sourcing-lock.csv`
- `.pcba-workflow/circuit-review.md`：第七轮去掉「采购挡锁定」。
- `docs/specs/schematic-readiness-2026-10-09.md`、`docs/specs/README.md`、`docs/CATALOG.md`：BOM 采购关口改为本批已锁定。
- `docs/sessions/2026-10-11-schematic-reaudit.md`：待办改为指向本文。
- 原理图未改。电源树、时钟树已查无需改。

## 待办

- 下一批若要新购 LPDDR4 或 SGM3833，再单独立项；本批用手头料。
- 射频匹配取值和固件三条约束仍开放，与采购无关。
