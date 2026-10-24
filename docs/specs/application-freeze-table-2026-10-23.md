# Pascal SDR 应用冻结表（2026-10-23）

> 首板 bring-up 一页契约：已冻什么、还缺什么证据、按门禁推进的工作清单。  
> 依据本机工作区：minimum-system-hardware-framework.md、schematic-audit-2026-10-12.md、pcb-start-readiness-2026-10-12.md、2026-10-14/15 会话。  
> 交互版 Page 可随对话更新；本文件进 git 做版本基线。

**总判：** 应用方案适合首板 bring-up；连通与多数硬接线已过关。发板、placement freeze、关键/RF/入口大电流铜仍 **NO-GO**。推进顺序：冻应用契约 → F30 证据（已摘录）→ F24=A 锁料（改图前走 checklist）→ F12 审签 → 受限低速试布。

---

## 1. 产品与首板目标

| 项 | 内容 |
|---|---|
| 定位 | 系留便携终端最小产品板；USB-C PD 9–15 V；无电池/内置天线/Wi-Fi |
| 核心组合 | XAZU4EV-1SFVC784Q + ADRV9009BBCZ + AD9545/AD9528(+CVHD-950X-122.880) + 1×D9WRW LPDDR4×32 |
| JESD 目标 | 官方 200 MHz 速率意图；DEV_CLK 245.76；RX L=2 / ORx L=2 / TX L=4 @上列 Gb/s；**GTH=JESD_4LANE_FREEZE（4 GTH，XAZU4EV）** |
| 明确不做 | 第二片 9009、片外 PA/LNA、板载网口、eMMC/HDMI、电池充电、结构量产散热模组 |
| 首板验收路径 | 空载电源 → SoC+QSPI → DDR → 时钟双环锁定 → Talise CLKPLL → JESD 三链（RF 单音可后贴） |

---

## 2. 冻结表（契约）

| 字段 | 现行 / 建议写入 | 状态 |
|---|---|---|
| 产品定位 | 系留便携；PD 9–15 V；禁止依赖 20 V PDO | 建议冻结 |
| 首板验收 | 电源空载 → QSPI → DDR → AD9528 双环 → Talise → JESD；RF 可选后贴 | 建议冻结 |
| RF 首测频段 | 见 §2.1：主验收 **400–960** + **1710–2690 MHz**（含蜂窝低/中频）；必测点 145/433/700/850/900/1800/2100/2450/2600/5800；边界 75–100 与 5.8–6.0；GNSS 独立 | **已冻结（F01，2026-10-23 Fei 确认）** |
| RF 首装拓扑 | TCM1-83X+、Murata 100 pF、TCCH-80+；π 保持 0 Ω/DNP；ORX 首板全装 | 器件已冻 |
| RF 铜 / π 终值 | 须 PCB/GPPO + 温度/偏置 + 首板 VNA/EVM 后才关 | **NO-GO** |
| 电源入口 | **F24=A**：D0101/D0102=`TVS1800DRVR`；Q0110=`SQJQ980EL`；D0113=`SMAJ24CA`；D0112 VIN=`TVS2200DRVR` KEEP；文本已改且与生成器对齐；供应维已关；脉冲 [`f24-uis-pulse-plan-2026-10-23.md`](f24-uis-pulse-plan-2026-10-23.md)；入口铜 NO-GO | **F24 文本改图已做；铜 NO-GO** |
| 接口契约 | F13 **已冻**：CUSTOM/MCU_PID + FAILSAFE=FULL（2026-10-24）；可行性 [f13-stm32g071-fan-pid-feasibility-2026-10-24.md](f13-stm32g071-fan-pid-feasibility-2026-10-24.md)；**F12 已审签**；F14=`LABEL`；F15=`COLD` 已冻；HOT DELTA 仅改版 [f13-f15-contract-review-packet-2026-10-23.md](f13-f15-contract-review-packet-2026-10-23.md) | **F12–F15 均已审签**（F15=`COLD`） |
| 时钟 / JESD | DEV_CLK=245.76；AD9528 osc_in_diff_en=0；SYNC 内部 100 Ω；DIFF_TERM 见 [f30-diff-term-io-evidence-2026-10-23.md](f30-diff-term-io-evidence-2026-10-23.md)；**GTH 预算：`JESD_4LANE_FREEZE`（2026-10-24）= 4 GTH**（XAZU4EV）；见 [hdl-jesd-200mhz-pointer-2026-10-23.md](hdl-jesd-200mhz-pointer-2026-10-23.md) §5 | **F30 可；4 GTH 已冻**；高速铜仍 NO-GO |
| 锁料豁免 / 供应门 | **供应门永久关闭**（2026-10-23 Fei）：[`supply-freeze-confirmation-2026-10-23.md`](supply-freeze-confirmation-2026-10-23.md)；EOL 本批按足量/客供继续 [`eol-exemption-d9wrw-sgm3833-2026-10-23.md`](eol-exemption-d9wrw-sgm3833-2026-10-23.md)；不得伪报 lifecycle Active PASS；**不再**评估供应 | **已冻结（供应维）** |
| PCB 门禁 | 普通低速 CONDITIONAL GO（受限试布）；LPDDR/JESD/RF/入口大电流铜 NO-GO；不 placement freeze | 已记录 |

