# 剩余开放项扫表（2026-10-30）

> **时区：** Asia/Shanghai（CST，UTC+8）  
> **对照：** [remaining-open-sweep-2026-10-24.md](remaining-open-sweep-2026-10-24.md)、[blocked-items-handling-2026-10-25.md](blocked-items-handling-2026-10-25.md)、[evaluation-completion-matrix-2026-10-23.md](evaluation-completion-matrix-2026-10-23.md)、[f25-si-jlcpcb-signoff-2026-10-30.md](f25-si-jlcpcb-signoff-2026-10-30.md)、[fei-confirmation-package-2026-10-26.md](fei-confirmation-package-2026-10-26.md)、确认包 TRIAL 纪要（LS/F24/RF-PWR/CY/探点）。  
> **本轮关键变化：** 嘉立创六条书面答复 → **F25-SI S1 = CLOSE**（依据=企微；Fei 明示 CLOSE；PDF 暂不要求）。**不**自动打开任何铜 GO。  
> **供应门：** **CLOSED**（永久；不重开）。  
> **不做：** 伪关 finding；虚构台架 PASS；推远端（除非 Fei 明示「推送」）。

---

## 0. 一句话总览

| 桶 | 数量（约） | 含义 |
|---|---:|---|
| 纸面/契约已关（勿重开） | 多 | F01 频段；F08–F11；F12 书面；F13–F15 契约；F16–F23；F26–F27；F30；EOL/供应；`JESD_4LANE`；PWR-MARGIN 纸面 |
| **仍 OPEN / COND** | **~20** | 见 §1；含 S1 CLOSE 后可推进的纸面项（S2/S3 等） |
| **铜 / 发板总闸** | **5** | 入口 / RF / 高速 / 电源岛 freeze / placement·发板 → 全 **NO-GO** |

---

## 1. 剩余开放矩阵（本轮）

| ID | 状态 | Owner | 下一步 |
|---|---|---|---|
| **F02 / F03** | **COND**（官方 CAD 已档 + bot 纸面） | **Fei eyes** | 1:1 插合照；J1201 pin1↔FPC 同侧签字；决定 J1202 MP 0.7→1.2 |
| **F04** | **COND**（探点已放 PCB） | **board / lab** | 近 U0501 球端示波 ≤2.22 ns；FAIL→`F04=SWAP` |
| **F05** | **COND/DRAFT**（试布有；动态 OPEN） | **lab + Fei** | 首板近 SoC/近屏示波；串阻终值；链 F02 |
| **F06** | **COND**（TP0962–65 已放近 SYNCIN） | **lab / Fei** | P3–P5 示波；CLOSE 前 SYNCIN 最终铜仍 **NO-GO** |
| **F01-π / sim** | 频段 **CLOSED**；π/板级 **OPEN** | **RF / Fei** | 按 [f01-sim-software-estimate](f01-sim-software-estimate-2026-10-26.md) 跑预估；成板 VNA 后写 π；**RF 铜 NO-GO** |
| **F07** | **OPEN**（WAITING_PRODUCT_HDL） | **HDL** | 产品 ADI 全链后再 PDM/XPE；验证工程 ≠ CLOSE |
| **F12 代码** | 契约 **SIGNED**；实现 **OPEN** | **firmware** | **等硬件完全确认后再写代码**（Fei 明示） |
| **F13 固件/0%** | 契约 **SIGNED**；实现 **OPEN** | **firmware / lab** | 按清单写 PID；首板验 0% PWM 真停 |
| **F14 / F15 落地** | 契约 **SIGNED**；丝印定稿有；落层 **OPEN** | **board + Fei** | 丝印进 PCB 文字层；手册/SOP 受控发布 |
| **F24 PAD** | **COND PASS**（bot） | **Fei eyes** | 目视 `sqjq` footprint 无镜像 |
| **F24 UIS** | **OPEN** | **lab / Fei** | 执行 UIS/热插计划；**入口铜仍 NO-GO** |
| **F24 入口铜** | **NO-GO**（TRIAL stubs ≠ GO） | **Fei 明示** | UIS PASS + Fei 铜 GO + DFM 后才谈 |
| **F25-SI S1** | **CLOSE**（企微；Fei 明示） | **Fei** | DONE 2026-10-30；PDF 非阻塞 |
| **F25-SI S2** | **OPEN** | **board / SI** | 关键走廊长度预算与规则进 PCB（纸面/预留可） |
| **F25-SI S3** | **OPEN** | **board / SI** | LPDDR 按 UG583；注意 39 Ω 厂规 **±5 Ω** |
| **F25-SI S4** | **OPEN** | **lab + Fei** | F06 CLOSE 或书面风险接受；4 GTH 映射已冻 |
| **F25-SI S5** | **OPEN** | **board / SI** | USB3 / PCIe 通道约束进规则 |
| **F25-SI S6** | **OPEN** | **Fei** | 明示允许讨论对应高速铜 GO |
| **F25-SI 高速铜** | **NO-GO** | **gates** | S1 CLOSE **仅**关闭厂签闸；**≠** 铜 GO（S2–S6） |
| **F25-PWR** | **DRAFT / TRIAL 扇出** | **电源 / Fei** | 补偿/Ceff/热角点报告；电源岛 **freeze NO-GO** |
| **F28 / F29** | **DRAFT**（器件 PASS；板级 OPEN） | **RF / lab** | 叠层 COND 后可跑板级 deck；成板 VNA；**RF 铜 NO-GO** |
| **CY soft** | **OPEN**（Pass3：可动 HH≈0；soft 仍多） | **board + Fei** | 清 soft courtyard；真干涉微移或书面豁免；禁侵关键走廊 |
| **LS 低速** | **CONDITIONAL GO**（25 连通已试） | **board** | 继续避走廊试布；**不**宣称低速已冻 |
| **OUT 叠层回签** | **CLOSE**（与 S1 同步） | **Fei** | 同 S1；设计锁 **1OZ + ≥3.5/3.5 mil**；壳体 STEP/风道仍 OPEN |
| **OUT 壳体 STEP** | **OPEN** | **Fei / 结构** | STEP 干涉=0 |
| **OUT 风道签字** | **OPEN** | **Fei / 结构** | 进风方向与铭牌签字 |
| **HDL 产品链** | GTH 预算 **CLOSED**；产品链 **OPEN** | **HDL** | 4 GTH 约束下移植 ADI；建链证据 |
| **PSINTFP-MARGIN** | **OPEN**（纸面约 16.7%） | **HDL / 电源** | 产品 PDM 后复核；>≈2.7 A 则加轨 |
| **SSD-PEAK** | **OPEN**（IC 已升 6 A） | **lab + firmware** | 首板峰流/热；固件限队列 |
| **Placement / 发板** | **NO-GO** | **gates** | 信号铜≈0 + 多 finding + OUT 结构 |
| **Supply** | **CLOSED** | — | 不重开 EOL/交期纸面 |

