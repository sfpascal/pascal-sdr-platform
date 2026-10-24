# 评估完成矩阵（2026-10-23）

> 盘点冻结表 / circuit-review F01–F30 / remediation P0–P1 全部评估项。  
> 分类：**(a) 纸面已关**（仓库已有证据，不声称台架实测）｜**(b) DRAFT 计划 + USER_REVIEW / 首板依赖**｜**(c) BLOCKED**（明确阻塞）。  
> **禁止：** 虚构实验室量测；RF/JESD/入口大电流铜冻结；git commit。  
> 交互版 Canvas 由父代理同步；本文件为本机 MD 基线。  
> **剩余开放总表：** [remaining-open-sweep-2026-10-24.md](remaining-open-sweep-2026-10-24.md)（2026-10-24）。
> **纸面关不掉处理：** [blocked-items-handling-2026-10-25.md](blocked-items-handling-2026-10-25.md)（2026-10-25）。

**总览（本轮）：** 纸面已关 **22**｜计划/审签依赖 **12**｜阻塞首硅 **6**（见 §3）。**供应门永久关闭**（[`supply-freeze-confirmation-2026-10-23.md`](supply-freeze-confirmation-2026-10-23.md)，2026-10-23 Fei）→ EOL/AVL/买家纸面不再挡。若干项同时属「计划已写 + 铜仍 NO-GO」，矩阵按**能否关 finding 纸面结论**计数，铜门禁另列。

---

## 1. Finding 矩阵

