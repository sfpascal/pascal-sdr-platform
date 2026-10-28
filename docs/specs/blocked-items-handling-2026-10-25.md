# 纸面关不掉 / 仍阻塞项 — 详细清单与建议处理（2026-10-25）

> **目的：** 对照 [remaining-open-sweep-2026-10-24.md](remaining-open-sweep-2026-10-24.md)、[evaluation-completion-matrix-2026-10-23.md](evaluation-completion-matrix-2026-10-23.md)、[application-freeze-table-2026-10-23.md](application-freeze-table-2026-10-23.md)，把**纸面 alone 关不掉**或**仍挡铜/发板/量产释放**的项一次列全，并给可执行处理建议。  
> **不做：** 伪关 finding；虚构台架 PASS；重开供应门；自动放行任何铜 GO。  
> **供应门：** 永久 **CLOSED**（[supply-freeze-confirmation-2026-10-23.md](supply-freeze-confirmation-2026-10-23.md)）— 本文件不催交期/库存/EOL 买家评估。  
> **铜总闸：** 入口大电流 / RF 最终 / LPDDR·JESD·SYSREF·GTH·USB3·PCIe·SYNCIN / 电源岛 freeze / placement freeze / 发板 → 仍 **NO-GO**。

---

## 0. 总览（本文件覆盖）

| 类 | 数量（约） | 含义 |
|---|---:|---|
| Finding / 工作包仍 OPEN 或 COND | **18** | F02–F07、F12 实现、F13 首板、F14/F15 落地跟踪、F24、F25-PWR/SI、F28/F29、CY、OUT、HDL 产品链、LS 执行 |
| 残余工程风险（非独立 F##） | **2** | PSINTFP 余量；SSD 峰流首板 |
| 铜 / 门禁总闸 | **5** | 入口、RF、高速（含 SYNCIN）、电源 freeze、placement/发板 |
| **合计条目** | **25** | 下文 §1–§3 逐条；§4 优先级 |

**已纸面关、本文件不重开：** F01 频段契约、F08–F11、F12 书面审签、F13–F15 **契约**、F16–F23、F26–F27、F30 I/O 属性、EOL/供应维、`JESD_4LANE_FREEZE`（4 GTH 预算）、PWR-MARGIN 纸面整改（U0304→TPS62916；去耦×1.2）。

---

## 1. Finding / 工作包（纸面关不掉）

### 1.1 F06 — SYNCIN 共模 / 探点

| 字段 | 内容 |
|---|---|
| **ID / 短名** | **F06** — SYNCIN 共模 −52 mV；Path=`PROBE` |
| **现状** | **OPEN（PROBE）**。原理图 `TP0962–65` 已加（`JSYNC.RX/ORX_SYNC_*`，09 页）；**PCB 靠 U0901 SYNCIN 球仍 OPEN**；P3–P5 示波全空。SYNCIN 最终铜 **NO-GO**。 |
| **纸面为何关不掉** | 共模是否合格只能球端/近端示波证明；原理图探点 ≠ 布局到位 ≠ 台架 PASS。 |
| **依赖** | PCB 布局；首板示波；F30 内部 100 Ω 确认（纸面已有）；不改端接/不加 AC 耦作为「伪关」。 |
| **建议处理** | **下一步：** 低速试布阶段把 `TP0962–65` 四焊盘放到 **U0901 SYNCIN 近端**（封装 `TestPoint_Pad_D0.5mm`），避开高速最终走廊冻结。成板后按 [f06-probe-checklist-2026-10-24.md](f06-probe-checklist-2026-10-24.md) P1–P5 示波。 **Owner：** PCB layout（放 TP）→ 实验室/Fei（示波）→ Fei 签关。 **COND：** TP 已进 PCB 且网名正确时可标「探点布局 COND」。 **CLOSE：** P3–P5 全 PASS。 |
| **推迟风险** | 首板无法测共模；JESD 建链失败时缺根因数据；误冻 SYNCIN 铜后改版成本高。 |
| **证据** | [f06-probe-checklist-2026-10-24.md](f06-probe-checklist-2026-10-24.md)；[f06-close-path-2026-10-23.md](f06-close-path-2026-10-23.md) |

---

### 1.2 F04 — PS_REF_CLK 边沿

