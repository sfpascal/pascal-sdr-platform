# 2026-10-14 画 PCB 前准备复确认

- 标题：重新确认画 PCB 前准备工作是否就绪
- 目标：用现行原理图、锁料和 PCB 起点核对开工门禁，不开始布线

## 决定和约束

- 准备工作没有全部就绪。机械/功能细排和三颗 BGA 的电源/地扇出仍是 CONDITIONAL GO。普通低速布线、LPDDR4/JESD/RF/电源关键布线、placement freeze 和发板都是 NO-GO。
- 本次重跑：`selftest.py` 25 张图、242 个跨页网、0 问题；`conncheck.py` 4125 个意图脚，missing/conflict/short/open 全为 0。
- 锁料表 218 行：213 PASS、5 USER_REVIEW（J1201、J1202、T0401、U0701、U1201）、0 BLOCKED。100 pF 行是手工拆出的已锁料号，没有重跑 `sourcing_lock.py` reconcile。
- PCB：1154 个封装，0 条走线，0 个过孔。工程内 10 个 netclass、48 条图案。未重跑 ERC 和 DRC；上次记录仍是 78 warning、0 几何 error、499 个未连接。
- 仍挡住关键布线和冻结的项：F28 43 nH、F29 100 pF 未签核、F05 动态、F06 −52 mV、F30 缺综合报告、F24/F25、J1201/J1202 客户图、叠层 Dk 回签、VCXO/去耦/ULPI/体电容未归位、BGA 电源地未扇出。

## 改过的文件

- `docs/specs/pcb-start-readiness-2026-10-12.md`：写入 2026-10-14 复确认，改掉 217 行和“netclass 仍漏配”这两处过时说法。
- `docs/specs/pcb-layout-handbook-2026-10-11.md`：布线顺序第 4 步改为 netclass 已写入、布线前再复核。

## 文档同步

- 电源树、时钟树 HTML：已查，本轮没有改电源或时钟，无需改。
- 位号对照图：没有改位号、器件、层或坐标，未重出。

## 未关闭

- 下一件能做的板级工作是 §5.4 归位和 BGA 电源/地扇出，不是普通信号布线。
