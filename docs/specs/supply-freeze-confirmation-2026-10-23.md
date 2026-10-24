# 器件供应冻结确认（2026-10-23）

> **供应门：永久关闭（本项目阶段）**。本文件记录 Fei 书面决定；此后**不再**对任何现有或后续器件做供应/AVL/EOL/LCSC/库存/交期/买家评估或确认，也**不再**就供货能力向 Fei 追问。  
> 电气、封装几何、铜门禁、UIS/台架**不**因本文件自动放行。

---

## 1. 决策原文与日期

| 项 | 内容 |
|---|---|
| 日期 | **2026-10-23**（Asia/Shanghai） |
| 决策人 | Fei（zh-Hans） |
| 原表述 | 「器件供应方面可以全部按照已经确定供应商或足量确认，并继续推进」 |
| 澄清（同日） | 「后续器件是否有资源供应相关不用再进行评估确认」→ **供应门对本阶段永久关闭**；跳过剩余 LCSC/AVL/EOL/买家纸面工作 |

## 2. 范围（本文件关闭什么）

以下均视为 **供应维度已冻结 / 纸面关闭**，不得再挡推进：

1. **已选 / 已锁料器件**：BOM 与 `.pcba-workflow/sourcing-lock.csv` 中已确定 MPN / 客供 / 足量确认的全部器件。  
2. **EOL / NRND 本批装机**：含 `MT53D512M32D2DS-053 AUT:D`（D9WRW）与 `SGM3833BYTQ16G/TR` — 按「已定供应商或足量确认」继续；豁免路径见 [`eol-exemption-d9wrw-sgm3833-2026-10-23.md`](eol-exemption-d9wrw-sgm3833-2026-10-23.md)（本确认即视为本批书面同意，**不**要求再单独签字流程）。  
3. **F24 锁料供应侧**：`TVS1800DRVR`（D0101/D0102）、`SQJQ980EL-T1_GE3`（Q0110）、`SMAJ24CA`（D0113 KEEP）、`TVS2200DRVR`（D0112 VIN KEEP）。公开目录 C# 已记于 [`f24-sourcing-followup-2026-10-23.md`](f24-sourcing-followup-2026-10-23.md)（C2649846 / C3279487 / C148223 / C523793）；**不再**做库存/价梯/买家复核。  
4. **后续新选器件（本阶段）**：选型完成后**默认**按已定供应商或足量确认推进；**禁止**再开供应评估轮次。

**明确不做的动作（永久跳过）：** LCSC 实库存再刷、AVL 扩展、EOL 替代门禁纸面催签、买家交期表、把 `USER_REVIEW` 供应行改写成电气 PASS、向 Fei 询问「还有没有货」。

## 3. 本文件**不**关闭的项

| 项 | 原因 |
|---|---|
| F02/F03 官方 2D/STEP | 供应 ≠ 机械 CAD；placement freeze / 量产释放仍缺客户图 |
| F24 入口大电流铜 | 仍 **NO-GO**（PAD/UIS/脉冲未关） |
| F24 PowerPAK PAD 几何核对 | 封装几何证据，非供应 |
| F24 UIS / P1–P5 台架 | 无数据不得伪关 |
| RF / JESD / LPDDR / GTH / SYNCIN 最终铜 | 仍 **NO-GO** |
| F25-PWR / F25-SI | 环路·Ceff·热 / SI 证据；非供应 |
| courtyard 人工核 | 布局干涉，非供应 |
| datasheet PDF 归档（工程侧） | 可选工程卫生；**不挡**供应门（门已关） |

## 4. 与 sourcing-lock 状态字

- 供应门关闭 **≠** 把生命周期事实改成 Active，也 **≠** 把电气 finding 标 PASS。  
- `lifecycle=eol/nrnd` 可保留为事实字段；本批装机允许。  
- 行内若仍写 `status=USER_REVIEW` 仅因历史供应核库：本阶段**忽略其供应阻塞含义**；不得据此停工或再开买家任务。  
- **禁止**借本确认伪造 conncheck / 铜 / UIS 通过。

## 5. 关联

- 评估矩阵：[`evaluation-completion-matrix-2026-10-23.md`](evaluation-completion-matrix-2026-10-23.md)  
- 冻结表：[`application-freeze-table-2026-10-23.md`](application-freeze-table-2026-10-23.md)  
- F24 跟进：[`f24-sourcing-followup-2026-10-23.md`](f24-sourcing-followup-2026-10-23.md)（仅作历史快照 + 本冻结指针）
