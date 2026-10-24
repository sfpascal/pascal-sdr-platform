# F24 换料候选（2026-10-23）

> 状态：**锁料已定**；**原理图/BOM 文本已改（2026-10-23）**（D0101/D0102=TVS1800DRVR，Q0110=SQJQ980EL，D0113=SMAJ24CA，D0112 VIN=TVS2200 KEEP）；见 [`f24-pre-schematic-checklist-2026-10-23.md`](f24-pre-schematic-checklist-2026-10-23.md)；入口大电流铜 / placement freeze 仍 **NO-GO**。  
> 决策前提：Fei 已选 **F24=A**（见 [`f24-surge-entry-options-2026-10-23.md`](f24-surge-entry-options-2026-10-23.md)）。  
> 目标裕量（选项 A）：钳位峰值相对后级 Abs/额定 **≥15–20% 或 ≥4–5 V（取更严者）**。  
> 依据：仓库 `surge-protection-review` / `vin-protection-stock-eval` / `port-tvs` / `pcb-remediation-plan` §3；公开手册核对 TI TVS1800、Vishay SQJQ960EL / SQJQ980EL。

---

## 1. 迫使升级的电气限值（仓库原文）

| 链路 | 现钳位 / 浪涌器件 | 后级限值 | 纸面裕量 | 来源 |
|---|---|---|---|---|
| Type-C VBUS → `TPS25730` | `TVS2200`：V<sub>C</sub> max **28 V** @ 40 A（8/20 µs）；125 °C / 35 A 约 **28.35 V** | Abs max **28 V**（负向 −0.3 V） | **≈0 V**（高温角可能略超） | F24 选项表；`surge-protection-review` S5；`port-tvs` §3.1 |
| 正常工作电压 | PD **9–15 V**（产品禁止依赖 **20 V PDO**） | 正常最高约 **15.75 V** | — | 冻结表产品定位；`power-architecture` |
| Nano-Fit → `SQJQ900E` | `SMAJ24CA`：V<sub>RWM</sub> **24 V**，V<sub>BR</sub> 26.7–29.5 V，V<sub>C</sub> **38.9 V** @ 10.3 A | FET **V<sub>DSS</sub> 40 V** | **约 1.1 V** | F24 选项表；`SMAJ24CA` / `SQJQ900E` README；`vin-protection-stock-eval` |
| 反接 + 瞬态叠加（分析值） | Type-C 在线时实验室口 −38.9 V 级钳位 | Q2 短时约 **59 V** 雪崩应力 | 相对 40 V **不足**；现靠 UIS 叙述不作规格承诺 | `vin-protection-stock-eval` §2.2.7；`pcb-remediation` §3.2 |
| Nano-Fit 直流规格 | 现行允许 **≤ 24 V DC**（可反接） | `SMAJ24CA` V<sub>RWM</sub>=24 V | 不可静默降规格 | `vin-protection` §5；`small-parts-lock` |

相关但本次表内不换（记 TBD）：VIN 汇流节点仍有 1× `TVS2200`（护 `TPS25730` PPHV / `TPS259474L` IN 的 28 V）；换 Type-C 口级 TVS 后仍须复核该节点热插峰值。

---

## 2. Type-C / PD 侧：替换现 `TVS2200DRVR`

现料：TI **`TVS2200DRVR`**（WSON-6 2×2 / DRV），V<sub>RWM</sub> 22 V，Flat-Clamp，V<sub>C</sub> typ 27.7 V / max ≈28 V @ 40 A。

### 2.1 对比

| 项 | 现 `TVS2200DRVR` | 候选 **T1** `TVS1800DRVR` | 候选 **T2** `SMAJ16A`（单向） | 候选 **T3** `TVS1400DRVR` |
|---|---|---|---|---|
| 封装 | WSON-6 2×2 | **同封装脚位** | SMA（DO-214AC） | 同 DRV |
| V<sub>RWM</sub> | 22 V | **18 V** | 16 V | 14 V |
| V<sub>BR</sub>（典型/范围） | 24.6–27.6 V（仓库） | 19.5–23.8 V（typ 21.3） | 17.8–19.7 V | min 16.2 V |
| V<sub>C</sub> @ 浪涌 | max **28 V** @ 40 A；热角 ~28.35 V | max **23.4 V** @ 40 A（27 °C）；**24.7 V** @ 35 A（125 °C） | 26.0 V @ 15.4 A（10/1000 µs，SMAJ 表） | typ 18.4 / max 19.3 @ 43 A |
| 相对 28 V 裕量 | ≈0 V | **4.6 V（~16%）**；热角 3.3 V（~12%） | ~2 V（不足目标） | 大，但见下 |
| 对 15.75 V 正常工作 | OK | OK（V<sub>RWM</sub> 18 > 15.75；V<sub>BR</sub> min 19.5） | 贴边（16 V） | **否**（14 < 15.75，会持续导通） |
| BOM / 布局 | 已锁 | **封装 drop-in**；改 MPN + LCSC | 改焊盘，口级重排 | 不可用 |
| 仓库历史态度 | TI 推荐；S5 曾 Info 接受 | `port-tvs` §4 **曾列入「不要选」**（15 V+振铃易动作；20 V 砖持续钳） | `port-tvs` 对 SMAJ18 已否（V<sub>C</sub>~29） | 未锁；电气不适用 15 V PD |