### 2.1 RF 首测频段建议（F01，2026-10-23）

产品硬件目标仍是主链 **75 MHz–6 GHz**（宽带巴伦/扼流已按此选型）；**单副天线与一组 π 做不到全段最优**，首板须冻「先验什么」，而不是宣称全段已调好。

**原则：** 日常 UHF/ISM **加** 蜂窝 FR1 低/中频一并进主验收；VHF 与 5.8+ 只做点测/边界；GNSS 走独立口。π 可按 A1/A2 两套填值，首装仍 0 Ω/DNP。

| 档 | 频段 / 频点 | 覆盖的日常场合 | 首板用途 |
|---|---|---|---|
| **A1 主验收（冻）** | **400–960 MHz** | UHF 对讲/公共安全/业余；ISM 433/868/915；蜂窝低带（约 700/850/900） | TX/RX 单音、回损、EVM/ACLR；π 第一套围绕此带 |
| **A2 主验收（冻）** | **1710–2690 MHz** | 蜂窝中频：DCS/PCS/AWS、B1/B3/B7、n1/n3/n7/n38/n41 等日常 4G/5G FR1 | 同上；π 第二套或可换网络；与 A1 分开验收 |
| **B 必测频点（冻）** | **145 / 433 / 700 / 850 / 900 / 1800 / 2100 / 2450 / 2600 / 5800 MHz** | VHF；ISM；蜂窝常用点；2.4/5.8 ISM | 各点 VNA + 单音，防「只在某一窗好看」 |
| **C 边界冒烟** | **75–100 MHz** 与 **5.8–6.0 GHz** | 非日常主用，器件链下限/上限 | 验证 TCCH + 100 pF 隔直与巴伦边界；75 MHz 以成板为准 |
| **D GNSS（独立）** | L1/L2/L5（约 1176 / 1228 / 1575 MHz） | RTK 定位授时 | 只测 GNSS 口与 TX→GNSS 共存；**不当主链验收带** |

**天线建议（与冻结配套）：**
- 首板主测 A1：一副 **400–960 MHz** 宽带或可换 UHF/ISM 天线；
- 首板主测 A2：另备 **1.7–2.7 GHz** 蜂窝天线（或宽带 700–2700，但勿用纯 UHF 天线硬测 A2）；
- 2.4 / 5.8 GHz、VHF 145：耦合器或对应天线短测；
- π 保持串联 0 Ω、并联 DNP，直到 A1/A2 有成板数据再写终值（允许两套 BOM 值）。