| 字段 | 内容 |
|---|---|
| **ID / 短名** | **F04** — `PS_REF_CLK` 边沿（DS925 ≤2.22 ns vs XO 手册 ≤4 ns） |
| **现状** | **DRAFT / 首板依赖**。原理图 **`TP0463`** 已挂 `REFCLK.PS_REF_CLK`（04 页）；**PCB 靠 U0501 球仍 OPEN**；无球端波形。 |
| **纸面为何关不掉** | XO 手册边沿 ≠ 球端保证；必须球端 20–80% 波形或换料。 |
| **依赖** | PCB 放 TP0463 靠 U0501；台架示波；FAIL 则 Path B 换料/buffer（Fei 明示 `F04=SWAP`）。 |
| **建议处理** | **下一步：** PCB 把 `TP0463` 贴到 **U0501 PS_REF_CLK 球/过孔旁**（勿只贴 Y0404 脚）。首板按 [f04-ps-ref-clk-plan-2026-10-23.md](f04-ps-ref-clk-plan-2026-10-23.md) A2–A5。 **Owner：** PCB layout → 实验室 → Fei（PASS 或 SWAP）。 **COND：** TP 布局完成。 **CLOSE：** 球端 ≤2.22 ns 且幅度/占空合 DS925；或换料后复测 PASS。 |
| **推迟风险** | PS 时钟边沿不合导致启动/抖动异常；发板后只能改版或飞线测。 |
| **证据** | [f04-ps-ref-clk-plan-2026-10-23.md](f04-ps-ref-clk-plan-2026-10-23.md) |

---

### 1.3 F05 — 屏 40 MHz 动态

| 字段 | 内容 |
|---|---|
| **ID / 短名** | **F05** — RM67162 QSPI @ 40 MHz 动态 |
| **现状** | **DRAFT**。DC/IBIS 静态 **PASS**；40 MHz 过冲/建立保持 **OPEN**；串阻终值未定；链 F02 客户图。 |
| **纸面为何关不掉** | 无面板 IBIS 不能伪 PASS；动态只能示波或有限 lumped-C 敏感度。 |
| **依赖** | 首板近 SoC / 近屏端示波；F02 J1201 正式 2D（FPC 长/补强假设）；串阻收敛。 |
| **建议处理** | **下一步：** 显示相关 Default 可试布；首板 D1–D4 示波（[f05-display-dynamic-plan-2026-10-23.md](f05-display-dynamic-plan-2026-10-23.md)）。并行可做 lumped-C 敏感度（不伪 PASS）。 **Owner：** 实验室 + Fei；F02 归档 Fei/外部。 **COND：** 有波形草稿且串阻候选范围。 **CLOSE：** D3/D4 PASS 且串阻写入 BOM。 |
| **推迟风险** | 屏花屏/不稳定；改串阻多次贴片。 |
| **证据** | [f05-display-dynamic-plan-2026-10-23.md](f05-display-dynamic-plan-2026-10-23.md) |

---

### 1.4 F02 / F03 — J1201 / J1202 官方 2D/STEP

| 字段 | 内容 |
|---|---|
| **ID / 短名** | **F02** `J1201`（`33FXZT-SM1-GAN-TF`）；**F03** `J1202`（`50207-00471-001`） |
| **现状** | **COND / BOT_PAPER（2026-10-26）**。官方 2D/STEP 已入库；bot 已完成尺寸/PN/J1202 脚序纸面核验。**仍 OPEN：** 1:1 插合照片；J1201 pin1↔屏幕 FPC 同侧 Fei 签字；J1202 MP 焊盘 0.7 vs 推荐 1.2 是否加宽。 |
| **纸面为何关不掉** | CLOSE 仍要 1:1 纸样/首件插合；pin1↔FPC 不能只靠 bot。供应冻结 ≠ 本项关闭。 |
| **依赖** | Fei 目视/插合；可选加宽 J1202 MP；机壳高度复核。 |
| **建议处理** | **下一步（Fei）：** (1) 对照 `docs/specs/_tmp_pdf_extract/j1201_*.png` 确认 pin1 与 HD191001C33 FPC 同侧（或改 180°）；(2) 拍 1:1 纸样/首件插合入档；(3) 决定 J1202 MP 是否改为 1.2×1.7。 **Owner：** Fei。 **COND：** 已达（官方图+bot 纸面）。 **CLOSE：** 插合照片 + pin1 签字。挡 **placement freeze / 量产释放**；不挡低速试布（避 courtyard）。证据：[f02-f03-connector-archive-2026-10-23.md](f02-f03-connector-archive-2026-10-23.md)。 |
| **推迟风险** | 壳体/FPC/风扇座干涉；量产开模后改脚序/补强代价大。 |
| **证据** | [f02-f03-connector-archive-2026-10-23.md](f02-f03-connector-archive-2026-10-23.md) |