---

## 2. S1 = CLOSE 之后「打开了什么 / 没打开什么」

| 打开（可推进） | 仍关闭 |
|---|---|
| 叠层结构号 `JLCH101611Y1-2116` 可谈几何/阻抗管控 | 高速最终铜冻结 |
| 阻抗表按交厂包管控；下单勾阻抗测试报告 | RF 最终铜 / 入口大电流铜 |
| 盲埋/叠孔孔径与 1OZ、≥3.5 mil 设计锁书面确认 | F25-SI S2–S6；S6 需 Fei 明示 |
| 纸面长度预算、走廊预留、LPDDR/JESD **规则草稿** | placement freeze / 发板 |
| F28/F29 **板级仿真输入**可按该叠层开 deck | 任何「SI PASS / 铜 GO」声称 |
| OUT 板厂回签维 → COND | 壳体 STEP / 风道（仍 OPEN） |

---

## 3. Top 5 下一步（建议序）

| # | 动作 | Owner | 解锁 |
|---|---|---|---|
| **1** | Fei：**F02/F03** 目视 pin1 + 1:1 插合照入档 | Fei eyes | placement / 量产释放前置 |
| **2** | Fei：目视 **F24** PowerPAK footprint；并行排 **UIS** 台架 | Fei + lab | F24 电气 COND→CLOSE 路径（铜仍另闸） |
| **3** | PCB：清 **CY soft** + 续 **LS**；落 **F14/F15** 丝印层 | board | DRC/人机可读；不抬铜闸 |
| **4** | SI/PCB：在 S1 CLOSE 下写 **S2/S3** 走廊与 LPDDR 规则进板（仅预留/约束，不冻铜） | board / SI | 为日后 S6 铺路 |
| **5** | 结构：要 **壳体 STEP + 风道签字**（S1 已 CLOSE） | Fei / 结构 | OUT 壳体路径；S1 FULL |

**并行（不挡上表）：** HDL 产品链（F07）；F25-PWR 补偿工具；F01 scikit-rf/ADS 预估；**F12 代码继续等硬件确认**。

---

## 4. 设计锁（回签后必须遵守）

1. 盲埋相关铜厚 **仅 1OZ**  
2. 全板最小线宽/线距 **≥ 3.5 / 3.5 mil**（2.7 为厂极限+加价，不作目标）  
3. LPDDR 39 Ω 接受厂规 **±5 Ω**（34–44 Ω），不申请特控  
4. 盲孔钻径仅用离散 **0.075 / 0.1 / 0.125 / 0.15 mm**（现行 0.125 OK）  
5. 下单勾选 **阻抗测试报告**

---

## 5. Git 本轮（本机）

| 项 | 值 |
|---|---|
| F25-SI 回签提交 | `a0dcc0e` — `docs: F25-SI JLCPCB signoff 2026-10-30 S1=COND (企微依据)` |
| 本扫表 | `docs/specs/remaining-open-sweep-2026-10-30.md` |
| 推送 | **未推**（需 Fei「推送」） |

---

## 6. 修订

| 日期 (Asia/Shanghai) | 内容 |
|---|---|
| 2026-10-30 | 初版：S1 COND 后全量剩余 OPEN 矩阵；明确 S1 打开纸面/几何、不打开铜；Top 5 |
| 2026-10-30 | Fei 明示「按企微依据标 CLOSE」→ **S1 = CLOSE**；OUT 叠层纸面 CLOSE；铜仍 NO-GO |