**明确不冻为「首板已调好」的：** 全段 75 MHz–6 GHz 平坦最优；蜂窝全制式/全运营商完整指标与协议栈；PA/LNA 外置系统级指标；n77/n78/n79（3.3–5 GHz）不进本次主验收。

---

## 3. 推进工作清单

### 3.1 本周优先（不冻关键铜）

- [x] §2.1 RF 首测频段已冻结（A1/A2+必测点，2026-10-23 Fei 确认）；入口契约、接口冷插拔仍待填
- [x] F30：已有 `D:\pascal-build\pl\io.rpt`（2026-10-10）证明三对 Input Termination=`100Ohm Differential`；摘录 [`f30-diff-term-io-evidence-2026-10-23.md`](f30-diff-term-io-evidence-2026-10-23.md)。可选刷新综合（XDC/top 略晚于报告）；**不冻高速铜**
- [x] F12 固件契约 **已审签**（2026-10-23）：[`firmware-bringup-contract-2026-10-23.md`](firmware-bringup-contract-2026-10-23.md)
- [x] F24 **已选 A 且锁料**（2026-10-23 Fei）；**原理图/BOM 文本已改**（D0101/D0102→TVS1800DRVR，Q0110→SQJQ980EL，D0112 KEEP TVS2200，SMAJ24CA 保持）；清单 [`f24-pre-schematic-checklist-2026-10-23.md`](f24-pre-schematic-checklist-2026-10-23.md)；**入口铜仍 NO-GO**
- [x] F28/frame_data 漂移已定位并做一行级修正：见下 §3.1.1（circuit-review F28→TCCH；frame_data ORx 全装）



### 3.1.1 文档漂移定位（F28 / frame_data，2026-10-23）

现行器件结论：TX/GNSS=`TCCH-80+`，ORX 首板全装 + 100 pF AC（见冻结表 §2、`rf-component-reassessment-2026-10-14.md`）。下列处原写旧文；**2026-10-23 已对 circuit-review F28 与 frame_data 页10 两行做外科修正**（其余仍记账）：

| 位置 | 漂移内容 |
|---|---|
| `.pcba-workflow/circuit-review.md` **F28 行**（约 L88） | 仍写 L1001–L1004 **43 nH** / proven defect（应改为已换 TCCH-80+，板级未关） |
| 同文件 **F29 行**（约 L89） | 仍偏旧「adjusted, not closed」叙述；组件模型 PASS 见 rf-frontend-simulation |
| `hardware/kicad/tools/frame_data.py` **页 10 说明**（约 L95–96） | 仍写「ORx 预留 AC 电容 DNP」「ORx 口也 DNP」——与 ORX 全装矛盾；`p10.py` 本体已是 TCCH + ORX 全装 |
| `pcb-remediation-plan` §2.2 步骤 6 | 仍提核 `LQW18AN43NG00D` 一致性（历史 43 nH 料号） |

生成器 `p10.py` 与多数 specs 已对齐 TCCH/ORX；优先改 `frame_data.py` 两行说明 + circuit-review F28/F29 状态句即可。


### 3.1.2 下一步（2026-10-23，本机续推）