---

### 1.5 F24 — 入口 TVS/FET PAD + UIS + 入口铜

| 字段 | 内容 |
|---|---|
| **ID / 短名** | **F24** — 入口浪涌（锁料 A：`TVS1800DRVR` + `SQJQ980EL` + `SMAJ24CA`；VIN `TVS2200` KEEP） |
| **现状** | **锁料 + 原理图文本已齐**；**PAD 几何比对 = COND PASS（BOT 2026-10-26）**（见 [f24-pad-geometry-compare-2026-10-26.md](f24-pad-geometry-compare-2026-10-26.md)；`SQJQ980EL` PDF 已归档）；**UIS/热插台架 OPEN**；**入口大电流铜 NO-GO**。供应维已关。 |
| **纸面为何关不掉** | PAD 纸面 COND ≠ UIS 实测 ≠ 铜 GO。 |
| **依赖** | Fei 目视确认 PAD 无镜像；UIS 台架 P1–P5+U1；Fei 明示后才谈入口铜 GO。 |
| **建议处理** | **下一步：** (1) Fei 扫一眼 `sqjq_p9.png` vs footprint；(2) 台架测 UIS。 **禁止** 自动放行入口大电流铜。 **Owner：** Fei（目视）→ 实验室（UIS）→ Fei（铜 GO）。 **COND（PAD）：** 已达 bot 纸面。 **CLOSE 电气：** UIS PASS；**铜 GO：** Fei 明示 + DFM。 |
| **推迟风险** | 入口过压损坏；封装焊盘错误导致大电流通路开路/过热；发板后无法补测 UIS。 |
| **证据** | [f24-pad-uis-paper-status-2026-10-24.md](f24-pad-uis-paper-status-2026-10-24.md)；[f24-pre-schematic-checklist-2026-10-23.md](f24-pre-schematic-checklist-2026-10-23.md) |

---

### 1.6 F25-PWR — 电源环路 / Ceff / 热

| 字段 | 内容 |
|---|---|
| **ID / 短名** | **F25-PWR** — TPS65400 补偿、62913/16 Ceff、LDO 热角点 |
| **现状** | **DRAFT**。大纲 + 归档对照已有；§5.1–5.4 工具仿真/首板格空。电源岛最终铜 freeze **NO-GO**。 |
| **纸面为何关不掉** | 需厂商补偿工具/曲线 + 首板阶跃/纹波/热像；标称 µF 不能关 Ceff。 |
| **依赖** | 工具报告；原厂 Ceff 曲线；壳体/风扇工况；首板；与 F07/PDM 活动性联动（非同一 finding）。 |
| **建议处理** | **下一步：** 填 [f25-pwr-eval-outline-2026-10-23.md](f25-pwr-eval-outline-2026-10-23.md) 角点表；跑 SW1–SW4 补偿；锁料 MLCC Ceff；LDO 热估算 + 首板热像。局部去耦精排/走廊预留允许。 **Owner：** 电源工程师/Fei（仿真）→ 实验室（首板）。 **COND：** A–C 有草稿报告。 **CLOSE：** §5 交付物勾完；铜 freeze 另闸。 |
| **推迟风险** | 环路振荡、偏压后 Cout 不足、LDO 过热；电源岛改版。 |
| **证据** | [f25-pwr-eval-outline-2026-10-23.md](f25-pwr-eval-outline-2026-10-23.md)；[power-margin-decouple-audit-2026-10-24.md](power-margin-decouple-audit-2026-10-24.md) |

---

### 1.7 F25-SI — LPDDR / JESD / USB3 / PCIe

| 字段 | 内容 |
|---|---|
| **ID / 短名** | **F25-SI** — 关键通道 SI |
| **现状** | **BLOCKED**。开门条件 S1–S6 均未满足（见清单）。关键最终铜 **NO-GO**。 |
| **纸面为何关不掉** | 无板厂叠层阻抗回签 + 真实走线/仿真/抽测 + Fei 明示，无法关 SI。 |
| **依赖** | OUT 叠层回签（S1）；走廊规则进 PCB（S2）；UG583 LPDDR（S3）；F06 关闭或风险接受 + 4 GTH 映射（S4）；USB3/PCIe 约束（S5）；Fei 铜 GO 明示（S6）。 |
| **建议处理** | **下一步：** 启动板厂阻抗回签（与 OUT 合并）；只做走廊预留/长度预算纸面更新。 **禁止** 布最终高速铜并冻结。 **Owner：** Fei/结构·板厂（回签）→ PCB/SI → Fei。 **COND：** S1 书面回签到手。 **CLOSE：** S1–S6 全满足且仿真/抽测归档。 |
| **推迟风险** | 发板后 SI 失败整板报废；DDR/JESD 无法 bring-up。 |
| **证据** | [f25-si-blocked-checklist-2026-10-24.md](f25-si-blocked-checklist-2026-10-24.md) |