公开手册：TI TVS1800 SLVSED4A（max clamp 24.7 V @ 35 A / 125 °C；40 A / 27 °C max 23.4 V）。

### 2.2 Type-C 推荐

**推荐 T1：`TVS1800DRVR`（C1/C2 各 1，共 2；若 VIN 节点同步策略另议）**

- **理由：** 同 DRV 封装，几乎不动铜；在产品已冻「禁止依赖 20 V PDO」前提下，V<sub>RWM</sub>=18 V 覆盖 15.75 V；相对 `TPS25730` 28 V 纸面裕量约 **4.6 V / 16%**，贴近选项 A 的 ≥4–5 V 门槛（热角 35 A 时略低于 15%，须示波确认）。  
- **须接受的行为变化：** 15 V 热插若振铃越过 ~21 V，TVS **会动作**——对浪涌管这是功能，不是误焊；与 `port-tvs` 旧「不要选」冲突，**因 F24=A + 禁 20 V PDO 而翻案**，需 Fei 书面确认。  
- **不可选 T3；T2 封装与裕量均差，仅作无 DRV 货源时的退路讨论。**

**Fei 须确认：**  
1) 接受「15 V 热插可短暂钳位」；  
2) strap / 监管继续硬禁 20 V PDO；  
3) 是否一并评估 VIN 节点那颗 `TVS2200`（建议首轮仍先换口级 2 颗）。

---

## 3. Nano-Fit 侧：`SMAJ24CA` + `SQJQ900E` 对

现料：入口双向 **`SMAJ24CA`** + 背靠背双 N **`SQJQ900E`**（40 V，PowerPAK 8×8L Dual，R<sub>DS(on)</sub> 3.9 mΩ @ 10 V）。

### 3.1 对比

| 项 | 现方案 | 候选 **N1** 保 TVS + 升 FET | 候选 **N2** 同封装 60 V | 候选 **N3** 降口压换 TVS |
|---|---|---|---|---|
| TVS | `SMAJ24CA`：V<sub>RWM</sub> 24 / V<sub>C</sub> 38.9 @ 10.3 A | **保持** | **保持** | `SMAJ22CA`：V<sub>RWM</sub> 22 / V<sub>C</sub> 35.5 @ 11.3 A |
| FET | `SQJQ900E` 40 V | **`SQJQ980EL`** 80 V | `SQJQ960EL` 60 V | 仍 40 V |
| 正向钳位裕量（38.9 vs V<sub>DSS</sub>） | 1.1 V | **41.1 V（~52%）** | 21.1 V（~35%） | 对 40 V 仍仅 ~4.5 V；且 **不能承 24 V DC** |
| 反接叠加 ~59 V 分析 | 雪崩，UIS 不作承诺 | **80≥59×1.2**，对齐 `pcb-remediation` §3.2 | 60≈59，**电压裕量仍薄** | 不变差 |
| R<sub>DS(on)</sub> max @ 10 V | 3.9 mΩ | **13.5 mΩ** | 9.0 mΩ | — |
| E<sub>AS</sub>（0.1 mH） | 125 mJ（仓库） | **36 mJ**（公开表） | **34 mJ** | — |
| 封装 | PowerPAK 8×8L Dual | **同族双管**（焊盘按 Vishay 8×8L Dual 推荐核对） | 同族 | SMA 同；规格变 |
| 实验室口直流 | ≤24 V | **保持 ≤24 V** | 保持 | 须降为 ≤20/22 V（需用户确认） |

公开手册：Vishay SQJQ960EL doc 76020；SQJQ980EL doc 76465。同族 PowerPAK 8×8L Dual 推荐焊盘图共用（Vishay PAD Pattern）。

### 3.2 Nano-Fit 推荐

**推荐 N1：保持 `SMAJ24CA` + 换 `SQJQ980EL-T1_GE3`（或同订货码工业/车规档）**