- [x] Fei **审签 F12**（2026-10-23）
- [x] F24 原理图/BOM **文本已改**；VIN KEEP；入口铜仍 NO-GO
- [x] LCSC C# 已填：[`f24-sourcing-followup-2026-10-23.md`](f24-sourcing-followup-2026-10-23.md)；**供应门已关**（不再核库存/买家）
- [x] UIS/脉冲判据草案：[`f24-uis-pulse-plan-2026-10-23.md`](f24-uis-pulse-plan-2026-10-23.md)（无台架声称）
- [x] A1/A2 π 计划 stub：[`rf-pi-plan-a1-a2-2026-10-23.md`](rf-pi-plan-a1-a2-2026-10-23.md)（仍 0 Ω/DNP）
- [x] **F13 SIGNED**：MCU_PID + FAILSAFE=FULL（2026-10-24）
- [x] G071 引脚预算：[stm32g071-pin-budget-2026-10-24.md](stm32g071-pin-budget-2026-10-24.md)（满配 ENOUGH；逐轨 SHORT）
- [x] **`G071_SCOPE=SUPERVISOR_THERMAL`** 已锁定（非逐轨时序器）
- [x] **F14=LABEL** SIGNED 2026-10-24（丝印/手册落地跟踪）
- [x] **F15=COLD** SIGNED 2026-10-24；HOT DELTA 改版备忘：[f15-hotplug-delta-plan-2026-10-24.md](f15-hotplug-delta-plan-2026-10-24.md)
- [x] F13 CUSTOM/MCU_PID 可行性：[f13-stm32g071-fan-pid-feasibility-2026-10-24.md](f13-stm32g071-fan-pid-feasibility-2026-10-24.md)（Cond. GO → 契约已签）
- [x] **评估完成矩阵**：[`evaluation-completion-matrix-2026-10-23.md`](evaluation-completion-matrix-2026-10-23.md)（全 F##/P0/P1 盘点）
- [x] 纸面计划补齐：F04 / F05 动态 / F13–F15 / F25-PWR / F28–F29 板级 / F02–F03 / EOL 豁免 / courtyard / HDL 指针（见矩阵 §4）
- [x] **供应门永久关闭**（2026-10-23）：[`supply-freeze-confirmation-2026-10-23.md`](supply-freeze-confirmation-2026-10-23.md)；跳过库存/交期/EOL 催签/买家评估
- [ ] 归档 datasheet PDF（工程卫生，非供应门）；PAD 核对勾 pre-schematic §1（几何，非供应）
- [ ] （可选）再刷一次 PL 综合刷新 F30 io.rpt；不冻高速铜
- [x] F13 已审签（MCU_PID+FULL）；[x] F14=`LABEL` 已冻；[x] F15=`COLD` 已冻（2026-10-24）；原理图警示文案 2026-10-25 已落地，见 [f14-silkscreen-manual-stub-2026-10-24.md](f14-silkscreen-manual-stub-2026-10-24.md) / [f15-cold-plug-assembly-note-2026-10-24.md](f15-cold-plug-assembly-note-2026-10-24.md)
- [x] F24 生成器对齐：`p01.py` 口级 Value→TVS1800DRVR；`p01b.py` Q0110→SQJQ980EL（与 sch 一致；未动铜）

### 3.2 P0 证据

- [ ] F06：PROBE；原理图 TP0962–65 已加 [f06-probe-checklist-2026-10-24.md](f06-probe-checklist-2026-10-24.md)；**布局靠 SYNCIN 仍 OPEN**；−52 mV OPEN；SYNCIN 铜 NO-GO
- [ ] F25-PWR：大纲+§6 归档对照 [f25-pwr-eval-outline-2026-10-23.md](f25-pwr-eval-outline-2026-10-23.md)；补偿/Ceff/首板仍缺；电源铜 NO-GO
- [x] F01：§2.1 已冻结；π stub [`rf-pi-plan-a1-a2-2026-10-23.md`](rf-pi-plan-a1-a2-2026-10-23.md)
- [ ] F28/F29 板级：**计划已写** [`f28-f29-board-sim-plan-2026-10-23.md`](f28-f29-board-sim-plan-2026-10-23.md)；器件 PASS；RF 铜 NO-GO
- [ ] F04：**计划已写** [`f04-ps-ref-clk-plan-2026-10-23.md`](f04-ps-ref-clk-plan-2026-10-23.md)（DS925 ≤2.22 ns vs XO ≤4 ns）；首板或换料

### 3.3 P1 / 并行

