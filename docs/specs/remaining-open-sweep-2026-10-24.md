# 评估剩余开放项总表（2026-10-24 纸面扫）

> 对照 [evaluation-completion-matrix-2026-10-23.md](evaluation-completion-matrix-2026-10-23.md)。  
> **已冻（勿重开供应/勿伪关）：** F01；F12–F15；G071=`SUPERVISOR_THERMAL`；`JESD_4LANE_FREEZE`；供应门；F06 原理图 TP0962–65。  
> **铜：** 入口/RF/SYNCIN·高速/电源 freeze 仍 **NO-GO**。本表不假装台架 PASS。

> **纸面关不掉项处理：** [blocked-items-handling-2026-10-25.md](blocked-items-handling-2026-10-25.md)（2026-10-25）。

---

## 1. 仍开放 — 按能否纸面推进

### 1.1 纸面还可收紧（本轮已/可写清单；关闭仍要外部输入）

| ID | 主题 | 纸面能做什么 | 关闭还缺 |
|---|---|---|---|
| **F02/F03** | J1201/J1202 客户图 | 归档路径/核对表（已有+本轮勾选栏） | 官方 2D/STEP + 首件插合 |
| **F04** | PS_REF_CLK 边沿 | 探点表+原理图 **TP0463**（2026-10-25） | PCB 布 TP；球端波形或换料 |
| **F05** | 屏 40 MHz | 首板表已有 | 示波；F02 图 |
| **F06** | SYNCIN 共模 | 网名+原理图 TP0962–65 已齐 | **PCB 布 TP**；首板示波 |
| **F07** | PDM/XPE | 指针：须产品 HDL 后；链 4 GTH | 完整 HDL + PDM 跑数 |
| **F24** | 入口 TVS/FET | 文本/锁料/UIS 判据/状态快照 | **PAD 几何 + UIS 台架** |
| **F25-PWR** | 环路/Ceff/热 | 大纲+归档对照 | 补偿报告/曲线/首板 |
| **F28/F29** | RF 板级 | 器件 PASS；板级计划+输入清单 | PCB/GPPO 仿真+VNA |
| **CY** | courtyard ~25 | 人工核模板 | 人工逐条+豁免 |
| **HDL** | 产品 JESD 链 | **4 GTH 已冻**；指针 | ADI 全链移植+建链 |
| **OUT** | 板框/风道/叠层 | 82×96 等坐标已记 | 壳体 STEP；板厂阻抗回签 |
| **LS** | 低速试布 | CONDITIONAL GO 边界已记 | 执行试布（避关键走廊） |
| **PWR-MARGIN** | 电源余量+去耦×1.2 | **本轮已纸面整改**：U0304→TPS62916；p05/p09/p04/p07 ×1.2；见 [power-margin-decouple-audit-2026-10-24.md](power-margin-decouple-audit-2026-10-24.md) | 首板测流/热；PDM 复核 PSINTFP |

### 1.2 真阻塞 — 板级 / 铜 / 外部（纸面推不动关闭）

| ID | 阻塞类型 | 一句话 |
|---|---|---|
| **F02/F03** | 外部 CAD | 无官方客户图 → placement freeze / 量产释放 |
| **F04/F05/F06** | 台架 | 要示波；F06 另要 PCB 放 TP |
| **F07** | HDL+工具 | 验证工程 ≠ 产品 PDM |
| **F24** | PAD+台架+铜 | 入口大电流铜 NO-GO |
| **F25-PWR** | 工具+台架+铜 | 电源铜 freeze NO-GO |
| **F25-SI** | 叠层+铜 | LPDDR/JESD/USB3/PCIe：**BLOCKED** |
| **F28/F29** | 板级 RF+铜 | RF 最终铜 NO-GO |
| **CY** | 人工 PCB | 自动摊剩 ~25 |
| **OUT** | 结构/板厂 | STEP + 阻抗回签 |
| **高速/RF/入口铜** | 门禁 | 走廊可做；最终铜不可冻 |

### 1.3 已纸面关（本轮不重开）

F01，F08–F12，F13–F15（2026-10-25：原理图 F14/F15 警示文案已落地，丝印/手册仍跟踪 stub），F16–F23，F26–F27，F30，EOL/供应，HDL 的 **GTH 预算**维。

---

## 2. 建议优先级（人/PCB）

1. **PCB：** 布置 `TP0962–65` 靠 U0901 SYNCIN（F06）。  
2. **Fei/外部：** 归档 J1201/J1202 官方 2D/STEP（F02/F03）。  
3. **Fei/实验室：** F24 PowerPAK PAD 比对 + UIS 计划执行（仍不自动铜 GO）。  
4. **并行纸面：** courtyard 人工核；叠层送厂回签启动（OUT）。

---

## 3. 修订

| 日期 | 内容 |
|---|---|
| 2026-10-24 | 初版：全开放项分类扫 |
| 2026-10-25 | 纸面：F04 `TP0463`；F14/F15 原理图警示文案（契约已冻，仅落地） |
| 2026-10-25 | 索引：纸面关不掉详细处理 [blocked-items-handling-2026-10-25.md](blocked-items-handling-2026-10-25.md) |
| 2026-10-26 | 索引：Fei 确认包 + F25 板厂回签材料清单 |
| 2026-10-26 | 纸面：F01 仿真评估；F07 一页；F13 清单；F14/F15 丝印定稿 |

- **BytePipe SOM 参考（2026-10-25）**：见 `docs/refs/bytepipe-som/README-design-reference-2026-10-25.md`（ADRV9002+ZU；仅系统工程借鉴，勿抄 SSI/针脚到 ADRV9009）。

- **Fei 确认包（2026-10-26）**：[fei-confirmation-package-2026-10-26.md](fei-confirmation-package-2026-10-26.md)（t40u；尝试布线 ≠ 铜 GO）
- **F25 板厂叠层/阻抗回签包（S1）**：[f25-si-fab-stackup-impedance-signoff-pack-2026-10-26.md](f25-si-fab-stackup-impedance-signoff-pack-2026-10-26.md)

- **F01 仿真预估（2026-10-26）**：[f01-sim-software-estimate-2026-10-26.md](f01-sim-software-estimate-2026-10-26.md)（低成本 scikit-rf/已有 ADS；不伪关 π / RF 铜）
- **F07 状态一页（2026-10-26）**：[f07-pdm-xpe-pointer-2026-10-24.md](f07-pdm-xpe-pointer-2026-10-24.md)（WAITING_PRODUCT_HDL）
- **F13 固件检查清单（2026-10-26）**：[f13-firmware-impl-checklist-2026-10-26.md](f13-firmware-impl-checklist-2026-10-26.md)（无代码；指向已签契约）
- **F14/F15 丝印定稿（2026-10-26）**：[f14-silkscreen-manual-stub-2026-10-24.md](f14-silkscreen-manual-stub-2026-10-24.md)、[f15-cold-plug-assembly-note-2026-10-24.md](f15-cold-plug-assembly-note-2026-10-24.md)（待布局落层）