---

### 1.8 F28 / F29 — RF 板级（扼流 / 隔直）

| 字段 | 内容 |
|---|---|
| **ID / 短名** | **F28** TX choke TCCH-80+；**F29** 100 pF 隔直 |
| **现状** | **DRAFT**。器件级模型 **PASS**；板级仿真/VNA **OPEN**；π 仍 0 Ω/DNP；**RF 最终铜 NO-GO**。 |
| **纸面为何关不掉** | 缺最终叠层 + GPPO launch + 真实 RF 走线；器件 PASS ≠ 板级关。 |
| **依赖** | OUT/叠层；PCB RF 几何；温度/偏置角；首板 VNA/EVM（对齐 F01 A1/A2/B/C）；π 终值 Fei 确认后才写 BOM。 |
| **建议处理** | **下一步：** 按 [f28-f29-board-sim-plan-2026-10-23.md](f28-f29-board-sim-plan-2026-10-23.md) 准备模型 deck（可与 π stub 同 deck）；叠层回签后跑板级；成板 VNA。器件精排允许，最终 50 Ω 铜不冻。 **Owner：** RF/Fei → 实验室 VNA。 **COND：** 板级输入表勾齐且有仿真草稿。 **CLOSE：** A1/A2 等判据 PASS + π 终值入 BOM；RF 铜 GO 另需 Fei + DFM。 |
| **推迟风险** | 回损/插损不合格；π 反复改版；误用器件 PASS 冻铜。 |
| **证据** | [f28-f29-board-sim-plan-2026-10-23.md](f28-f29-board-sim-plan-2026-10-23.md)；[rf-pi-plan-a1-a2-2026-10-23.md](rf-pi-plan-a1-a2-2026-10-23.md) |

---

### 1.9 F07 — 完整 PDM/XPE

| 字段 | 内容 |
|---|---|
| **ID / 短名** | **F07** — 产品级 PDM/XPE |
| **现状** | **DRAFT pointer**。验证工程 `report_power` ≠ 关闭；满载去耦保守 → **不挡**低速试布，**挡**最终 PDM PASS。 |
| **纸面为何关不掉** | 须产品 HDL（ADI 全链，受 `JESD_4LANE_FREEZE`）后的激励功率。 |
| **依赖** | 产品 HDL；PDM/XPE 工具；与 F25-PWR / PSINTFP 复核联动。 |
| **建议处理** | **下一步：** HDL 产品链移植完成后导入 PDM；对照 [f07-pdm-xpe-pointer-2026-10-24.md](f07-pdm-xpe-pointer-2026-10-24.md)。 **Owner：** 固件/HDL → Fei 审功率角点。 **COND：** 产品工程可综合且有初步 report_power。 **CLOSE：** 角点 PDM 归档且与电源方案一致。 |
| **推迟风险** | 核心轨过载（尤其 PSINTFP）；去耦/供电事后不够。 |
| **证据** | [f07-pdm-xpe-pointer-2026-10-24.md](f07-pdm-xpe-pointer-2026-10-24.md)；[hdl-jesd-200mhz-pointer-2026-10-23.md](hdl-jesd-200mhz-pointer-2026-10-23.md) |

---

### 1.10 HDL — 产品 JESD 全链（预算已冻）

| 字段 | 内容 |
|---|---|
| **ID / 短名** | **HDL** — 200 MHz JESD 产品链（非验证工程） |
| **现状** | **GTH 预算已冻** `JESD_4LANE_FREEZE`=4；产品 ADI 全链移植 / 建链 **OPEN**；高速铜 **NO-GO**。 |
| **纸面为何关不掉** | 验证工程 pin/power ≠ 产品建链；需 HDL 实现 + 台上建链。 |
| **依赖** | 固件/HDL 人力；F06 探点/示波；F07；F25-SI / 叠层。 |
| **建议处理** | **下一步：** 在 4 GTH 约束下移植 ADI 链；与 F12 顺序（钟锁后再放 9009 RESET）对齐。 **Owner：** 固件/HDL。 **COND：** 可综合且 lane 映射文档齐。 **CLOSE：** 三链建链证据；铜仍另闸。 |
| **推迟风险** | 首板只能做电源/DDR，RF 数据通路长期打不开。 |
| **证据** | [hdl-jesd-200mhz-pointer-2026-10-23.md](hdl-jesd-200mhz-pointer-2026-10-23.md) |