- **理由：** 正向 38.9→80 V 裕量远超目标；反接叠加 ~59 V 场景满足 remediation「V<sub>DSS</sub> ≥ 峰值×1.2 → 看 80 V」；**不降低 24 V 实验室口规格**；封装同族，入口区改料号为主，焊盘以手册核对后尽量复用现 `pascal:Vishay_PowerPAK_8x8L_Dual`。  
- **代价：** R<sub>DS(on)</sub> 升至 13.5 mΩ → 3 A 双管导通损耗约 **0.24 W** 量级（仍远低于旧肖特基 ~1.2 W）；E<sub>AS</sub> 从 125 mJ 降到 36 mJ → **雪崩能量变差，必须用脉冲实测 / UIS 复核，不得只看 V<sub>DSS</sub>**。  
- **N2（60 V）** 作成本/货源退路：正向裕量已够，但反接叠加电压仍贴边，**不作为首选**。  
- **N3** 仅当 Fei 书面同意降低实验室口电压规格时再开。

**Fei 须确认：**  
1) 终选 80 V（N1）还是接受 60 V（N2）；  
2) 客供 `SQJQ900E` 库存如何处理（本批换料 / 用完）；  
3) 是否同步跑 `LTC4368`/`LM74700`/栅极钳位 Abs 复核（remediation 要求）。

---

## 4. 建议锁料组合（待确认）

| 位置 | 现 MPN | 建议 MPN | 数量/板 | 封装风险 |
|---|---|---|---|---|
| C1/C2 VBUS TVS | `TVS2200DRVR` | **`TVS1800DRVR`** | 2 | 极低（同 DRV） |
| Nano-Fit 入口 TVS | `SMAJ24CA` | **保持** | 1 | 无 |
| 背靠背 FET | `SQJQ900E` | **`SQJQ980EL`**（订货码待 sourcing） | 1 | 低–中（同族 Dual；核对焊盘与高度） |
| VIN 节点 TVS | `TVS2200DRVR` | **本轮暂保持**；热插超标再议 | 1 | — |

纸面裕量（确认后）：

- Type-C：28 − 23.4 ≈ **4.6 V（~16%）** @ 40 A / 27 °C；热角示波前标 **CONDITIONAL**。  
- Nano-Fit 正向：80 − 38.9 ≈ **41 V**；反接叠加按 80 vs ~59 ≈ **+35%**（电压）；E<sub>AS</sub> **TBD 实测**。

---

## 5. 入口铜冻结前检查清单（短）

- [ ] Fei 书面确认 §4 MPN（尤其 `TVS1800` 翻案与 `SQJQ980EL` vs 960）。  
- [ ] `qualify` / LCSC·授权渠道库存与订货码写入 `.pcba-workflow/sourcing-lock.csv`（**勿伪报 PASS**）。  
- [ ] 下载手册入 `docs/datasheet/{TVS1800,SQJQ980EL}/`；核 PowerPAK 焊盘 vs 现封装。  
- [ ] 改原理图生成器 + `conncheck`；更新 `small-parts-lock` / `port-tvs`「不要选」表（删掉对 TVS1800 的绝对禁止，改为带条件允许）。  
- [ ] 重算 3 A 导通损耗与局部温升；复核 `LM74700` VCAP≥10×C<sub>iss</sub>（Qg/Ciss 变化）。  
- [ ] **仍不** placement-freeze 入口大电流铜；脉冲最小集沿用 F24 选项文 P1–P5（判据按新钳位改写）。  
- [ ] PPHV / FET 漏极示波：峰值相对 Abs 留足目标裕量后，方可谈入口铜 GO。

---

## 6. 明确不写死 / TBD

- VIN 节点 `TVS2200` 是否跟换：待 Type-C 口级换料后的热插数据。  
- `SQJQ980EL` 相对 `SQJQ900E` 的 UIS/E<sub>AS</sub> 是否覆盖反接叠加能量：**须仿真或台架**，本文只给手册表值。  
- 嘉立创 C 号、实时库存、单价：本文未查，走 sourcing。  
- 不得把本文件当作入口铜已冻结。

## 锁料决策（2026-10-23）

- **FET：SQJQ980EL（80 V）** — Fei 确认（FET=980）。须完成 UIS/脉冲与 sourcing 复核后再改原理图。
- **VBUS TVS：TVS1800DRVR** — Fei 确认（TVS=1800）。继续硬禁 20 V PDO；改原理图前核对 footprint/订货码。
- Nano-Fit TVS 保持 SMAJ24CA。
- 入口大电流铜仍 NO-GO。
