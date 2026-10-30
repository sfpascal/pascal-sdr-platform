# BytePipe SOM 设计参考笔记（对照 Pascal SDR）

- **日期**：2026-10-25（Asia/Shanghai）
- **来源页**：https://www.nextgenrf.com/products/bytepipe-system-on-module/
- **同页别名**：https://www.nextgenrf.com/products/bytepipe-x9002-system-on-module/
- **用途**：纸面设计参考；**不**改变 Pascal 铜 GO / Supply CLOSED 状态；**不**把 ADRV9002 方案直接搬到 ADRV9009。

---

## 1. BytePipe SOM 是什么 vs Pascal

| 项 | BytePipe x9002 SOM | Pascal SDR（本仓） |
|---|---|---|
| 形态 | **SOM + 载板（HDK）** 两层：射频+基带在模块上，外设/供电/调试在载板 | **单板一体**：MPSoC + ADRV9009 + 电源/存储/调试同板 |
| 射频 | **ADRV9002**（Agile Transceiver） | **ADRV9009** |
| 数字口 | **SSI**（CMOS/LVDS 串流，SDK 大量 SSI delay/sweep） | **JESD204B**（冻结 **4-lane**，受 XAZU4EV 4×GTH 限制） |
| 带宽/频段 | 30 MHz–6 GHz；信道 **12.5 kHz–40 MHz**；强调窄带 LMR + 中等宽带 | 更宽信道类应用；首测带冻结见 F01（A1/A2 等） |
| MIMO | 2Tx / 2Rx / 2ORx；双独立 LO；片内 DPD（NB/WB） | ADRV9009 2×2 宽带宽 JESD 路径（勿套用 9002 DPD/窄带假设） |
| MPSoC | 宣传 **XCZU2CG–XCZU3EG**；量产型号例 **BP-2CG / BP-3CG**；Release 工件含 `xczu2cg-sbva484-1-e`、`xczu2eg-sbva484-1-e` | **XAZU4EV**（更大 PL/GTH 配额语境下的 4EV 族） |
| 封装线索 | SBVA484（小封装 SOM） | 按本仓冻结/封装文档 |
| 板上外设（SOM） | eMMC、DP83867 RGMII PHY、USB3320 ULPI、38.4 MHz VC-TCXO、PMIC、金阳极铝罩 | 本仓分层电源树 + LPDDR4 + SSD M.2 等（非 SOM 拆分） |
| 载板（HDK） | 4.25″×4.25″；12 V/24 W 桶插 → 5 V；USB3/Eth/DP/SATA/JTAG/PMOD/风扇/可选 LNA | 无对应「官方 HDK」；调试/电源/RF 前端自建 |

**一句话**：BytePipe 是「ADRV9002 + 小 ZU MPSoC」的 **SSI 窄/中带 SOM**；Pascal 是「ADRV9009 + XAZU4EV」的 **JESD 宽带宽单板**。可借系统工程手法，不可借数字接口与射频带宽假设。

---

## 2. 架构块摘要

```
                    ┌──────────────── BytePipe SOM ────────────────┐
   RF U.FL/SMPM ───►│ ADRV9002 (2T2R2ORX) ◄─SSI─► ZU2CG/3xG PL/PS │
   RF_CLK / MCS ───►│ PMIC ◄── VCC5V0@≤2.75A (J601)                │
                    │ eMMC / ETH PHY / USB PHY / VC-TCXO            │
                    └── J600 数字(120) ───┬─── J601 电源+RF控(40) ──┘
                                         ▼
                              HDK 载板：5V 调节、外设连接器、
                              风扇、SMA/LNA、PMOD、JTAG/UART
```

- **数字互连 J600**：主机侧配合 **JAE WR-120S-VHF30-N1**（文档）；4× PS-GTR、ETH 差分、USB2、大量 MIO、Bank65 PL IO、UART/I2C、JTAG、`PWR_GOOD` / `PS_DONE` / `PS_SRST_N`。
- **模拟/电源 J601**：主机侧 **JAE WR-40SB-VHF30-N1**；**多针 VCC5V0**、`RF_CLK_P/N`、`MCS_P/N`、ADRV AGPIO/AUXADC、`VCCIO`（主机供 MIO 参考电压）。
- **HDK 设计注记（原理图 PDF）**：电源与数字分接「减噪、减针、布线」；电源针约 **0.3 A/pin**；**VCC5V0: 5.0 V @ 2.75 A max**；AGPIO 标称 1.8 V。
- **堆叠高度**：SMPM 盲插适配器需约 **7 mm** 连接器高度档（原理图用户注：4 mm / 7 mm 两档 JAE 料号）。