- [ ] courtyard：**计划** [`courtyard-user-review-plan-2026-10-23.md`](courtyard-user-review-plan-2026-10-23.md)（~25 USER_REVIEW）
- [ ] 数字岛内 Default 类受限低速试布（避开 LPDDR/JESD/RF/电源走廊；铜不冻结）
- [ ] F02/F03：[`f02-f03-connector-archive-2026-10-23.md`](f02-f03-connector-archive-2026-10-23.md)
- [ ] F05 动态：[`f05-display-dynamic-plan-2026-10-23.md`](f05-display-dynamic-plan-2026-10-23.md)（DC 已 PASS）
- [x] F13/F14/F15 契约已冻（COLD）：[f13-f15-contract-review-packet-2026-10-23.md](f13-f15-contract-review-packet-2026-10-23.md)
- [x] HDL GTH 预算已冻 `JESD_4LANE_FREEZE`：[hdl-jesd-200mhz-pointer-2026-10-23.md](hdl-jesd-200mhz-pointer-2026-10-23.md) §5；产品建链/F07 仍 OPEN
- [x] EOL 本批供应维：[`supply-freeze-confirmation-2026-10-23.md`](supply-freeze-confirmation-2026-10-23.md) + [`eol-exemption-d9wrw-sgm3833-2026-10-23.md`](eol-exemption-d9wrw-sgm3833-2026-10-23.md)
- [ ] F25-SI：LPDDR/JESD/USB3/PCIe — **BLOCKED**（无最终铜/叠层回签）；见矩阵

---

## 4. PCB 门禁边界（2026-10-15h）

| 阶段 | 结论 |
|---|---|
| 机械 / 功能布局 | CONDITIONAL GO |
| BGA 电源地扇出 | CONDITIONAL GO（近旁同网过孔 100%） |
| 普通低速控制线 | CONDITIONAL GO（受限试布；铜不冻结） |
| LPDDR4 / JESD / SYSREF / GTH / USB3 / PCIe | **NO-GO**（仅走廊与长度预算） |
| 射频 50 Ω 与匹配铜 | **NO-GO**（器件可精排；最终铜不得冻结） |
| 入口保护与大电流铜 | **NO-GO** |
| Placement freeze / 发板 | **NO-GO**（信号铜仍为 0） |

**禁止：** 因 conncheck 通过就冻结 RF/JESD/入口铜；宣称低速已冻结；虽 F30 I/O 证据已有，仍不得把 FSYSREF/TX SYNC 高速对当最终铜（另受 F06/叠层/SI）。

- F06 关闭路径：**PROBE**（2026-10-23 Fei）；见 [06-close-path-2026-10-23.md](f06-close-path-2026-10-23.md)。

- [x] 剩余开放总表：[remaining-open-sweep-2026-10-24.md](remaining-open-sweep-2026-10-24.md)
- [x] **JESD_4LANE_FREEZE**（2026-10-24）：4 GTH 预算已冻；[hdl-jesd-200mhz-pointer-2026-10-23.md](hdl-jesd-200mhz-pointer-2026-10-23.md) §5
- [x] 纸面续扫（2026-10-24）：F04/F05 检查表；courtyard §4 模板；HDL §5 GTH 4-lane 提醒；F24 状态 [f24-pad-uis-paper-status-2026-10-24.md](f24-pad-uis-paper-status-2026-10-24.md)；F12 §3 挂 F06 TP0962–65

> 2026-10-24：电源余量/去耦纸面审计见 [power-margin-decouple-audit-2026-10-24.md](power-margin-decouple-audit-2026-10-24.md)（U0304→TPS62916；去耦×1.2）。供应门/铜 NO-GO 不变。

> 2026-10-25 纸面：F04 原理图 `TP0463`；F14/F15 原理图警示文案已 regen（`p05`/`p13`）；selftest PASS；铜/供应 NO-GO 未变。


> 2026-10-25：纸面关不掉/仍阻塞项详细处理见 [blocked-items-handling-2026-10-25.md](blocked-items-handling-2026-10-25.md)（对照矩阵与开放总表；无铜 GO）。