| ID | 主题 | 状态桶 | 证据路径 | 下一步 | 纸面可关？ |
|---|---|---|---|---|---|
| F01 | RF 首测频段 A1/A2 | **(a) 已冻** | [application-freeze-table-2026-10-23.md](application-freeze-table-2026-10-23.md) §2.1；π stub [
f-pi-plan-a1-a2-2026-10-23.md](rf-pi-plan-a1-a2-2026-10-23.md) | 成板 VNA/EVM 后填 π；铜 NO-GO | **是**（频段契约） |
| F02 | J1201 客户 2D/STEP | **(b) conditional** | 归档勾选 [f02-f03-connector-archive-2026-10-23.md](f02-f03-connector-archive-2026-10-23.md) | 官方 2D/STEP+插合；供应冻结≠关闭 | 否 |
02-f03-connector-archive-2026-10-23.md](f02-f03-connector-archive-2026-10-23.md) | 归档官方 2D/STEP + 首件插合 | 否（缺客户图） |
| F03 | J1202 客户 2D | **(b) conditional** | 同上归档勾选 | 同 F02 | 否 |
| F04 | PS_REF_CLK 边沿 | **(b) DRAFT** | 计划+探点表 [f04-ps-ref-clk-plan-2026-10-23.md](f04-ps-ref-clk-plan-2026-10-23.md)（`REFCLK.PS_REF_CLK`） | 球端波形或换料 | 计划是；finding 否 |
04-ps-ref-clk-plan-2026-10-23.md](f04-ps-ref-clk-plan-2026-10-23.md) | 首板测边沿或换料 | 否（需波形/换料） |
| F05 | 屏 40 MHz 动态 | **(b) DRAFT** | DC PASS；首板表 [f05-display-dynamic-plan-2026-10-23.md](f05-display-dynamic-plan-2026-10-23.md) | 近端/远端示波；串阻终值；链 F02 | DC 是；动态否 |
05-display-dynamic-plan-2026-10-23.md](f05-display-dynamic-plan-2026-10-23.md) | lumped-C / 首板波形；串阻终值 | DC 是；动态否 |
| F06 | SYNCIN 共模 −52 mV | **(b) PROBE** | Path B；[f06-probe-checklist-2026-10-24.md](f06-probe-checklist-2026-10-24.md)：**原理图 TP0962–65 已加**；**布局 OPEN**；[f06-close-path-2026-10-23.md](f06-close-path-2026-10-23.md) | PCB 靠 SYNCIN 放置；首板示波 | 探点原理图是；finding/铜否 |
06-status-2026-10-23.md](f06-status-2026-10-23.md)；[
06-close-path-2026-10-23.md](f06-close-path-2026-10-23.md) | 首板探点；铜 NO-GO | 路径是；finding 否 |
| F07 | 完整 PDM/XPE | **(b) DRAFT** | 指针 [f07-pdm-xpe-pointer-2026-10-24.md](f07-pdm-xpe-pointer-2026-10-24.md)；验证工程 report_power ≠ 关闭 | 产品 HDL 后 PDM；链 `JESD_4LANE` | 否 |
| F08 | EOL/NRND 伪 PASS | **(a) fixed** | sourcing normalize；供应冻结+豁免 [eol-exemption-d9wrw-sgm3833-2026-10-23.md](eol-exemption-d9wrw-sgm3833-2026-10-23.md) | 量产替代仍按门禁 | **是**（本批流程） |
| F09 | ERC/conncheck | **(a) verified** | circuit-review F09；conncheck 4125/0 | 电气变更后重跑 | **是** |
| F10 | RTC 备份网络 | **(a) fixed** | circuit-review F10 | 首板后备电流核 | **是** |
| F11 | USB3320 ID | **(a) fixed** | circuit-review F11 | — | **是** |
| F12 | 固件 bring-up 契约 | **(a) 审签** | [
irmware-bringup-contract-2026-10-23.md](firmware-bringup-contract-2026-10-23.md) | 实现示波/读回证据 | 书面是；实现否 |
| F13 | 风扇热控 MCU_PID | **(a) 契约已冻** | SIGNED 2026-10-24：CUSTOM/MCU_PID + FAILSAFE=FULL；`G071_SCOPE=SUPERVISOR_THERMAL`；[f13-stm32g071-fan-pid-feasibility-2026-10-24.md](f13-stm32g071-fan-pid-feasibility-2026-10-24.md)；审签包/契约已勾 | 固件状态机+0x30；**首板验 0% 真停** | **是**（契约）；实现/0% 否 |
| F14 | TC2050 pin9 | **(a) 契约已冻** | SIGNED 2026-10-24：`F14=LABEL`；[f13-f15-contract-review-packet-2026-10-23.md](f13-f15-contract-review-packet-2026-10-23.md)；[f13-f15-interface-contracts-2026-10-23.md](f13-f15-interface-contracts-2026-10-23.md) | 落地 stub [f14-silkscreen-manual-stub-2026-10-24.md](f14-silkscreen-manual-stub-2026-10-24.md)；PCB 文字层/手册仍跟踪 | **是**（契约）；文档落地跟踪 |
| F15 | B2B 冷插拔 | **(a) 契约已冻** | SIGNED 2026-10-24：`F15=COLD`；HOT 仅 [f15-hotplug-delta-plan-2026-10-24.md](f15-hotplug-delta-plan-2026-10-24.md) 改版备忘；审签包/契约已勾 | 装配 stub [f15-cold-plug-assembly-note-2026-10-24.md](f15-cold-plug-assembly-note-2026-10-24.md)；正式规范仍跟踪 | **是**（契约）；文档跟踪 |
| F16–F23 | RF/时钟/去耦等已修项 | **(a) fixed** | circuit-review 各行 | 布线邻近复核 | **是** |
| F24 | 入口浪涌 TVS/FET | **(b) 锁料+改图文本** | 文本已齐；纸面状态 [f24-pad-uis-paper-status-2026-10-24.md](f24-pad-uis-paper-status-2026-10-24.md)；UIS 判据 [f24-uis-pulse-plan-2026-10-23.md](f24-uis-pulse-plan-2026-10-23.md) | **PAD 几何 + UIS 台架**；入口铜 NO-GO | 选型/文本是；PAD/UIS/铜否 |
24-replacement-candidates-2026-10-23.md](f24-replacement-candidates-2026-10-23.md)；sourcing/UIS/checklist | FET 客供；PAD/UIS；**入口铜 NO-GO** | 选型是；铜否 |
| F25-PWR | 电源环路/Ceff/热 | **(b) DRAFT** | 大纲+归档对照 [f25-pwr-eval-outline-2026-10-23.md](f25-pwr-eval-outline-2026-10-23.md) §5–§6 | 补偿/Ceff 曲线/首板；**电源铜 NO-GO** | 索引是；关闭否 |
25-pwr-eval-outline-2026-10-23.md](f25-pwr-eval-outline-2026-10-23.md) | 角点表+工具仿真+首板阶跃 | 否 |
| F25-SI | LPDDR/JESD/USB3/PCIe | **(c) BLOCKED** | 开门条件 [f25-si-blocked-checklist-2026-10-24.md](f25-si-blocked-checklist-2026-10-24.md) | 叠层回签+SI；关键铜 NO-GO | 否 |
| F26 | ZED-F9P 手册 | **(a) fixed** | circuit-review F26 | — | **是** |
| F27 | M.2 PET/PER | **(a) fixed** | circuit-review F27；conncheck | — | **是** |
| F28 | TX choke TCCH | **(b) DRAFT** | 器件 PASS；板级输入表 [f28-f29-board-sim-plan-2026-10-23.md](f28-f29-board-sim-plan-2026-10-23.md) §5 | PCB/GPPO+VNA；RF 铜 NO-GO | 器件是；板级否 |
28-f29-board-sim-plan-2026-10-23.md](f28-f29-board-sim-plan-2026-10-23.md)；[
f-frontend-simulation-2026-10-12.md](rf-frontend-simulation-2026-10-12.md) | PCB/GPPO+VNA；**RF 铜 NO-GO** | 器件是；板级否 |
| F29 | 100 pF 隔直 | **(b) DRAFT** | 同上 §5 | 同 F28 | 器件是；板级否 |
| F30 | DIFF_TERM 100 Ω | **(a) 证据齐** | [
30-diff-term-io-evidence-2026-10-23.md](f30-diff-term-io-evidence-2026-10-23.md) | 可选刷新综合；**高速铜 NO-GO** | **是**（I/O 属性） |
| EOL | D9WRW / SGM3833B | **(a) 供应冻结** | [`supply-freeze-confirmation-2026-10-23.md`](supply-freeze-confirmation-2026-10-23.md)；[`eol-exemption-d9wrw-sgm3833-2026-10-23.md`](eol-exemption-d9wrw-sgm3833-2026-10-23.md) | 量产替代备忘非阻塞；**不再**评估供应 | **是**（本批供应维） |
| CY | ~25 courtyard | **(b) USER_REVIEW** | 勾选模板 [courtyard-user-review-plan-2026-10-23.md](courtyard-user-review-plan-2026-10-23.md) §4 | 人工核距+豁免；禁侵关键走廊 | 否 |
| HDL | 200 MHz JESD / GTH | **(a) GTH 预算已冻** + pointer | **`JESD_4LANE_FREEZE`（2026-10-24）**：4 GTH；[hdl-jesd-200mhz-pointer-2026-10-23.md](hdl-jesd-200mhz-pointer-2026-10-23.md) §5 | 移植 ADI 全链；建链/F07；**高速铜 NO-GO** | **是**（4 GTH 契约）；产品链否 |
irmware/hdl/pl/README.md | 移植 ADI 全链；现仅为 pin/power 验证工程 | 指针是 |
| OUT | 板框/风道/叠层回签 | **(b) DRAFT** | 纸面状态 [out-mech-stackup-paper-status-2026-10-24.md](out-mech-stackup-paper-status-2026-10-24.md)；82×96 已记 | 壳体 STEP+板厂回签 | 部分 |
| LS | 低速受限试布 | **(b) CONDITIONAL GO** | 边界 [ls-lowspeed-admission-boundary-2026-10-24.md](ls-lowspeed-admission-boundary-2026-10-24.md) | 试布执行；铜不冻 | 准入是 |