---

### 1.11 OUT — 板框 / 风道 / 叠层回签

| 字段 | 内容 |
|---|---|
| **ID / 短名** | **OUT** — 机械与叠层签核 |
| **现状** | **DRAFT**。82×96 mm、10L `JLCH101611Y1-2116`、锚点已记；**壳体 STEP / 风道签字 / 板厂阻抗回签 OPEN**。不 placement freeze。 |
| **纸面为何关不掉** | 结构干涉与板厂回签是外部输入；坐标纸面 ≠ 签核。 |
| **依赖** | 结构 STEP；Fei/结构风道方向；板厂书面阻抗；挡 F25-SI S1。 |
| **建议处理** | **下一步：** 送叠层/阻抗问询求回签；并行要壳体 STEP 做干涉=0。 **Owner：** Fei + 结构 + 板厂。 **COND：** 回签 PDF 入档。 **CLOSE：** STEP 干涉清零 + 风道签字 + 回签。 |
| **推迟风险** | SI/RF 仿真无法签核；开盖后风扇/连接器撞壳。 |
| **证据** | [out-mech-stackup-paper-status-2026-10-24.md](out-mech-stackup-paper-status-2026-10-24.md) |

---

### 1.12 CY — Courtyard ~25

| 字段 | 内容 |
|---|---|
| **ID / 短名** | **CY** — courtyard USER_REVIEW |
| **现状** | **USER_REVIEW**；自动摊后约 25 项人工未核。 |
| **纸面为何关不掉** | 须 3D/人工判真干涉 vs 误报；不能自动清。 |
| **依赖** | PCB 人工；DRC JSON；禁侵入关键/RF/入口走廊。 |
| **建议处理** | **下一步：** 按 [courtyard-user-review-plan-2026-10-23.md](courtyard-user-review-plan-2026-10-23.md) §4 簇表逐条；真干涉微移低速件或书面豁免。 **Owner：** PCB layout + Fei 豁免签字。 **COND：** 已知簇处理完。 **CLOSE：** 无未解释 FAIL 或条条有豁免号 + 重跑 DRC。 |
| **推迟风险** | 贴片干涉；为清 DRC 误侵高速走廊。 |
| **证据** | [courtyard-user-review-plan-2026-10-23.md](courtyard-user-review-plan-2026-10-23.md) |

---

### 1.13 LS — 低速受限试布（执行）

| 字段 | 内容 |
|---|---|
| **ID / 短名** | **LS** — 低速 CONDITIONAL GO 执行 |
| **现状** | **准入 CONDITIONAL GO** 已记；**试布执行仍待做人**。不是铜冻结。 |
| **纸面为何关不掉** | 边界文档 ≠ 板上已布线；执行属布局人力。 |
| **依赖** | 避 LPDDR/JESD/RF/入口走廊；与 F06 TP、F02/F03 courtyard、CY 协同。 |
| **建议处理** | **下一步：** 按 [ls-lowspeed-admission-boundary-2026-10-24.md](ls-lowspeed-admission-boundary-2026-10-24.md) 开试布；同步放 F06/F04 TP。 **Owner：** PCB layout。 **COND：** 已有可改试布网。 **CLOSE：** 不适用「关 finding」— 保持 CONDITIONAL；禁止宣称低速已冻。 |
| **推迟风险** | 进度空转；TP 未进板导致首板不可测。 |
| **证据** | [ls-lowspeed-admission-boundary-2026-10-24.md](ls-lowspeed-admission-boundary-2026-10-24.md) |

---

### 1.14 F12 — 固件契约实现 / 示波证据