---

## 3. 可安全借鉴（纸面 / 系统工程）

下列对 Pascal **概念层**有用，落地时仍须按 ADRV9009 UG / XAZU4EV / 本仓冻结表重算。

1. **电源与数字分连接器（或分区域）**  
   BytePipe 明确把功率轨与高速数字拆到 J601 / J600。Pascal 虽是单板，可在 **布局分区、地回流、滤波** 上坚持「入口大电流 / 射频模拟」与「JESD/GTH」物理隔离（已有 F15 冷插、入口铜 NO-GO 门禁，方向一致）。

2. **主机只供单一中间轨 + 模块内 PMIC**  
   SOM 吃 **5 V @ ≤2.75 A**，片上 PMIC 再分轨；`PWR_GOOD` 回主机。Pascal 已是多轨硬连 sequencer + G071 监督——可对照其「单一入口电流预算 + PG 握手」文档化方式，**不要**改成 MCU 逐轨 EN（G071_SCOPE 已锁 SUPERVISOR_THERMAL）。

3. **热：罩壳兼屏蔽 + 强制风冷警示**  
   金阳极铝罩 = RF 屏蔽 + 热界面；QSG 写明 **无足够散热勿运行**。对照 Pascal F13（冷关/热开 + PID）与散热路径文档，加强「屏蔽罩–TIM–散热器」一次性定义。

4. **时钟哲学：板载 TCXO 默认真源 + 外时钟/MCS 可切**  
   38.4 MHz VC-TCXO 默认；外 `RF_CLK` + `MCS` 做多片同步。Pascal 的 `PS_REF_CLK` / DEV_CLK / SYSREF（JESD）不同，但「默认真源 + 可外注 + 同步专用差分」的分层可借鉴到时钟树说明与探点（F04 `TP0463` 等）。

5. **调试口实践**  
   HDK：板载 Digilent JTAG-SMT3-NC **或** 标准 14-pin；UART0 走编程器；独立复位键。对照 Pascal F14（TC2050 专用标注、非标准 Cortex 警示）——强调 **专用调试连接器 + 清晰 UART 映射**，避免与电源/RF 混座。

6. **RF 连接冗余策略（仅作方法参考）**  
   U.FL 顶 + SMPM 底并联同一 via：方便线缆 vs 板对板。Pascal 不必抄并联结构（损耗/匹配要按 9009 前端重做），但「评估线缆口 vs 产品盲插口」的产品分层可参考。

7. **载板外设清单作 checklist**  
   USB2/3、千兆、DP、SATA、uSD、PMOD 电平移位、风扇 3-pin 键控、外 MCS/REF SMA——可当 Pascal 外设完备性核对表，非必须照搬。

---

## 4. 严禁照搬 / 易踩坑

1. **数字接口：SSI ≠ JESD204B**  
   ADRV9002 SDK 围绕 **SSI** 延迟扫描/校准；ADRV9009 是 **JESD 通道、SYSREF、ILA、lane 映射**。不得把 BytePipe 的 PL 引脚表、延迟参数或「无需 SYSREF」习惯搬到 Pascal。

2. **带宽与 DPD 定位**  
   BytePipe 主打 **≤40 MHz** + 窄带 DPD（LMR/P25 等）。Pascal/9009 宽带宽与本仓 F01 频段计划不同；DPD/前端增益预算不可按 9002 HDK 的 TQP3M9035 LNA 跳线方案照抄。

3. **连接器与引脚图**  
   J600/J601 的 JAE 120/40 针定义、GTR 外设复用、5 V 多针电流分配，**仅适用于 BytePipe SOM**。Pascal B2B/冷插（F15）与入口 FET/TVS（F24）必须用本仓封装与 UIS 评审，禁止套用 WR-120 / WR-40 针表。

4. **MPSoC / 封装**  
   SBVA484 上的 ZU2/ZU3 与 **XAZU4EV** 球图、GTH 数量、Bank 规划完全不同。Release 里 `zu2cg`/`zu2eg` bitstream **不能**当 Pascal 参考 bitstream。

5. **公开包没有 SOM 原理图**  
   下载包是 **HDK（载板）** Altium 工程 + Gerber/BOM + SOM STEP；**SOM 电源树、9002 去耦、层叠细节未公开**。去耦/电源排序只能回 ADI ADRV9009 UG + 本仓审计（如 `power-margin-decouple-audit-2026-10-24.md`），不能假装已从 BytePipe「抄到」SOM 内部分压。

---