---

## 2. P0 / P1 对照（remediation）

| 桶 | 项 | 本轮结论 |
|---|---|---|
| P0-0 | F27、F30 | **纸面关**（F27 fixed；F30 io.rpt） |
| P0-RF | F28/F29 | **计划已写**；板级未关；RF 铜 NO-GO |
| P0-A | F05/F06 | **计划/路径已写**；首板依赖；SYNCIN 铜 NO-GO |
| P0-B | F24 | **锁料+原理图文本**；供应维已关；入口铜 NO-GO；PAD/UIS 待 |
| P0-C | F25-PWR | **大纲已写**；无台架 |
| P1-A | F01/F04 | F01 **已冻**；F04 **计划已写** |
| P1-B | F12–F15 | F12–F15 **契约均已冻** （[f13-f15-contract-review-packet-2026-10-23.md](f13-f15-contract-review-packet-2026-10-23.md)） |
| P1-C | F25-SI | **BLOCKED**（无最终铜/叠层回签） |

### 2.2 F07 一句话

完整产品 HDL（非现 jesd204_phy 验证工程）导入后跑 PDM/XPE；当前满载去耦保守配置 **不挡首板试布**，挡最终 PDM PASS。详见 HDL 指针文。

---

## 3. 首硅 / 发板前 Top 阻塞