| 字段 | 内容 |
|---|---|
| **ID / 短名** | **F12** — bring-up 契约 **实现闭环** |
| **现状** | **书面已审签（F12=SIGN）**；§3 状态机/寄存器读回/示波 **OPEN**。 |
| **纸面为何关不掉** | 审签 ≠ 代码与台架证据。 |
| **依赖** | 固件实现；首板示波；挂 F06 TP 示波条。 |
| **建议处理** | **下一步：** 交付状态机/伪代码覆盖总顺序；AD9528 读回与 STATUS0→再放 9009 RESET 示波；`POR_MR_N` 开漏审核；M.2 PERST 时序。见 [firmware-bringup-contract-2026-10-23.md](firmware-bringup-contract-2026-10-23.md) §3。 **Owner：** 固件 → 实验室 → Fei。 **COND：** 状态机合入 + 部分读回。 **CLOSE：** §3 勾选全齐。 |
| **推迟风险** | 未锁钟放 9009、推挽坏 MR、冷插/风扇假设违反契约导致硬件损伤。 |
| **证据** | [firmware-bringup-contract-2026-10-23.md](firmware-bringup-contract-2026-10-23.md) |

---

### 1.15 F13 — 风扇 PID 首板（0% 真停）

| 字段 | 内容 |
|---|---|
| **ID / 短名** | **F13** — MCU_PID + FAILSAFE=FULL（契约已冻） |
| **现状** | **契约 SIGNED**；`G071_SCOPE=SUPERVISOR_THERMAL` 已锁；**固件状态机 + 首板验 0% PWM 真停 OPEN**。 |
| **纸面为何关不掉** | 原厂多保证 25–100%；0% 是否真停只能台架。 |
| **依赖** | G071 固件；I2C 0x30；首板热/风扇台架。 |
| **建议处理** | **下一步：** 实现冷关/热开+PID；首板明确测 0% 是否停转；不得以 0% 作热功耗假设直到 PASS。 **Owner：** 固件 → 实验室 → Fei。 **COND：** 固件合入且通信 OK。 **CLOSE：** 0% 真停（或书面接受「0%≠停」并改策略）+ FAILSAFE 演练。 |
| **推迟风险** | 过热或误设停转；热设计功率预算失真。 |
| **证据** | [f13-stm32g071-fan-pid-feasibility-2026-10-24.md](f13-stm32g071-fan-pid-feasibility-2026-10-24.md)；[f13-firmware-impl-checklist-2026-10-26.md](f13-firmware-impl-checklist-2026-10-26.md) |

---

### 1.16 F14 — 丝印 / 手册正式落地

| 字段 | 内容 |
|---|---|
| **ID / 短名** | **F14** — TC2050 `LABEL`（契约已冻） |
| **现状** | **契约 SIGNED**；原理图警示文案 **已落地（2026-10-25）**；**PCB 文字层 / 装配手册正式节仍 OPEN**。 |
| **纸面为何关不掉** | stub + 原理图备注 ≠ 丝印进 Gerber ≠ 手册受控发布。 |
| **依赖** | PCB 文字层；手册/SOP 编辑；F12 I2 勾选。 |
| **建议处理** | **下一步：** 布局时把 stub 短句写入 J0501 旁丝印；手册收入禁止标准 Cortex 探针条款（[f14-silkscreen-manual-stub-2026-10-24.md](f14-silkscreen-manual-stub-2026-10-24.md)）。 **Owner：** PCB layout + Fei（手册）。 **COND：** 丝印进 PCB。 **CLOSE：** 手册受控版 + F12 I2 勾选。 |
| **推迟风险** | 误用标准探针短路/损坏 UART；产线误操作。 |
| **证据** | [f14-silkscreen-manual-stub-2026-10-24.md](f14-silkscreen-manual-stub-2026-10-24.md) |

---

### 1.17 F15 — 冷插装配规范正式落地

| 字段 | 内容 |
|---|---|
| **ID / 短名** | **F15** — B2B `COLD`（契约已冻；HOT 仅改版备忘） |
| **现状** | **契约 SIGNED**；原理图警示 **已落地**；**接口规范正式节 / 装配 SOP / 丝印贴纸仍 OPEN**。 |
| **纸面为何关不掉** | stub ≠ 受控 SOP；拓扑未改不等于现场执行。 |
| **依赖** | 文档受控；结构是否允许贴纸；产测夹具说明。 |
| **建议处理** | **下一步：** 将 [f15-cold-plug-assembly-note-2026-10-24.md](f15-cold-plug-assembly-note-2026-10-24.md) 收入正式接口规范与装配 SOP；可选丝印 `COLD PLUG ONLY`。 **Owner：** Fei（规范）+ 结构/PCB。 **COND：** SOP 草稿评审。 **CLOSE：** 受控发布 + 产线培训记录（若适用）。 |
| **推迟风险** | 带电插拔/反供损坏电源与 MPSoC。 |
| **证据** | [f15-cold-plug-assembly-note-2026-10-24.md](f15-cold-plug-assembly-note-2026-10-24.md) |

