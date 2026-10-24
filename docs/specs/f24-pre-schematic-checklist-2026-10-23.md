# F24 改原理图前检查清单（2026-10-23）

> 状态：**锁料已定；原理图/BOM 文本已改；生成器已对齐（2026-10-23）；供应门已关；入口大电流铜仍 NO-GO**。  
> 锁料（Fei 2026-10-23）：VBUS **`TVS1800DRVR`** + Nano-Fit FET **`SQJQ980EL`** + Nano-Fit TVS **`SMAJ24CA`（保持）**。  
> 决策依据：[`f24-surge-entry-options-2026-10-23.md`](f24-surge-entry-options-2026-10-23.md)、[`f24-replacement-candidates-2026-10-23.md`](f24-replacement-candidates-2026-10-23.md)、[`application-freeze-table-2026-10-23.md`](application-freeze-table-2026-10-23.md)。  
> **入口大电流铜 / placement freeze 仍 NO-GO**，本清单全部勾完且 UIS/脉冲判据改写前，不得改 KiCad 网络/铜。

---

## 0. 硬禁与门禁（先读）

- [ ] **硬禁 20 V PDO**：strap / 监管 / 说明书继续禁止依赖 20 V；正常工作最高按约 **15.75 V**。
- [ ] **入口大电流铜仍 NO-GO**：本清单通过 ≠ 允许改入口铜或 placement freeze。
- [ ] 本轮允许的文档动作：MPN、BOM 位号备注、sourcing、手册归档、脉冲判据改写；**不**动原理图生成器网络，除非 Fei 另开「改图」任务。

---

## 1. Footprint / 封装兼容

### 1.1 VBUS 口级 TVS：`TVS2200DRVR` → `TVS1800DRVR`

- [ ] 确认两者均为 TI **WSON-6 2×2 / DRV**，现封装 `*DRVR` 可 **drop-in**（焊盘/丝印/高度无改）。
- [ ] 核对手册焊盘图与现库封装一致（中心散热焊盘、pin1 标记）。
- [ ] 设计位号：口级 C1/C2（共 2 颗）改 MPN；**勿误改 VIN 汇流节点那颗**（见 §4）。
- [ ] 更新 `port-tvs` 等文对 TVS1800 的「不要选」表述为 **带条件允许**（F24=A + 禁 20 V PDO）。

### 1.2 背靠背 FET：`SQJQ900E` → `SQJQ980EL`

- [ ] 确认同族 **PowerPAK 8×8L Dual**；下载 Vishay PAD Pattern，与现 `pascal:Vishay_PowerPAK_8x8L_Dual` **逐脚比对**（源/漏分区、散热岛、高度）。
- [ ] 引脚兼容结论写入本清单备注：□ 完全复用 / □ 需微调铜（微调仍属改图，须另开任务）。
- [ ] 订货码锁定工业/车规档（如 `SQJQ980EL-T1_GE3` 或 sourcing 等价码），写入 BOM 备注。
- [ ] 接受代价记账：R<sub>DS(on)</sub> ↑、E<sub>AS</sub> ↓（手册约 36 mJ @ 0.1 mH）→ **必须**跑 §5 UIS/脉冲，不得只看 80 V V<sub>DSS</sub>。

### 1.3 Nano-Fit TVS

- [ ] **保持 `SMAJ24CA`**；实验室口直流规格仍 **≤ 24 V DC**（可反接），不静默降规格。

---

## 2. 订货 / LCSC / 锁料表

- [x] LCSC C#：`TVS1800DRVR`=**C2649846**；`SQJQ980EL-T1_GE3`=**C3279487**（见 sourcing-followup）。
- [x] **供应门永久关闭**（2026-10-23）：[`supply-freeze-confirmation-2026-10-23.md`](supply-freeze-confirmation-2026-10-23.md) — **不再**核实时库存/交期/买家；lock 行 `USER_REVIEW` 失去供应阻塞含义（勿借此改电气 PASS）。
- [ ] 手册 PDF 归档：`docs/datasheet/TVS1800/`、`docs/datasheet/SQJQ980EL/`（工程卫生，**非**供应门）。
- [x] 旧料策略：本批按 F24=A 文本换料推进；供应维不再追问客供渠道。

---

## 3. 电气与系统约束（改图前书面确认）

- [ ] 接受「15 V 热插若振铃越过 ~21 V，TVS1800 **会动作**」——对浪涌管是功能；与旧 `port-tvs` 禁令冲突已由 F24=A 翻案。
- [ ] Type-C 纸面裕量：相对 `TPS25730` Abs 28 V，TVS1800 V<sub>C</sub> max ≈23.4 V @ 40 A → 约 **4.6 V / 16%**；热角 35 A / 125 °C 约 24.7 V → 示波前标 **CONDITIONAL**。
- [ ] Nano-Fit：正向 38.9 V vs 80 V 裕量充足；反接叠加 ~59 V 分析对齐 80 V；**E<sub>AS</sub> 变差须实测**。
- [ ] 重算 3 A 导通损耗（约 0.24 W 量级）与局部温升；复核 `LM74700` VCAP≥10×C<sub>iss</sub>（Qg/Ciss 变化）。
- [ ] （可选并行）`LTC4368` / 栅极钳位 Abs 复核记账，不阻塞 sourcing。

---

## 4. VIN 汇流节点第二颗 `TVS2200`（keep-or-swap）

现况：Type-C 口级 2× 将换 `TVS1800`；**VIN 汇流节点仍有 1× `TVS2200DRVR`**（护 `TPS25730` PPHV / `TPS259474L` IN 的 28 V）。