1. **入口大电流铜 NO-GO** — F24 待 PAD/UIS（**非**供应；供应门已关）后再谈布铜。  
2. **RF 最终铜 NO-GO** — F28/F29 板级 + F01 π 成板数据。  
3. **JESD/SYNCIN/LPDDR/GTH 铜 NO-GO** — F06 首板探点；F25-SI；叠层回签。  
4. **F25-PWR** — 无环路/Ceff/热角点闭合前，电源岛精排可做、电源铜 freeze 不可。  
5. **F02/F03** — 无官方 2D/STEP 则 placement freeze / 量产释放阻塞（供应冻结 ≠ 机械 CAD）。  
6. **产品 HDL 未齐** — 挡 F07 PDM 与正式 JESD bring-up（验证工程 ≠ 产品链）。

~~原「EOL 豁免未签字」~~ → **已由供应冻结关闭**（[`supply-freeze-confirmation-2026-10-23.md`](supply-freeze-confirmation-2026-10-23.md)）；lifecycle 事实保留，不伪报 Active PASS。

---

## 4. 本轮新增/延伸文档（仅 MD）

| 文件 | 覆盖 |
|---|---|
| 本矩阵 | 全项盘点 |
| [supply-freeze-confirmation-2026-10-23.md](supply-freeze-confirmation-2026-10-23.md) | 供应门永久关闭 |
| [f04-ps-ref-clk-plan-2026-10-23.md](f04-ps-ref-clk-plan-2026-10-23.md) | F04 |
| [f05-display-dynamic-plan-2026-10-23.md](f05-display-dynamic-plan-2026-10-23.md) | F05 动态 |
| [f13-f15-interface-contracts-2026-10-23.md](f13-f15-interface-contracts-2026-10-23.md) | F13–F15 |
| [f13-stm32g071-fan-pid-feasibility-2026-10-24.md](f13-stm32g071-fan-pid-feasibility-2026-10-24.md) | F13 CUSTOM/MCU_PID 可行性 |
| [stm32g071-pin-budget-2026-10-24.md](stm32g071-pin-budget-2026-10-24.md) | G071 引脚预算；**SCOPE=SUPERVISOR_THERMAL 已锁** |
| [f25-pwr-eval-outline-2026-10-23.md](f25-pwr-eval-outline-2026-10-23.md) | F25-PWR |
| [f28-f29-board-sim-plan-2026-10-23.md](f28-f29-board-sim-plan-2026-10-23.md) | F28/F29 板级 |
| [f02-f03-connector-archive-2026-10-23.md](f02-f03-connector-archive-2026-10-23.md) | 连接器归档 |
| [eol-exemption-d9wrw-sgm3833-2026-10-23.md](eol-exemption-d9wrw-sgm3833-2026-10-23.md) | 锁料豁免（供应维已关） |
| [courtyard-user-review-plan-2026-10-23.md](courtyard-user-review-plan-2026-10-23.md) | courtyard |
| [hdl-jesd-200mhz-pointer-2026-10-23.md](hdl-jesd-200mhz-pointer-2026-10-23.md) | HDL 200 MHz |

已有不重复长文：F06/F12/F24*/F30、π stub、rf-frontend-simulation、interface-margin、pcb-remediation、freeze table。


| [remaining-open-sweep-2026-10-24.md](remaining-open-sweep-2026-10-24.md) | 剩余开放总表 |
| [blocked-items-handling-2026-10-25.md](blocked-items-handling-2026-10-25.md) | 纸面关不掉项+建议处理 |
| [f07-pdm-xpe-pointer-2026-10-24.md](f07-pdm-xpe-pointer-2026-10-24.md) | F07 PDM 指针 |
| [f25-si-blocked-checklist-2026-10-24.md](f25-si-blocked-checklist-2026-10-24.md) | F25-SI 阻塞 |
| [out-mech-stackup-paper-status-2026-10-24.md](out-mech-stackup-paper-status-2026-10-24.md) | OUT 纸面状态 |
| [ls-lowspeed-admission-boundary-2026-10-24.md](ls-lowspeed-admission-boundary-2026-10-24.md) | 低速准入边界 |

## 2026-10-24 电源余量/去耦审计

- 报告：[power-margin-decouple-audit-2026-10-24.md](power-margin-decouple-audit-2026-10-24.md)
- **<10%**：仅 `3V3_SSD`/原 U0304 TPS62913 → **已改 TPS62916 6 A**。
- 去耦：p05/p09/p04/p07 按手册基线 **×1.2（ceil）** 写入生成器。
- 供应 CLOSED；铜 NO-GO 不变。

## 2026-10-25 纸面落地

- F04：原理图 `TP0463` on `REFCLK.PS_REF_CLK`（PCB 布局仍 OPEN）。
- F14/F15：原理图警示文案已写（丝印/手册 stub 仍跟踪）。
- selftest：PASS（problems 0）。