---

### 1.18 F01 残余 — π 终值 / RF 成板数据

| 字段 | 内容 |
|---|---|
| **ID / 短名** | **F01-π** — 频段契约已冻；π 终值未写 |
| **现状** | **A1/A2 频段已冻**；π **保持 0 Ω/DNP**；成板 VNA/EVM 后才填；与 F28/F29 / RF 铜绑定。 |
| **纸面为何关不掉** | 无成板数据不得写终值或冻 RF 铜。 |
| **依赖** | 首板 VNA/EVM；F28/F29 板级；Fei 确认两套 BOM 值（若需要）。 |
| **建议处理** | 首装维持 stub；按 [rf-pi-plan-a1-a2-2026-10-23.md](rf-pi-plan-a1-a2-2026-10-23.md) 收数后再改 BOM。 **Owner：** RF/实验室 → Fei。 **COND：** A1 或 A2 有可重复 VNA。 **CLOSE：** π 终值入 BOM + 申请 RF 铜 GO（另闸）。 |
| **推迟风险** | 长期 0 Ω 可能非最优，但不假 PASS；过早写死 π 导致反复改版。 |
| **证据** | 冻结表 §2.1；[rf-pi-plan-a1-a2-2026-10-23.md](rf-pi-plan-a1-a2-2026-10-23.md)；[f01-sim-software-estimate-2026-10-26.md](f01-sim-software-estimate-2026-10-26.md) |

---

## 2. 残余工程风险（非独立 F##，仍纸面关不掉）

### 2.1 PSINTFP 余量（约 16.7%）

| 字段 | 内容 |
|---|---|
| **ID / 短名** | **PSINTFP-MARGIN** — VCC_PSINTFP+DDR / TPS82085 |
| **现状** | 预算余量 ≈16.7%（≥10% 未改硬件）；**完整产品 HDL + PDM 后须复核**。 |
| **纸面为何关不掉** | 验证工程功耗 ≠ 产品满载。 |
| **依赖** | F07 PDM；产品 HDL。 |
| **建议处理** | PDM 后若负载 >约 2.7 A → 第二颗 82085 或更高额定；此前监视即可。 **Owner：** HDL/电源 → Fei。 **COND：** 有产品 report_power。 **CLOSE：** 角点余量仍 ≥10% 或已改硬件。 |
| **推迟风险** | 满载掉压/热关断；DDR/PS 不稳。 |
| **证据** | [power-margin-decouple-audit-2026-10-24.md](power-margin-decouple-audit-2026-10-24.md) §5 |

---

### 2.2 SSD 峰流首板复核

| 字段 | 内容 |
|---|---|
| **ID / 短名** | **SSD-PEAK** — 3V3_SSD / U0304 TPS62916 |
| **现状** | IC 已升 6 A（纸面余量约 47%）；**SSD 型号未锁**；峰流/电感直流偏压 **待首板**。固件宜限 NVMe 队列（9 V 档预算注记）。 |
| **纸面为何关不掉** | 实测峰与偏压只能台架。 |
| **依赖** | 首板测流/热；固件限流策略。 |
| **建议处理** | 首板上电测 3V3_SSD 峰与温升；确认 L/Cout 偏压；固件限队列。 **Owner：** 实验室 + 固件。 **COND：** 有峰流示波。 **CLOSE：** 实测 < 设计窗且热可接受。 |
| **推迟风险** | 掉盘、轨塌、电感饱和。 |
| **证据** | [power-margin-decouple-audit-2026-10-24.md](power-margin-decouple-audit-2026-10-24.md) §5 |

---

## 3. 铜 / 发板总闸（纸面永久推不动「GO」）

> 下列不是「再写一篇 MD 就能关」；必须外部回签 / 台架 / Fei 明示铜 GO。

### 3.1 入口大电流铜 — NO-GO

| 字段 | 内容 |
|---|---|
| **依赖** | F24 PAD + UIS PASS + Fei 明示 |
| **建议** | 走廊可预留；**禁止**最终铜冻结。Owner：Fei 放行前 PCB 不得宣称入口 GO。 |
| **推迟风险** | 浪涌路径过流烧毁或无法过安规/热插场景。 |

### 3.2 RF 最终铜（50 Ω / 匹配）— NO-GO

