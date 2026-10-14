# 2026-10-15 提交与原理图复核

**目标：** 提交 10-14/15 PCB 与准入文档批次；复核原理图是否仍有连通/ERC 问题。

## 决策与约束

- 提交范围：PCB（扇出/净空/netclass/courtyard/短路清理）、工具脚本、准入/handbook/remediation、会话记录、位号图；不含备份 zip / `__pycache__`。
- 原理图本批**未改**；检查为回归确认。

## 原理图检查结果

| 检查 | 结果 |
|---|---|
| `selftest.py` | 25 sheets；242/242 跨页网；**problems 0** |
| `conncheck.py` | intent pins 4125；missing/conflict/short/open **全 0** |
| KiCad ERC | **412** 条：Errors **408** / Warnings **4**（`D:/pascal-build/pcb/erc_report_2026-10-15.rpt`） |

ERC 分类：408 条 `pin_not_connected` 全部为生成器路由令牌 `RT*` 故意悬空脚（流程噪声）；4 条 warning 为既有 `pin_to_pin`（与 2026-10-12 复审一致）。**无新增真实连通缺陷。**

conncheck 信息项（非缺陷）：若干 `SINGLE`（单端 ADC/设定脚）；`U0501`/`U0901` 多页符号为预期。

## 未决

- ERC `RT*` 噪声释放前应显式豁免或改 NC，避免淹没真错误。
- OPEN 项仍是 F05 动态 / F06 / F24 / F25 / F30 证据等（见 `2026-10-15-nogo-solutions.md`），不是网表错误。