- [x] **本轮默认 KEEP** 该节点 `TVS2200`（D0112；候选表 §4；改图已遵守）。
- [ ] 口级换料后的热插示波若 PPHV/VIN 峰值仍贴 28 V，再开 **swap→TVS1800** 或其它方案；不得在无数据时静默双换。
- [ ] 改 BOM 时明确区分：口级 C1/C2 vs VIN 节点位号，避免一次替换三颗。

---

## 5. UIS / 脉冲用例（改图后、入口铜 GO 前必跑）

判据按 **新钳位** 改写（相对 F24 选项文旧 P1–P5）：

| ID | 刺激 | 测点 | 新判据（草案） |
|---|---|---|---|
| P1 | Type-C **15 V** 热插（短线 + ≥1 m 各一） | VBUS、PPHV/`TPS25730` 近端 | 峰值相对 28 V Abs 留足目标裕量（纸面目标 ≥4–5 V）；芯片无闩锁/损坏；允许 TVS1800 短暂动作 |
| P2 | Type-C 带载拔线（电缆反冲） | VBUS 负向 | 不低于 −0.3 V Abs（PMEG4030ER 协助） |
| P3 | Nano-Fit 12 V / 20 V 热插 | TVS 后、FET 漏极 / VIN | 峰值 **< 80 V**（按 SQJQ980EL）；器件无失效 |
| P4 | Nano-Fit 反接（有/无 Type-C 在线） | 实验室口、VIN、Q2 | 无损坏；记录是否进入雪崩及能量是否在 E<sub>AS</sub> 叙述内 |
| P5 | （可选）24 V 误接稳态 | 实验室口 | 按拓扑：Q1 应切断；记录行为 |
| U1 | UIS / 反接叠加能量复核 | FET | 手册 E<sub>AS</sub>（约 36 mJ）vs 台架/仿真能量；**不得**仅用 V<sub>DSS</sub>=80 关闭 |

- [x] 脉冲表书面判据：[`f24-uis-pulse-plan-2026-10-23.md`](f24-uis-pulse-plan-2026-10-23.md)（线长/温度/重复/档位字段已列；**无台架结果**）。
- [ ] P1–P4（及 U1）归档截图后，才可讨论入口大电流铜 GO。
- [x] LCSC C# 跟进表：[`f24-sourcing-followup-2026-10-23.md`](f24-sourcing-followup-2026-10-23.md)（库存/单价仍 TBD）。

---

## 6. 改图开门条件（全部勾选才可开原理图任务）

- [ ] §1 Footprint 兼容结论已写（DRV drop-in；PowerPAK 焊盘结论）。
- [x] §2 供应维已由供应冻结关闭（C# 已记；不再买家评估）。
- [ ] §3 电气确认（含 20 V PDO 硬禁、15 V 可钳位行为）Fei 已知晓。
- [ ] §4 VIN 节点 KEEP 策略已确认。
- [ ] §5 脉冲/UIS 判据已按新料改写（可先书面，实测在改图后）。
- [x] Fei 明示「开改图」（2026-10-23）——已做 MPN/Value 文本；**网络拓扑未改；入口铜仍 NO-GO**。

---

## 7. 改图动作清单（2026-10-23 已执行文本层）

1. **DONE 文本层：** D0101/D0102 Value→`TVS1800DRVR`；Q0110→`SQJQ980EL`；D0113 `SMAJ24CA` 保持；D0112 VIN `TVS2200DRVR` **KEEP**；sourcing-lock 已拆行。  
2. **未做：** `conncheck`、`small-parts-lock`/`port-tvs` 全文翻案、datasheet PDF 归档。**LCSC 实库存核已取消**（供应门关）。生成器 `p01.py`/`p01b.py` 文本已与 sch 对齐。  
3. circuit-review **F24** 证据仍待脉冲/UIS。  
4. **仍不** placement-freeze / 改入口大电流铜（PCB 仅同步 Value 字段，未动坐标/焊盘）。

---


## 8. 原理图/生成器一致性核对（2026-10-23，纸面）

> 只核对 **MPN/Value/lib 文本**与锁料；**不**声称 conncheck 重跑、**不**改入口铜。

| 位号 | 锁料 | `01_power_entry` / `01b_vin_efuse` | 生成器 | 结论 |
|---|---|---|---|---|
| D0101 / D0102 | `TVS1800DRVR` | Value=`TVS1800DRVR`；lib_id 仍 `Power_Protection:TVS2200DRV`（同 DRV drop-in） | `p01.py` Value 已改 → `TVS1800DRVR` | **一致** |
| D0112 | `TVS2200DRVR` KEEP | Value=`TVS2200DRVR` | `p01.py` 保持 `TVS2200DRVR` | **一致（KEEP）** |
| Q0110 | `SQJQ980EL` | Value=`SQJQ980EL`；lib_id=`pascal:SQJQ980EL` | `p01b.py` 已改 → `pascal:SQJQ980EL` / Value `SQJQ980EL` | **一致** |
| D0113 | `SMAJ24CA` KEEP | Value=`SMAJ24CA` | `p01b.py` 保持 `SMAJ24CA` | **一致（KEEP）** |

- [x] 上表文本层已核（本机 sch + pages）。  
- [ ] PowerPAK PAD Pattern vs `pascal:Vishay_PowerPAK_8x8L_Dual` 几何（§1.2）— **仍 OPEN**，挡铜不挡供应。  
- [ ] UIS/脉冲台架（§5）— **仍 OPEN**；入口铜 NO-GO。

## 明确不写死

- 不得把本清单当作入口铜已冻结或 F24 电气已闭环。  
- UIS/E<sub>AS</sub> 覆盖性以台架为准；手册表值只作下限参考。  
- VIN 节点是否跟换：待口级热插数据。
