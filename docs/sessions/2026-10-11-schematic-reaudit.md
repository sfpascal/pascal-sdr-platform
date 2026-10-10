# 2026-10-11 原理图全量复审

- 日期：2026-10-11
- 会话：原理图全量复审
- 目标：在缩板提交 `a18e4be` 之后，重新检查现行原理图的电气正确性。

## 结论

- 门禁 `USER_REVIEW`。没有新的严重或重要缺陷。
- conncheck 4032 脚 0 问题；selftest 242 网 0 问题；ERC 0 错误 / 4 条已知警告。
- 10-09 全审之后的射频电源（ADP1763 / ADM7154）和小型化换型，对照手册后与原理图一致。

## 决策与约束

- 只审查，不改原理图。
- TPS709 EN 悬空是手册允许的（300 nA 内部上拉，且不要接 VIN），不是缺陷。
- TPS62916 S-CONF 接 GND：1 MHz、输出放电关闭。电源时序文档只要求 TPS82085 / TPS62913 放电，不冲突。
- PMEG4030ER 阴极在符号脚 1 / 封装焊盘 1，接 VBUS。
- 仍开放：射频匹配取值等频段、固件三条约束。采购关口同日关闭，见 `2026-10-11-sourcing-stock-lock.md`。

## 改动文件

- `.pcba-workflow/circuit-review.md`：第七轮，状态改为 `USER_REVIEW`。
- `docs/specs/schematic-readiness-2026-10-09.md`、`docs/specs/README.md`、`docs/CATALOG.md`：开画记录改为指向第七轮。
- 原理图未改。电源树 / 时钟树 HTML 与电源、时钟 spec 已查无需改。

## 待办

- 工作频段确定后重算射频 π 与 TX 巴伦 CT。
- 固件按审查记录的三条约束实现。
- 采购关口已由同日决定关闭：各器件手头有料，见 `2026-10-11-sourcing-stock-lock.md`。