## 5. 本目录文件指针

| 路径 | 说明 |
|---|---|
| `NextGen-RF-Bytepipe-x9002-Brochure.pdf` | SOM 产品简报（块图：ADRV9002 + XCZU2CG–XCZU3EG + PMIC；J600/J601） |
| `NextGen-RF-BytePipe-HDK-Brochure.pdf` | HDK 简报（外设、4.25″、套件内容） |
| `BytePipe-SOM-Hardware-Block-Diagram.jpg` | 官网硬件块图大图 |
| `BytePipe_x9002_HDK_Design_Files.zip` | 原始 HDK 设计包 |
| `hdk-design-files/Schematics/` | Altium：`1-Notes`…`7-JTAG & Power`；`BytePipe_x9002_HDK_Schematic_Rev2_Release.PDF`；`*.PcbDoc` |
| `hdk-design-files/PCB/` | Gerber、ODB、Drill、PickPlace、`BOM/BytePipe_x9002_HDK_Release_Rev2.xlsx`、装配/加工 zip |
| `BytePipe_SOM_R3_Reduced4Models.zip` / `som-3d-models/*.step` | SOM 简化 STEP（结构包络） |
| `github-sdk/bytepipe_sdk/` | 浅克隆（已去 `.git`）：硬件针表见 `docs/hardware/BytePipe_x900x/BytePipe_x900x.md`；HDK 见 `docs/hardware/hdk/hdk.md`；QSG 见 `docs/hdk_qsg/` |
| `_extracted-text/` | `pdftotext` 抽出的 brochure / HDK schematic 文本，便于全文搜索 |
| 上游 Release | https://github.com/NextGenRF-Design-Inc/bytepipe_sdk/releases （如 `v01.23.25b` 的 sdcard/artifacts；未默认下载大固件包） |

### HDK 包顶层结构（两级）

```
hdk-design-files/
  Schematics/     SchDoc×7, PrjPcb, schematic PDF, PcbDoc, OutJob, Project Outputs/
  PCB/            BOM/, Gerber/, NC Drill/, ODB/, PCB Print/, Pick Place/,
                  Assembly_*.zip, Fabrication_*.zip, DrillDrawing PDF, Status Report
```

---

## 6. 对 Pascal 仍缺 / 下一步建议

| 缺口 | 建议 |
|---|---|
| SOM 内部原理图/去耦/PMIC 料号未公开 | 继续以 **ADI ADRV9009 eval + UG** 与本仓 `power-margin-decouple-audit` 为准；BytePipe 只作文案级「入口 5 V + PG」参考 |
| 9002 SSI 时序与 9009 JESD 无关 | 保持本仓 JESD 4-lane 冻结；探针/走廊按 F06/高速 NO-GO |
| STEP 仅为 SOM 外形 | 结构包络可对比；Pascal 板框/连接器仍靠自有 2D/STEP（开放项 F02/F03） |
| HDK BOM 是载板料 | 可扫 `PCB/BOM/*.xlsx` 看连接器/LNA/调节器选型思路；**不**自动进 Pascal BOM |
| 固件 zip 未拉 | 若需对照驱动架构，再下 Release 的 `*_artifacts.zip` / `*_sdcard.zip`（按 2CG/3CG） |

**建议处理优先级（纸面）**  
1）把「数字/功率分区 + PWR_GOOD 语义」写进电源说明对照表（不改铜）；  
2）热路径对照 F13；  
3）时钟：外注/同步差分与 JESD SYSREF **分栏**写清差异；  
4）需要结构包络时打开 `som-3d-models/*.step`，勿当 PCB 源。

---

## 7. 下载失败项

本次全部列出的主链接均成功：SOM/HDK brochure PDF、HDK Design Files ZIP、SOM STEP ZIP、块图 JPG、`bytepipe_sdk` 浅克隆。  
**未默认下载**：GitHub Release 内大型 `*_artifacts.zip` / `*_artifacts` sdcard（可按需另下）。  
**不存在于公开页**：BytePipe **SOM 本体** Altium/原理图（仅 HDK）。

---

*整理自 NextGen RF 公开页与 bytepipe_sdk；版权归原作者。参考设计按原厂免责声明 “AS IS”。*

> **本地 SDK**：`github-sdk/sdk-slim/` 为精简包（硬件针表 md + HDK 图，不含完整 `src/` / RadioCarbon）。完整树见上游 https://github.com/NextGenRF-Design-Inc/bytepipe_sdk 。针表快捷副本：`github-sdk/BytePipe_x900x.md`、`github-sdk/hdk.md`。