| 字段 | 内容 |
|---|---|
| **依赖** | F28/F29 板级 + F01 π 成板数据 + 叠层/DFM + Fei |
| **建议** | 器件精排允许；π 保持 0 Ω/DNP。 |
| **推迟风险** | 射频指标整板失败。 |

### 3.3 高速铜（LPDDR / JESD / SYSREF / GTH / USB3 / PCIe / SYNCIN）— NO-GO

| 字段 | 内容 |
|---|---|
| **依赖** | F25-SI S1–S6；F06 关闭或书面风险接受；F30 不替代铜 GO |
| **建议** | 仅走廊与长度预算；F06/F04 TP 可放。 |
| **推迟风险** | SI/建链失败；SYNCIN 共模问题被铜冻结锁死。 |

### 3.4 电源岛最终铜 freeze — NO-GO

| 字段 | 内容 |
|---|---|
| **依赖** | F25-PWR A–C 归档；F07 角点 |
| **建议** | 近旁去耦精排/扇出 CONDITIONAL 可做；freeze 不可。 |
| **推迟风险** | IR drop / 振荡 / 热。 |

### 3.5 Placement freeze / 发板 — NO-GO

| 字段 | 内容 |
|---|---|
| **依赖** | 信号铜仍约 0；F02/F03；多 finding；OUT 回签 |
| **建议** | 保持机械/功能布局 CONDITIONAL GO；不宣称可发板。 |
| **推迟风险** | 早发板导致结构性返工。 |

---

## 4. 建议优先级（人 / PCB / 外部）

| 序 | 动作 | Owner | 解锁 |
|---|---|---|---|
| 1 | PCB 布置 `TP0962–65`（靠 U0901）+ `TP0463`（靠 U0501） | PCB | F06/F04 → COND（布局） |
| 2 | 归档 J1201/J1202 官方 2D/STEP | Fei / 厂商 | F02/F03 → COND |
| 3 | F24 PowerPAK PAD 比对 + UIS 台架计划执行 | Fei / 实验室 | F24 → COND（仍不自动铜 GO） |
| 4 | 叠层/阻抗送厂求回签；并行壳体 STEP | Fei / 板厂 / 结构 | OUT、F25-SI S1 |
| 5 | Courtyard 人工核 ~25 | PCB + Fei | CY |
| 6 | 低速试布执行（避走廊） | PCB | LS |
| 7 | 产品 HDL → F07 PDM；并行 F25-PWR 补偿/Ceff | HDL / 电源 | F07、PSINTFP |
| 8 | 成板：F04/F05/F06 示波；F28/F29 VNA；SSD 峰流；F13 0% | 实验室 | 各 finding CLOSE |
| 9 | F14/F15 丝印+手册受控；F12 §3 证据 | PCB / Fei / 固件 | 文档与实现闭环 |

---

## 5. 修订

| 日期 | 内容 |
|---|---|
| 2026-10-25 | 初版：对照矩阵/开放总表/冻结表，列出纸面关不掉项 + 建议处理；供应 CLOSED；无铜 GO |
| 2026-10-26 | 索引：Fei 确认包 + F25 板厂回签材料清单（决策捕获；门禁不变） |

---

## 6. 指针

- 开放总表：[remaining-open-sweep-2026-10-24.md](remaining-open-sweep-2026-10-24.md)
- 矩阵：[evaluation-completion-matrix-2026-10-23.md](evaluation-completion-matrix-2026-10-23.md)
- 冻结表：[application-freeze-table-2026-10-23.md](application-freeze-table-2026-10-23.md)
- 电源审计：[power-margin-decouple-audit-2026-10-24.md](power-margin-decouple-audit-2026-10-24.md)
- Fei 确认包：[fei-confirmation-package-2026-10-26.md](fei-confirmation-package-2026-10-26.md)
- F25 板厂回签包（S1）：[f25-si-fab-stackup-impedance-signoff-pack-2026-10-26.md](f25-si-fab-stackup-impedance-signoff-pack-2026-10-26.md)

- **BytePipe SOM 参考（2026-10-25）**：见 `docs/refs/bytepipe-som/README-design-reference-2026-10-25.md`（ADRV9002+ZU；仅系统工程借鉴，勿抄 SSI/针脚到 ADRV9009）。


| 2026-10-26 | F02/F03 COND/BOT_PAPER；F24 PAD COND PASS（bot） |

> **2026-10-26 索引：** F01 仿真评估、F07 一页、F13 清单、F14/F15 丝印定稿（见确认包 §5a）。
