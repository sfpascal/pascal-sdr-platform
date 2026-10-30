# Pascal SDR 布线模块 / 顺序 / 优先级方案（2026-10-30）

> **Authority:** Fei t51u — 任务收尾后**先**规划布线模块与顺序、优先级及注意事项（需 skill 化沉淀），给出方案并存档；**确认后即可开始**。布线尤其注意电源管理芯片：需散热则背面开过孔铜窗；同时考虑元件干涉及合理性。  
> **时区：** Asia/Shanghai（CST，UTC+8）  
> **归档时刻：** 2026-10-30  
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`  
> **叠层锁：** `JLCH101611Y1-2116`；盲埋相关 **1OZ**；全板最小线宽/线距 **≥ 3.5 / 3.5 mil**  
> **本档性质：** 纸面方案 + skill 沉淀源。**未开任何新布线。** Fei **书面确认本方案后**方可按 §5 启动推荐模块。  
> **关联：** [f25-si-jlcpcb-signoff-2026-10-30.md](f25-si-jlcpcb-signoff-2026-10-30.md)、[sw2-l0202-cluster-relayout-2026-10-30.md](sw2-l0202-cluster-relayout-2026-10-30.md)、[placement-routability-eval-2026-10-30.md](placement-routability-eval-2026-10-30.md)、[assembly-sync-memo-2026-10-30.md](assembly-sync-memo-2026-10-30.md)、[remaining-open-sweep-2026-10-30.md](remaining-open-sweep-2026-10-30.md)、[rf-power-hs-trial-fanout-2026-10-26.md](rf-power-hs-trial-fanout-2026-10-26.md)、[ls-f24-trial-route-2026-10-26.md](ls-f24-trial-route-2026-10-26.md)

---

## 0. 一句话

**F25-SI S1 = CLOSE**（企微依据）只解锁叠层/阻抗谈与规则草稿；**高速 / RF 长线 / 入口大电流 / 电源岛 freeze / placement·发板仍 NO-GO**。本方案规定 TRIAL 布线的模块顺序与热过孔纪律；**推荐确认后先开 P0 电源管理（SW→L→Cout + PMIC 热窗）**。任何器件/丝印位移必须同步 `hardware/kicad/pascal-sdr-min/assembly`。**TRIAL ≠ 铜 GO。**

---

## 1. 门禁上下文（开布前必读）

| 闸 | 状态 | 对布线含义 |
|---|---|---|
| **F25-SI S1** | **CLOSE**（企微；Fei 2026-10-30 明示） | 叠层 `JLCH101611Y1-2116` 可谈；1OZ / ≥3.5 mil / 盲孔离散孔径 / 39 Ω±5 Ω 设计锁生效 |
| F25-SI S2–S6 | OPEN / BLOCKED | 走廊与 LPDDR **规则草稿**可写；**高速定长/匹配冻铜禁止** |
| 高速最终铜 | **NO-GO** | P5 仅允许 fanout **草稿**，禁止 length-match freeze |
| RF 最终铜 / 天线长走线 | **NO-GO** | P3 仅近端 π / choke stub |
| 入口 F24 大电流铜 | **NO-GO**（UIS OPEN） | P6 仅 pad stitch / stub；禁大电流岛 |
| 电源岛 freeze | **NO-GO** | P0/P4 可 TRIAL 扇出与缝合，禁止宣称岛冻结 |
| Placement / 发板 | **NO-GO** | 本方案零放行发板 |
| 人机（HMI） | **FIXED** | J120* / SW120* / D12* / Q120* / R130x / 相关丝印禁自动挪；需 Fei 明示才动 |
| Assembly 同步 | **强制** | 器件或丝印位置变动 → 重跑 `silk_map.py`，更新 `assembly/refdes-top.pdf` / `refdes-bottom.pdf` 等 |
| TRIAL 语义 | **TRIAL ≠ GO** | 局部连通、过孔、短环可落盘；不得标铜 GO / SI PASS / 发板 |

**设计锁（回签后必须遵守）：**

1. 盲埋相关铜厚 **仅 1OZ**（不可改薄抠阻抗）  
2. 全板最小线宽/线距 **≥ 3.5 / 3.5 mil**（2.7 mil 仅为厂极限+加价，不作目标）  
3. LPDDR 39 Ω 按厂规 **±5 Ω**（34–44 Ω），非特控  
4. 盲孔钻径仅用 **0.075 / 0.1 / 0.125 / 0.15 mm**（现行 0.125 OK）  
5. 下单勾选 **阻抗测试报告**

**摆放前提（已完成、本档不重做）：**

- CY 人机固定摆放审查；SW2→L0202 集群重排后 pad-min **≈ 5.0 mm**（L0202+C0220 **背面**，需 SW via；见 sw2 纪要）  
- 可布性：SW1/3/4、U0302/U0304 等 **READY_TRIAL**；入口/HS **BLOCKED**

---

## 2. 模块与优先级（P0 → P6）

执行顺序严格自上而下。**未完成更高优先级的门禁检查，不得跳到更低优先级的最终铜。** 同级内可并行纸面，但铜操作仍按序。

```mermaid
flowchart TD
  G[Gate check: S1 CLOSE; HS/RF/entry NO-GO; HMI fixed] --> P0
  P0[P0 Power PMIC: thermal via+window + SW-L-Cout] --> P1
  P1[P1 Low-speed / control] --> P2
  P2[P2 Clock / SYNC stubs F06] --> P3
  P3[P3 RF near-end only] --> P4
  P4[P4 Power plane stitch TRIAL] --> P5
  P5[P5 HS fanout draft after S2 rules] --> P6
  P6[P6 F24 entry stubs until UIS]
  P5 -.->|NO length-match freeze| X1[HS copper NO-GO]
  P6 -.->|NO high-current copper| X2[Entry copper NO-GO]
  P3 -.->|NO antenna long routes| X3[RF copper NO-GO]
```

| 优先级 | 模块 | 目标 | 铜门禁 |
|---|---|---|---|
| **P0** | **电源管理** | 各轨 SW→L→Cout 短环；PMIC EP 热过孔 + 背面铜窗；回流/感测；干涉与 courtyard | TRIAL 短环 OK；**岛 freeze NO-GO** |
| **P1** | **低速 / 控制** | LS、PG/EN、I2C、风扇、LED；避 HS 走廊 | TRIAL 连通 OK；不冻 |
| **P2** | **时钟 / SYNC stub（F06）** | 近 SYNCIN 短 stub / 探点相关；时钟近端 | **SYNCIN 最终铜 NO-GO** |
| **P3** | **RF 近端** | π / 100pF / choke 近端 stub | **禁天线长走线 / 禁整面 RF 覆铜宣称 GO** |
| **P4** | **电源平面缝合 / 岛** | 分区缝合、via fence、局部岛 TRIAL | **岛 freeze NO-GO** |
| **P5** | **高速 fanout 草稿** | 仅在 S2 走廊规则进板后做 fanout 草稿 | **定长/匹配冻铜 NO-GO** |
| **P6** | **入口 F24** | pad stitch / 局部 stub | **大电流铜 NO-GO until UIS + Fei 铜 GO** |

---

## 3. 分模块细则

### 3.1 P0 — 电源管理（推荐确认后首开）

#### Do

1. **按轨做 SW→L→Cout 最短功率环**（优先同层；SW2 已背面 L → 允许 SW 节点过孔到背，记残余 via 电感）。  
2. **P0 热窗器件（必须先/并行做 EP 热过孔 + 背面铜窗）：**

| Ref | 器件 | 热过孔 / 背面铜窗 |
|---|---|---|
| **U0203** | TPS65400 QFN-EP | EP 下矩阵热过孔 + 背面铜窗；邻 SW1–4 |
| **U0204** | MPM3860 | 模块热垫/周边过孔 + 背面铜；VCCINT；Kelvin SNS 保留 |
| **U0301** | TPS62916 | 封装热垫过孔 + 背面窗 |
| **U0302 / U0303 / U0304 / U0311** | TPS62913 | 同上（3V6_PRE / 辅轨 / 3V3_SSD / 1V65_PRE） |

3. **P1 热窗候选（开 P0 时可预留 keepout；正式铜窗前对照数据手册热垫）：**  
   - ADM7154（U0305/U0306）、ADP1763（U0312）、NCV59744（U0307–U0310）、TPS25730（U0101/U0102）、TPS25947（U0117）  
   - **未核数据手册热垫前，只画 keepout / 不宣称热 OK。**  
4. Cin 近 VIN；Cout 近 L 输出；FB/COMP/SS/PG/EN 阻容就近，避免跨 SW 环。  
5. 回流：功率地与信号地缝合点按 PDN；Kelvin sense（如 VCCINT SNS）独立走，勿与 SW 环共边。  
6. 布前检查 courtyard：禁把 Cout/L 压进邻 PMIC EP 热窗 keepout。  
7. SW2 现状：**pad-min ≈ 5.0 mm**（L0202 @ Back (143.5,169.5)；C0220 @ Back (151.0,171.0)）— 环路用 via；最终同面更优属后续细排，不挡本轮 TRIAL。

#### Don't

- 冻电源岛 / 宣称 PDN PASS / 入口大电流岛  
- 动人机、U0501/U0701/U0901、入口结构件（无 Fei 明示）  
- 为缩短环而侵入 HS 走廊预留或 RF 变压器区  
- 在 EP 对面乱堆电解/大电感挡住背面铜窗  
- 使用 &lt;3.5 mil 线宽「抠」电流密度；盲埋铜厚改非 1OZ  

#### DRC / 检查焦点

- Courtyard soft/hard（尤其 L0202 背面邻域残留 soft）  
- 热过孔与焊盘间距、EP 开窗、背面铜窗与对侧封装干涉  
- SW 节点 net 完整性；未连接焊盘  
- 电源线宽与 via 载流（1OZ 保守估算；大电流多 via）  

#### Assembly 同步时机

- 任一 L/C/PMIC/丝印位移后 → 立即 `silk_map.py` → diff `assembly/refdes-*.pdf`  
- **仅加铜/过孔、未动 footprint 位置：** 可不重生 assembly；但若丝印因让位而动，必须同步  

---

### 3.2 P1 — 低速 / 控制

#### Do

- 续 LS：FAN / LED / I2C / 按键 / PG·EN 等走廊外短连  
- 与已有 25 段 LS TRIAL 对齐风格；避 JESD/LPDDR/GTH 走廊预留  
- PG/EN 与电源时序文档一致；上拉就近  

#### Don't

- 穿高速差分对口袋；把控制线当电源回流  
- 宣称低速已冻  

#### DRC 焦点

- 未连接、丝印重叠、与 HS 差分间距  

#### Assembly

- 丝印/阻容为走廊让位时同步 assembly  

---

### 3.3 P2 — 时钟 / SYNC stubs（F06）

#### Do

- 近 SYNCIN / TP0962–65 的短 stub；时钟近端去耦  
- 记录长度供日后示波（P3–P5）  

#### Don't

- **SYNCIN 最终铜 GO**；长距离 SYNC 匹配宣称  
- 动 U0402 AD9545 人机保护区外集群（无明示）  

#### DRC 焦点

- 时钟线与 SW 环间距；地参考连续  

#### Assembly

- 探点/丝印改位时同步  

---

### 3.4 P3 — RF 近端 π / choke

#### Do

- 仅近端 stub（π、100pF、choke）；与既有 RF TRIAL 纪要一致  
- 保持 L0305 等电源感在 RF 边界外（已南移）  

#### Don't

- 天线长走线、整面 RF 覆铜 GO、F28/F29 未仿真就冻几何  

#### DRC 焦点

- RF keepout、焊盘缝合、与电源感间距  

#### Assembly

- RF 近端件丝印改位时同步  

---

### 3.5 P4 — 电源平面缝合 / 岛（TRIAL）

#### Do

- 分区 via fence、局部岛缝合草稿；与 P0 回流点一致  
- 记录拟分割边界供 Fei 审  

#### Don't

- **电源岛 freeze**；大面积铺铜后宣称 PDN 关闭  

#### DRC 焦点

- 孤岛、未缝合地、与热窗短路风险  

#### Assembly

- 一般不涉及；若为缝合挪件则同步  

---

### 3.6 P5 — 高速 fanout 草稿（仅 S2 走廊规则后）

#### Do

- 先落 **S2 走廊长度预算与规则**进 PCB（纸面/约束）  
- 再允许 BGA/连接器 **fanout 草稿**（escape only）  

#### Don't

- **Length match / 定长冻铜**  
- 在 S2 规则未进板前做「最终」差分几何  

#### DRC 焦点

- 差分间距、参考层、盲埋 1OZ / ≥3.5 mil  

#### Assembly

- 为 escape 挪阻容时同步  

---

### 3.7 P6 — 入口 F24

#### Do

- 局部 pad stitch / stub（与既有 F24 TRIAL 一致）  
- 结构件 LOCKED；仅电气 stub  

#### Don't

- 大电流铜、入口岛、在 UIS 前标 GO  

#### DRC 焦点

- 焊盘缝合、TVS/eFuse courtyard、与结构禁布区  

#### Assembly

- 入口丝印/阻容改位时同步（结构件不动）  

---

## 4. 热过孔 + 背面铜窗配方（PMIC）

适用于所有带 **Exposed Pad (EP) / 热垫** 且数据手册要求 PCB 散热的电源芯片（P0 表强制；P1 表核手册后强制）。

### 4.1 步骤

1. **核数据手册：** EP 尺寸、推荐 via 数量/孔径/孔距、是否要求 solder mask 开窗、是否允许 via-in-pad（本板叠层锁 1OZ；塞孔/盖帽按厂盲埋工艺）。  
2. **EP 焊盘：** 保持与封装库一致；禁止缩小 EP 铜。  
3. **热过孔阵：** EP 下均匀矩阵（典型 0.2–0.3 mm 钻、阵列间距按手册；无手册时宁密勿疏，且满足厂最小孔盘与线到孔 ≥0.17 mm 内层规则）。过孔连接到 **GND 功率平面** 与 **背面铜窗**。  
4. **背面铜窗：** 在 EP 投影区（可略放大）铺实铜，与热过孔相连；开窗或可焊桥按手册与装配工艺。  
5. **对侧 keepout：** 背面铜窗上 **禁止** 放置阻挡散热的高器件（大电感/高连接器）；小阻容需评估是否挡回流焊与散热——优先清空 EP 投影。  
6. **与 SW 环隔离：** 热地过孔勿成为 SW 噪声灌入敏感 LDO 的捷径；低噪声 LDO（ADM7154 等）热地与 SW 环回流点拉开。  
7. **1OZ 锁：** 不可靠减铜厚提高热导的幻想；靠 via 数量与铜窗面积。  

### 4.2 验收（单颗 PMIC）

| 检查 | 通过标准 |
|---|---|
| Via 落在 EP | 全部在 EP 铜内；无飘孔 |
| 背面铜窗 | 覆盖 EP 投影；与 via 同网（通常 GND） |
| 对侧干涉 | EP 投影无大器件挡窗；courtyard DRC 无 hard |
| 手册对照 | P0 强制；P1 有摘录或链接笔记 |
| 门禁 | 仍标 TRIAL；不因热窗宣称电源岛 GO |

### 4.3 与 SW2 背面电感的关系

L0202/C0220 在背面近 SW2：**不要**把 U0203 EP 背面铜窗与 L0202 本体撞叠到无法回流；铜窗可异形避让电感焊盘，但须保持 via 到窗的连续铜。细排时优先保证 **U0203 EP 窗**，电感可微挪（人机仍不动）。

---

## 5. 「确认后即可开始」验收条件

Fei 确认本档（或等价书面「按 routing-plan 开 P0」）后，**仅**允许启动下表「首开」范围；其余优先级仍按其 Don't 执行。

| 项 | 要求 |
|---|---|
| 方案已存档 | 本文件在 `docs/specs/` 且副本在评估 docs |
| Skill 已沉淀 | 见 §7；代理人布线前必须加载该 skill |
| 门禁复述 | 确认话术中仍承认 HS/RF/入口铜 NO-GO、TRIAL≠GO |
| **首开模块** | **P0 电源管理**（热过孔/背面铜窗 → SW→L→Cout 短环 → 就近 PG/EN/FB） |
| 明确不做 | P5 定长；P6 大电流；P3 天线长线；岛 freeze；发板 |
| HMI | 保持固定 |
| Assembly | 有 footprint/丝印位移则同步 |

**推荐启动句（供 Fei 确认时使用）：**  
「确认 routing-plan-priority-2026-10-30：先开 P0 电源（含 PMIC 热窗），其余按档执行；铜门禁不放。」

---

## 6. 注意事项总表（跨模块）

1. **人机固定** — 无 Fei 明示不挪 HMI 相关。  
2. **Assembly 同步** — 器件/丝印一动就更新 `hardware/kicad/pascal-sdr-min/assembly`（`silk_map.py`）。  
3. **干涉** — 布前/布后跑 courtyard；soft 可记 OPEN，hard 对锁定件必须 0。  
4. **散热** — 有 EP 的电源芯片按 §4；P1 器件先核手册。  
5. **回流与环路** — SW 环面积最小；敏感模拟地远离 SW。  
6. **1OZ / 3.5 mil** — 全程遵守厂签设计锁。  
7. **备份** — 写 PCB 前备份 `D:\pascal-build\pcb\` 时间戳副本。  
8. **不 commit / 不推送** — 除非 Fei 明示「提交」「推送」。  
9. **不抬门禁** — 任何 TRIAL 连通不得改写 NO-GO 闸。  
10. **文档** — 每轮布线写 `docs/specs/*-trial-*-YYYY-MM-DD.md` 纪要。  

---

## 7. Skill 沉淀（可复用配方）

> **Skill 名建议：** `pascal-sdr-routing`  
> **何时用：** 任何 Pascal SDR（pascal-sdr-min）PCB 布线、电源扇出、热过孔、TRIAL 连通、或「能否开布」判断之前。  
> **工具现状：** 本轮 Cursor `UpdateSkill` 不可用；正文先落本档。可用时按下列 frontmatter+body 写入 skill，链接形式 `[pascal-sdr-routing](sand-workflow:pascal-sdr-routing)`。

### Skill body（GENERIC；项目常数见本档 §1–§4）

```markdown
---
name: pascal-sdr-routing
description: >-
  Before any Pascal SDR (pascal-sdr-min) PCB routing, power fanout, PMIC
  thermal vias, or "can we start routing" decisions. Enforces module order
  P0–P6, copper gates, HMI lock, assembly sync, and thermal-via recipe.
---

# Pascal SDR routing order

## Before any copper

1. Re-read gate status: F25-SI S1 may be CLOSE; high-speed / RF long routes /
   entry high-current / power-island freeze / placement-fab stay NO-GO unless
   the owner explicitly lifts that gate. TRIAL ≠ copper GO.
2. Treat HMI (display/keys/LEDs/related mechanics) as fixed unless the owner
   names a move.
3. If any footprint or silkscreen position will change, plan to regenerate
   `hardware/kicad/pascal-sdr-min/assembly` (e.g. silk_map.py) in the same turn.
4. Backup the `.kicad_pcb` before writes.
5. Do **not** start routing until the owner confirmed the current routing-plan
   archive (or said to start a named module).

## Module order (do not skip gates)

| Pri | Module | Allow | Forbid |
|---|---|---|---|
| P0 | Power PMICs | SW→L→Cout short loops; EP thermal via + back copper window | Island freeze; entry high-current |
| P1 | Low-speed / control | LS, PG/EN, I2C, fan, LEDs off HS corridors | Freeze LS as final |
| P2 | Clocks / SYNC stubs | Short stubs near SYNCIN / probe points | SYNCIN final copper GO |
| P3 | RF near-end | π / choke stubs only | Antenna long routes; RF copper GO |
| P4 | Plane stitch | Trial stitching / via fence | Power-island freeze |
| P5 | HS fanout draft | Only after corridor rules (S2) on board | Length-match freeze |
| P6 | Entry F24 | Pad stitch / stubs | High-current copper until UIS + owner GO |

Default start after confirmation: **P0**.

## Thermal via recipe (EP PMICs)

1. Verify datasheet thermal pad / via table.
2. Via array under EP to GND planes and a **backside copper window**.
3. Keepout tall parts on the window; keep 1OZ stackup; ≥3.5/3.5 mil.
4. Do not short SW noise into quiet LDO thermal grounds.

## Per turn

- Prefer trial short nets; log a dated docs/specs note.
- No commit/push unless the owner says so.
- Never relabel a NO-GO gate because trial copper exists.
```

---

## 8. 修订

| 日期 (Asia/Shanghai) | 内容 |
|---|---|
| 2026-10-30 | 初版：门禁、P0–P6、热过孔配方、确认验收、skill 正文；**未开布** |

---

## 9. 等待 Fei

请确认：

1. 是否同意 **先开 P0**（PMIC 热窗 + SW→L→Cout）？  
2. 是否按 §7 将 `pascal-sdr-routing` 定为布线前必读 skill？  
3. 确认后是否立即开始 P0（仍不抬铜 GO、不 commit 除非另说）？
