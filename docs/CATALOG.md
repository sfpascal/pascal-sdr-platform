# Pascal SDR 产品设计文档目录

梳理日期：2026-10-10（初版 2026-09-24）。范围：仓库内**已沉淀**的产品/硬件设计文档（规格、选型、评审、DFM、手册、参考导入、SI、技能门禁）。不含 `firmware/no-OS` 上游源码树。KiCad 工程 `hardware/kicad/pascal-sdr-min/` 已由 `hardware/kicad/tools/gen_frame.py` 生成（18 个页脚本 `tools/pages/p*.py`，总图 + 6 模块 + 18 页共 25 个 `.kicad_sch`；校验 `conncheck.py` / `selftest.py` / KiCad ERC），本目录只索引其文档，不展开工程文件。

**怎么用：** 先读 §0 权威顺序，再按主题进 §2。`docs/sessions/` 是会话痕迹，**不能覆盖** `docs/specs/` 已决表。

---

## 0. 权威顺序（冲突时以上层为准）


| 级   | 文档                                                                                                                                                                        | 角色                                                     |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------ |
| 1   | `[specs/handheld-terminal-min-system.md](specs/handheld-terminal-min-system.md)` **§13 已决表**                                                                              | 产品形态与已锁决策（VIN、双 Type-C、器件、接口）                          |
| 2   | `[specs/power-architecture-2026-09-22.md](specs/power-architecture-2026-09-22.md)`                                                                                        | 电源树、PD、保护 ×2、ADS7953 通道                                |
| 2   | `[specs/stackup-impedance-10l-2026-09-22.md](specs/stackup-impedance-10l-2026-09-22.md)` + `[specs/jlcpcb-fab-reply-2026-09-23.md](specs/jlcpcb-fab-reply-2026-09-23.md)` | 10 层叠层 / 阻抗 / 板厂已确认工艺                                  |
| 3   | `[specs/schematic-audit-2026-10-12.md](specs/schematic-audit-2026-10-12.md)` + `[specs/pcb-start-readiness-2026-10-12.md](specs/pcb-start-readiness-2026-10-12.md)` + `[specs/schematic-hierarchy-2026-10-09.md](specs/schematic-hierarchy-2026-10-09.md)` | F27 已修，F30 待综合报告，F28/F29 仿真失败并阻断射频冻结；A/B `CONDITIONAL GO`，C/D 及发板 `NO-GO` |
| 3   | `[specs/bom-audit-2026-09-23.md](specs/bom-audit-2026-09-23.md)` + `[specs/current-bom-min-system-map.md](specs/current-bom-min-system-map.md)`                           | 已锁 MPN、库存抽料、缺口                                         |
| 4   | `[specs/minimum-system-hardware-framework.md](specs/minimum-system-hardware-framework.md)`                                                                                | 早期最小系统框架；手持形态下**部分被取代**（桶座/SMA/网口/电源链），拓扑与 9009 七子轨仍引用 |
| 5   | `docs/sessions/`                                                                                                                                                          | 决策过程；结论须已回写 specs 才算冻结                                 |


Agent 画板入口：`[.cursor/skills/pascal-sdr-pcb/SKILL.md](../.cursor/skills/pascal-sdr-pcb/SKILL.md)` + `[sdr-gates.md](../.cursor/skills/pascal-sdr-pcb/sdr-gates.md)`。

---



## 1. 目录树（文档区）

```
docs/
├── CATALOG.md                 ← 本页
├── README.md
├── specs/                     ← 产品规格与选型（权威）
├── datasheet/                 ← 原厂手册（LFS）
├── environment/               ← 本机工具链 / TES
├── manuals/                   ← 生产/工艺原文（对外手册尚未写）
├── sessions/                  ← 会话归档
hardware/
├── README.md
├── si/                        ← LPDDR4 角点脚本与 SI 说明
├── kicad/                     ← 产品原理图：pascal-sdr-min/（脚本生成）、lib/、tools/
├── fabrication/               ← 发板包（空）
└── imports/                   ← 评估板 / 开源对照（勿当本板原理图）
firmware/README.md, NO-OS.md
enclosure/README.md
.cursor/skills/                ← 画板/审板技能
.cursor/rules/                 ← 仓库规则（session-archive、repo-layout）
```

---



## 2. 规格 `docs/specs/`（按主题）

图：`[assets/](specs/assets/)`（叠孔剖面、阻抗截图、Micron FBGA 丝印）。库存原表：`[current_bom.xlsx](specs/current_bom.xlsx)`。

### 2.1 产品定义与评审


| 文档                                                                                 | 状态        | 一句话                                          |
| ---------------------------------------------------------------------------------- | --------- | -------------------------------------------- |
| [handheld-terminal-min-system.md](specs/handheld-terminal-min-system.md)           | **活规格（总规格）**   | 手持终端：资源、接口、布局岛、§11 待选、**§13 已决**；10-10 按原理图定稿同步修订为 v1 |
| [board-outline-floorplan-2026-10-10.md](specs/board-outline-floorplan-2026-10-10.md) | **板框（现行）** | 10-11 缩板 82 × 96 mm（~~100 × 98~~、~~86 × 93~~）：FX23L ×2 / M.2 横放 / TF 在背面，阻容优先背面；固定件坐标、HDI 规则、DRC 0 错误 |
| [pcb-layout-handbook-2026-10-11.md](specs/pcb-layout-handbook-2026-10-11.md) | **画 PCB 入口** | skill 与冻结约束收成一份：叠层、netclass、LPDDR4 / JESD / 射频、铺铜、一博取舍 |
| [pcb-start-readiness-2026-10-12.md](specs/pcb-start-readiness-2026-10-12.md) | **开工准入（现行）** | A 机械细排/B BGA 电源地扇出有条件可做；C 普通低速/D 关键布线均 NO-GO |
| [pcb-remediation-plan-2026-10-12.md](specs/pcb-remediation-plan-2026-10-12.md) | **整改方案（现行）** | F27–F30、电气门禁、PCB 器件归位/BGA 扇出/netclass、机械、叠层、ERC/DRC、采购的分批验收定义 |
| [rf-frontend-simulation-2026-10-12.md](specs/rf-frontend-simulation-2026-10-12.md) | **F28/F29 仿真（现行）** | 旧 43 nH 失败；`TCCH-80+` + `TCM1-83X+` + Murata 100 pF 复数组件模型 PASS，PCB/GPPO 和成板签核未关 |
| [rf-component-reassessment-2026-10-14.md](specs/rf-component-reassessment-2026-10-14.md) | **全部 RF 组件复核（现行）** | TX/GNSS 冻结 `TCCH-80+`、ORX 首板全装、自动切换否决；GU1604 排布、锁料和剩余物理门禁 |
| [interface-margin-simulation-2026-10-12.md](specs/interface-margin-simulation-2026-10-12.md) | **F05/F06 仿真（现行）** | 显示共轨 LVCMOS18 DC 裕量通过；ADRV9009 SYNCIN 内部 100 Ω，LVDS 典型通过但独立最坏低脚仍 −52 mV |
| [simulation-results-archive-2026-10-12.md](specs/simulation-results-archive-2026-10-12.md) | **仿真回溯总表（现行）** | F28/F29/F05/F06 输入、命令、数值、门禁、`D:\sim\runs` 产物与未做项；供日后对照 |
| [compact-parts-eval-2026-10-10.md](specs/compact-parts-eval-2026-10-10.md) | 评估 + 落地（10-10） | 电感 / 磁珠 / 钽 / XO / 巴伦 / LDO 等大件按功率与功能条件取最小封装，A / B / 保持三档；已落地 A 档全部 + C0290（约省 250 mm²） |
| [system-doc-audit-2026-10-10.md](specs/system-doc-audit-2026-10-10.md)             | 审计（10-10） | 三份系统文档 + 索引对照原理图脚本，约 180 处过时 / 不一致 / 技术错误清单 |
| [schematic-hierarchy-2026-10-09.md](specs/schematic-hierarchy-2026-10-09.md)       | **现行**   | 总图 → M1–M6 → 18 张页图；跨页总线、命名规则、生成 / 自检工具 |
| [schematic-audit-2026-10-12.md](specs/schematic-audit-2026-10-12.md)               | **审计（现行）** | 2026-10-12 原理图复审：7 类 46 项；F27 已修，F28/F29 仍阻断射频冻结 |
| [schematic-readiness-2026-10-09.md](specs/schematic-readiness-2026-10-09.md)       | **就绪度（历史开画记录）** | 01–14 页已画完；现行电气结论见 `schematic-audit-2026-10-12`（F28/F29 阻断射频冻结）；板框 82 × 96 |
| [minimum-system-hardware-framework.md](specs/minimum-system-hardware-framework.md) | 基线 / 部分取代 | 最小板上电+JESD 框架、原理图分页草案、9009 七子轨               |
| [xazu4ev-min-system-feasibility.md](specs/xazu4ev-min-system-feasibility.md)       | 冻结；10-10 勘误：GTH 收发各 4 lane | `XAZU4EV-1SFVC784Q` + 4 GTH + 1×D9WRW + 10 层 |
| [adrv9009-full-duplex-200mhz-mpsoc.md](specs/adrv9009-full-duplex-200mhz-mpsoc.md) | 冻结        | 200 MHz 双工对 GTH/MPSoC 的约束                    |
| [design-review-2026-09-22.md](specs/design-review-2026-09-22.md)                   | 评审记录      | A/B/C 级问题；后续电源/NOR 已在别页闭合                    |
| [schematic-readiness-2026-09-24.md](specs/schematic-readiness-2026-09-24.md)       | 历史   | 器件分档；当时全面开画 BLOCKED（已被 10-01 / 10-08 / 10-09 版取代） |
| [power-budget-2026-09-25.md](specs/power-budget-2026-09-25.md)                     | **电流预算** | 各轨最坏电流 + 效率 → SW1–4 占用、核电分配（10-01 改 MPM3860 + TPS82085 ×7）、NCV59748 ×6、预轨 2.1/3.6 V、M.2 独立 3.3 V、PS_MGTRAVTT 1.8 V 更正、三档功率 |
| [schematic-readiness-2026-10-08.md](specs/schematic-readiness-2026-10-08.md) | 历史（10-09 被取代） | 取代 10-01 版：逐项回手册；D1–D3 跨电压域缺陷 + 5 个定义缺口；每页判定。第二轮 D2 / D3 / §3.1 闭合 |
| [io-interface-audit-2026-10-08.md](specs/io-interface-audit-2026-10-08.md) | **审计** | 全芯片 I/O 逐信号复查：P1–P3 阻塞缺陷、14 项接法缺陷与改法、未用脚默认处理、首板实测项 |
| [schematic-readiness-2026-10-01.md](specs/schematic-readiness-2026-10-01.md) | 历史 | 取代 09-24 版：P0（引脚规划、上电时序；LP87524 OTP 已闭合）+ 小器件 / 连接器缺口 + 每页就绪度 |
| [kicad-library-readiness-2026-10-01.md](specs/kicad-library-readiness-2026-10-01.md) | **库就绪度** | 符号 / 封装逐颗核对：现成 14、缺符号 13、须改 10、全自建 11；TPS65400 / AD9545 / TPD2S300 默认封装与手册冲突。**§8：项目库 `pascal` 已脚本生成**（25 符号 / 16 封装，kicad-cli + ERC 冒烟通过）；ADRV9009 焊盘按评估板 Ø0.3556；PS_REF_CLK 改 `VCC1-H3D-33M3333000`；只剩 Type-C 座 / SSMP 封装须向厂家要 |
| [mpsoc-core-power-2026-10-01.md](specs/mpsoc-core-power-2026-10-01.md) | **核电改定** | 撤 `LP87524-Q1`（无 0.85 V OTP 变体）；`MPM3860GQW-Z` + `TPS82085` ×3，同 TE0820 |
| [amoled-power-sgm3833-2026-09-25.md](specs/amoled-power-sgm3833-2026-09-25.md) | **屏电源**   | `SGM3833` ELVDD/ELVSS（SWIRE）：QT18 参考电路转录 + 本板改法（3.3 V 输入、IOVCC 1.8 V）；B 版（NRND 锁货）；屏接口改 QSPI、33P FPC 直连 |
| [design-review-2026-09-25.md](specs/design-review-2026-09-25.md)                   | **复盘**     | 文档漂移 A/B 类 + 电气边界 C1–C8（GTH 40-bit、XOA 幅度、OCXO LDO 热、TPS62916 15 V→1.3 V）+ 原理图前 10 步 |
| [si-free-tools-2026-09-24.md](specs/si-free-tools-2026-09-24.md)                   | 工具对照      | 免费 SI：PyBERT/Qucs/FEMM/Saturn/Sonnet Lite    |




### 2.2 电源、监测、BOM


| 文档                                                                         | 状态   | 一句话                                   |
| -------------------------------------------------------------------------- | ---- | ------------------------------------- |
| [power-architecture-2026-09-22.md](specs/power-architecture-2026-09-22.md) | 定案稿  | 9–15 V PD、双口保护 ×2、两级三域、**ADS7953 ×1** |
| [rf-clk-buck-vcxo-2026-09-24.md](specs/rf-clk-buck-vcxo-2026-09-24.md) | 已锁 | 现行 `TPS62913` ×3（`2V1_PRE` / `3V6_PRE` / `3V3_SSD`）+ `TPS62916`；5V_RF / 5V_CLK 已废弃；VCXO 10-06 改 `CVHD-950X-122.880` |
| [mpsoc-te0820-tps82085-2026-09-24.md](specs/mpsoc-te0820-tps82085-2026-09-24.md) | 已锁 | MPSoC 点负载 `TPS82085SILR` ×5（含 MGTAVCC） |
| [usb-ulpi-ss-protect-2026-09-24.md](specs/usb-ulpi-ss-protect-2026-09-24.md) | 已锁 | `USB3320C` 评估 + C1 SS 保护栈 |
| [rtc-rv3028-2026-09-24.md](specs/rtc-rv3028-2026-09-24.md) | 已锁 | `RV-3028-C7` + `ML414H IV01E` |
| [pwr-stm6601-tps25947-2026-09-24.md](specs/pwr-stm6601-tps25947-2026-09-24.md) | 已锁 | `STM6601CM2D` + `TPS259474L` + `TPS70933` |
| [gtr-refclk-9fgv0241-2026-09-24.md](specs/gtr-refclk-9fgv0241-2026-09-24.md) | 已锁 | USB3+PCIe 共 100 MHz，`9FGV0241AKILFT` |
| [tps65400-mpsoc-feasibility-2026-09-24.md](specs/tps65400-mpsoc-feasibility-2026-09-24.md) | 可行 | `TPS65400Q` 只做数字第一级（核电 10-01 改 MPM3860 + TPS82085） |
| [rf-balun-tcm1-83x-2026-09-24.md](specs/rf-balun-tcm1-83x-2026-09-24.md) | 已锁 | 全频谱 `TCM1-83X+` ×6 焊盘 |
| [port-tvs-2026-09-24.md](specs/port-tvs-2026-09-24.md) | 已锁 | Type-C 口级：`TVS2200` + `TPD2S300` + `TPD2E2U06` |
| [typec-foxconn-ut12113-2026-09-24.md](specs/typec-foxconn-ut12113-2026-09-24.md) | 已锁 | Type-C 座 `UT12113-1240H-7H` ×2（有客户图）；10-05 封装已建并确认（§6） |
| [ocxo-rom1490x-2026-09-24.md](specs/ocxo-rom1490x-2026-09-24.md) | 电气已锁 | `ROM1490X` @ 38.88 / 3.3 V CMOS / 6.5 mm；厂码询 Rakon |
| [vcxo-taitien-vtem-2026-10-06.md](specs/vcxo-taitien-vtem-2026-10-06.md) | 作废 | ~~Taitien `VTEMALJANF-122.880000`（10-06 上午锁）~~，当日下午改 `CVHD-950X-122.880`；`VTEMDLJANF` 第 5 位查不到 |
| [vcxo-crystek-cdi-2026-10-06.md](specs/vcxo-crystek-cdi-2026-10-06.md) | 已锁 | CDI 页面无 Crystek；**10-06 改锁 Crystek `CVHD-950X-122.880`**（相噪达标、Digi-Key 现货，库已改）；备选 `VLEUWLJTNF-122.880000` / `CVPD-922X-122.880` |
| [boot-mode-bank503-2026-10-06.md](specs/boot-mode-bank503-2026-10-06.md) | 已锁（10-08 改） | ~~拨码 `CVS-04TB`~~ 10-08 取消，`PS_MODE` 由 4.7 kΩ 电阻默认 QSPI32 + 监管 MCU 覆盖；JTAG / QSPI32 / SD1-LS（需电平转换器）/ USB0；bank 503 = 1.8 V |
| [unlocked-items-audit-2026-10-07.md](specs/unlocked-items-audit-2026-10-07.md) | 审计 | 全板未锁定项总表（设计输入 / 小器件 / 连接器 / 订货 / 用户决策）；10-07 第二轮：小器件、连接器、上电时序已闭合；`PS_POR_B` 监控器 10-08 锁 `TPS3808G01DBVR` |
| [small-parts-lock-2026-10-07.md](specs/small-parts-lock-2026-10-07.md) | 已锁 | 全部小器件：01 页比较器 / 分流放大器取消（`TPS259474L` OVLO / UVLO / ILM）；LDO `TPS72012` / `LP5907-3.0` / `TPS70930`；电感（`TPS65400` 改 400 kHz）；电平转换 / MOSFET；晶体 / 有源晶振；9009 铁氧体；GNSS 馈电 `TPS2552-1`；ESD |
| [pcb-readiness-audit-2026-10-08.md](specs/pcb-readiness-audit-2026-10-08.md) | BLOCKED（部分过时） | PCB 布线就绪度审计：~~原理图 14 页全空~~（10-09 起 18 张页图已脚本生成，见 `schematic-readiness-2026-10-09`）、无 `.kicad_pcb`、壳体射频口与板框未定；符号缺口约 8 个；`sdr-gates` 逐项 |
| [footprint-audit-2026-10-08.md](specs/footprint-audit-2026-10-08.md) | 审计 | 全部 82 个器件封装 / 焊盘对照原厂手册：4 FAIL + 手册有推荐焊盘的 MINOR 全部改为 `pascal:` 自建封装（21 个新封装）；Molex `105314` 图纸未得 |
| [supervisor-mcu-2026-10-08.md](specs/supervisor-mcu-2026-10-08.md) | 已锁 | 监管 MCU `STM32G071EBY6TR`（WLCSP-25）+ `TPS70918DBVR` 1.8 V 常电；引脚分配；救砖与 PD 预判 |
| [external-mcu-eval-2026-10-08.md](specs/external-mcu-eval-2026-10-08.md) | 已改：加 MCU | 原建议不加 MCU；`PS_POR_B` 单路监控器；FSBL 读 PD 合约判档；SSD / OCXO 改 GPIO 门控 |
| [tps25730-strap-eval-2026-10-07.md](specs/tps25730-strap-eval-2026-10-07.md) | 已核 | `TPS25730D` 9–15 V 范围择优（共同最高功率）；strap 1/5/3/1；VIN + `CAP_MIS` 定档；兼容 `TPS25730A` |
| [connectors-fpc-b2b-fan-2026-10-07.md](specs/connectors-fpc-b2b-fan-2026-10-07.md) | 已锁 | 屏 33P 立式顶插 JST `33FXZT-SM1-GAN-TF`（10-11 起，原 `FH26W` 卧式作废，焊盘按目录参考图）；扩展 B2B 改 Hirose FX23L 浮动（`FX23L-60S-0.5SV` / `-60P-0.5SV12` ×2，宽边左右各一共 120 芯，12 mm；`pascal` 封装已建）；风扇 4 个 Ø1 mm 测试点 |
| [power-sequence-2026-10-07.md](specs/power-sequence-2026-10-07.md) | 已定 | 整板上电 / 掉电 EN-PG 链（DS925 / LPDDR4 / ADRV9009），不依赖 PMBus；PG 统一上拉 `PG_PU` 3.0 V；`PS_POR_B` 监控器已锁 `TPS3808G01DBVR` |
| [power-tree-and-sequence-2026-10-08.html](specs/power-tree-and-sequence-2026-10-08.html) | **现行（HTML）** | 电源树 + 芯片详表 + 精度对照 + 上电时序 + EN / PG 链 + 掉电 + PD 档位；10-10 按最新手册更新 |
| [clock-tree-2026-10-10.html](specs/clock-tree-2026-10-10.html) | **现行（HTML）** | 时钟信号树：4 个时钟域、频率规划（DEV_CLK 245.76 MHz、GTH 收发各 4 lane）、信号详表、精度链、起钟顺序、布局约束 |
| [mpsoc-decoupling-2026-10-10.md](specs/mpsoc-decoupling-2026-10-10.md) | 核实 | MPSoC 各轨去耦按 AR39033 / UG583 满载表对照原理图，全部满足；布局距离约束；PDM 复算待完整 HDL + PCB |
| [mpsoc-pdn-layout-2026-10-10.md](specs/mpsoc-pdn-layout-2026-10-10.md) | **已落 PCB** | U0501 改 270°；叠层分工（L6 电源分割 VCCINT / 1.1V）；BGA 背面去耦逐球放置；VCCINT 压降 ≈ 10 mV @3 A，已做远端采样（`VCCINT_SNS`） |
| [ncv59744-eval-2026-10-08.md](specs/ncv59744-eval-2026-10-08.md) | 已定 | 库存 `NCV59744` 替换 `NCV59748` ×6（10-10 减到 4）；3.3 V 三路 VBIAS 改 5V_DIG |
| [adrv9009-supply-noise-2026-10-10.md](specs/adrv9009-supply-noise-2026-10-10.md) | **已定（方案 A）** | 9009 模拟 1.3 V 加 `ADP1763` 后级、1.8 V 改 `ADM7154`、合成器 / VCO 各脚独立 0 Ω、`VDD_INTERFACE` 磁珠分出；时序与热 |
| [surge-protection-review-2026-10-08.md](specs/surge-protection-review-2026-10-08.md) | PASS（方案级） | 入口浪涌 / 瞬态 / 反接 / 出壳 ESD 审查；待按网表复查 |
| [vin-protection-stock-eval-2026-10-08.md](specs/vin-protection-stock-eval-2026-10-08.md) | 已定 A | Nano-Fit 口 `LTC4368-2` + `LM74700` + `SQJQ900E` + `WSL2726`（替换 `V15P8HM3`）；`SH8K26` 不可用 |
| [ps-mio-plan-2026-10-07.md](specs/ps-mio-plan-2026-10-07.md) | Vivado 验证 | MIO 逐脚（QSPI / SD1 / USB0 / UART / I²C / 按键 / 掉电握手 / PERST#）+ bank 503 按键（拨码 10-08 取消，改电阻默认 + MCU）+ GTR lane |
| [ddr-tf-headroom-2026-10-07.md](specs/ddr-tf-headroom-2026-10-07.md) | 结论 | LPDDR4 上限 2400（DS925，PCB 按 2400 设计，首板 2133）；TF（UHS-I SDR104）够用于启动 / 系统 / 窄带录制，宽带走 NVMe |
| [m2-socket-2026-10-07.md](specs/m2-socket-2026-10-07.md) | 已锁 | M.2 2230 M-key 座：主选 TE `1-2199230-5`（C590854，4.2 mm，模组底面 2.48 mm），二供 Foxconn `AS0BC21-S40BM-7H`；双面 SSD 可用、两家共用封装、模组下不放元件；螺柱中心 (0, +28.25)（M.2 规范），焊盘预留 Würth `9774025243R`；SSD 定 Kingston NV3 2230 `SNV3SM3/*` |
| [passive-cap-policy-2026-10-07.md](specs/passive-cap-policy-2026-10-07.md) | 规则 | 阻容最小 0402（原 0201 位全改）；主电源 1210 MLCC 组（三颗 Murata 料号）、不用电解；库存 POSCAP 分配：VCCINT `6TPE220MI`、PSINTFP `4TPB68M`、5V_DIG `10TPB220ML`；未锁器件复核；VCU 维持独立供电 |
| [pl-build-power-2026-10-07.md](specs/pl-build-power-2026-10-07.md) | Vivado 验证 | PS8 + 全部 PL 引脚 + GEM3 RGMII + GTH ×4 布线通过（DRC 0、时序满足）；`report_power` 4.15 / 4.78 W，PSINTFP 1.97 A → `TPS82085` #5 锁定；VCU / MGTAVTT / PSPLL 预算上调 |
| [pl-bank-plan-2026-10-07.md](specs/pl-bank-plan-2026-10-07.md) | 锁定 | HD bank 3.3 V / HP 1.8 V；PL 各 bank 归属（65 = 9009/AD9528，64 = 屏/IMU，66 → J1301、45 + 46 + PS-GTR Lane3 → J1302，两座均 `FX23L-60S-0.5SV`，44 = 板载 3.3 V） |
| [sd-levelshift-gbe-2026-10-06.md](specs/sd-levelshift-gbe-2026-10-06.md) | 已锁 | TF 电平转换 **`NXS0506GU`** + VCCB 选择器 `TPS2116DRLR` + 卡电源开关 `TPS22918DBVR`（后两颗推荐）；MIO39 = sel（1 = 1.8 V）、MIO43 = bus_pow；扩展板网口 **EMIO + PL RGMII**，回收 14 根 MIO |
| [enclosure-rf-ports-eval-2026-09-24.md](specs/enclosure-rf-ports-eval-2026-09-24.md) | 评法 | 壳体 8 口草图如何过布局门 |
| [rf-connector-jlink-ssmp-2026-09-25.md](specs/rf-connector-jlink-ssmp-2026-09-25.md) | 被取代 | 板端 `JL-SSMP-JHD02B` ×8（10-05 降为第二货源）；否决 SMP |
| [rf-connector-gppo-jhd-eval-2026-10-05.md](specs/rf-connector-gppo-jhd-eval-2026-10-05.md) | 已锁 | Gwave GPPO-JHD10/12/20R 三选一：**锁 JHD12 ×8**（= JHD02B 外形，JHD02B 作第二货源）；封装已建；三款与 JHD02B 都要板边开槽 |
| [rf-edge-sma-square-layout-2026-09-25.md](specs/rf-edge-sma-square-layout-2026-09-25.md) | 关闭 | 直拧 SMA（`2.4-KHD46S` / `2.92-KHD46S`）与近正方形板框评估（已否，改板边座） |
| [rf-ssmp-edge-assignment-2026-09-25.md](specs/rf-ssmp-edge-assignment-2026-09-25.md) | 已锁 | 8 口（10-05 起为 GPPO-JHD12）；射频短边 7 口 + 人机边铷钟；近正方形 |
| [current-bom-min-system-map.md](specs/current-bom-min-system-map.md)       | 活    | 库存采用/实验室/禁用/外购                        |
| [bom-audit-2026-09-23.md](specs/bom-audit-2026-09-23.md)                   | 活    | 已锁 MPN、缺口、风险、处置顺序                     |
| [adrv9009-silk-verify.md](specs/adrv9009-silk-verify.md)                   | ✅ 闭合 | 库存 **ADRV9009BBCZ**                   |




### 2.3 器件选型专题


| 文档                                                                                 | 状态    | 一句话                                  |
| ---------------------------------------------------------------------------------- | ----- | ------------------------------------ |
| [mpsoc-memory-selection-2026-09-16.md](specs/mpsoc-memory-selection-2026-09-16.md) | 历史+对照 | XA 封装与内存 BOM 演进                      |
| [xazu3eg-vs-xazu4ev-sfvc784.md](specs/xazu3eg-vs-xazu4ev-sfvc784.md)               | 冻结    | 同封装引脚差；LPDDR4 不能 ×64                 |
| [qspi-nor-selection-2026-09-23.md](specs/qspi-nor-selection-2026-09-23.md)         | ✅     | `RW320` = `MT25QU01GBBB8E12-0AUT` ×2 = 256 MB |
| [sensor-selection-2026-09-23.md](specs/sensor-selection-2026-09-23.md)             | ✅     | `SHT40-AD1F-R2` + `TMP1075DSGR` ×3   |
| [imu-selection-2026-09-23.md](specs/imu-selection-2026-09-23.md)                   | ✅     | `ISM330DHCXTR`；9 轴 DNP               |
| [adrv9009-clock-chip-selection.md](specs/adrv9009-clock-chip-selection.md)         | ✅     | 首版 AD9528，非 HMC7044                  |
| [ad9528-vs-ad9250.md](specs/ad9528-vs-ad9250.md)                                   | 澄清    | AD9250 是 ADC，不是时钟                    |




### 2.4 PCB / 叠层 / 板厂


| 文档                                                                               | 状态   | 一句话                                        |
| -------------------------------------------------------------------------------- | ---- | ------------------------------------------ |
| [stackup-impedance-10l-2026-09-22.md](specs/stackup-impedance-10l-2026-09-22.md) | 实算   | 嘉立创 10 层阻抗；后被 fab-reply 改 `Y1-2116`        |
| [jlcpcb-hdi-prototype-process.md](specs/jlcpcb-hdi-prototype-process.md)         | DFM  | 一阶 HDI 打样勾选项（对照 manuals 原文）                |
| [jlcpcb-fab-inquiry-2026-09-22.md](specs/jlcpcb-fab-inquiry-2026-09-22.md)       | 话术   | 给板厂的确认项 v2                                 |
| [jlcpcb-fab-reply-2026-09-23.md](specs/jlcpcb-fab-reply-2026-09-23.md)           | ✅ 工艺 | 叠孔可做、埋孔 0.15 mm、线到孔边 6.7 mil、JESD ≥3.5 mil |
| [lpddr4-routing-rules-ug583.md](specs/lpddr4-routing-rules-ug583.md)             | 规则   | UG583 摘录 + 本板冲突 + netclass 草案              |
| [pcb-layout-handbook-2026-10-11.md](specs/pcb-layout-handbook-2026-10-11.md) | **入口** | 画铜前读这一份；skill 与规格的现行约束 |
| [pcb-design-skills-comparison.md](specs/pcb-design-skills-comparison.md)         | 流程   | 采用 Keitark 技能，不用创客技能树当规范                   |




### 2.5 参考板与开源对照（抄电气，不抄球位/板框）


| 文档                                                                                             | 对照对象                                          |
| ---------------------------------------------------------------------------------------------- | --------------------------------------------- |
| [te0820-xazu4ev-lpddr4-reference.md](specs/te0820-xazu4ev-lpddr4-reference.md)                 | Trenz TE0820 数字岛；DDR4 → 1×D9WRW               |
| [adrv9009-zu11eg-jesd-reference.md](specs/adrv9009-zu11eg-jesd-reference.md)                   | ADRV9009-ZU11EG：GTH/JESD/SYSREF（禁止抄 FFVF1517） |
| [adrv9009-w-pcbz-sample-circuit-analysis.md](specs/adrv9009-w-pcbz-sample-circuit-analysis.md) | ADRV9009-W/PCBZ Rev B：电源/去耦/时钟/RF 取舍          |
| [mpsoc-open-hardware-references.md](specs/mpsoc-open-hardware-references.md)                   | 开源 MPSoC PCB 索引与许可                            |


分主题索引（较短）：`[specs/README.md](specs/README.md)`。

---



## 3. 原厂手册 `docs/datasheet/`

版权属原厂，仅对照。`*.pdf` / `*.zip` 走 Git LFS。


| 路径                                     | 内容                                                                                              |
| -------------------------------------- | ----------------------------------------------------------------------------------------------- |
| [README.md](datasheet/README.md)       | 分目录约定                                                                                           |
| [ADRV9009/](datasheet/ADRV9009/)       | 数据手册、UG-1295、API/Profile、SD 镜像、DPD、[寄存器调试说明](datasheet/ADRV9009/adrv9009-register-and-debug.md) |
| [AD9528/](datasheet/AD9528/)           | JESD 时钟发生器                                                                                      |
| [AD9250/](datasheet/AD9250/)           | 对照用 ADC（产品不用）                                                                                   |
| [MPSOC/](datasheet/MPSOC/)             | **UG583 v1.29**（LPDDR4/GTH PCB 唯一依据）                                                            |
| [amoled/](datasheet/amoled/)           | RM67162 / QT18 1.91" MIPI 模组与 Gerber                                                            |
| [RV-3028-C7/](datasheet/RV-3028-C7/)   | 外置 I²C RTC 数据手册 + 应用手册                                                                      |
| [ML414H/](datasheet/ML414H/)           | RTC 备份电芯（可回流 LMR）                                                                            |
| [STM6601/](datasheet/STM6601/)         | 开关机控制器                                                                                          |
| [TPS25947/](datasheet/TPS25947/)       | SYS 高侧 eFuse                                                                                       |
| [TPS70933/](datasheet/TPS70933/)       | STM6601 常电 3.3 V LDO                                                                               |
| [9FGV0241/](datasheet/9FGV0241/)       | PS-GTR 100 MHz 双路参考钟                                                                            |
| [TPS65400-Q1/](datasheet/TPS65400-Q1/) | 数字域入口 PMIC                                                                                      |
| [TCM1-83X/](datasheet/TCM1-83X/)       | 全频谱射频巴伦（本板锁）                                                                               |
| [TCM1-63AX/](datasheet/TCM1-63AX/)     | 同封装 6 GHz 备选巴伦                                                                                |
| [USB-TYPE-C/](datasheet/USB-TYPE-C/)   | Type-C 座 `UT12113-1240H-7H` 客户图                                                                  |
| [ROM1490X/](datasheet/ROM1490X/)       | AD9545 系统时钟 OCXO，Issue D                                                                        |
| [VCC1/](datasheet/VCC1/)               | PS_REF_CLK 振荡器规格书 + Microchip PCN（料号证据）                                                    |
| [VTEM/](datasheet/VTEM/)               | Taitien VT-M 型倍频 VCXO 规格书 + VCXO 编码规则（评估用，未采用）                                       |
| [Taitien-OY/](datasheet/Taitien-OY/)   | Taitien OY 型固定频率 XO（不是 VCXO，仅对照）                                                          |
| [Crystek-VCXO/](datasheet/Crystek-VCXO/) | Crystek VCXO：CVHD-950（**本板 VCXO，10-06 锁 `CVHD-950X-122.880`**）、CVPD-922、CVHD-037X 等 |
| [Taitien-VL/](datasheet/Taitien-VL/)   | Taitien VL 系列 14×9 低相噪 VCXO（VLEU / VLCU）                                                        |
| [SK6805-1515/](datasheet/SK6805-1515/) | 状态灯 `SK6805-1515`（BOM 写 SK6812 1515）                                                            |
| [GDH04S04/](datasheet/GDH04S04/)       | TE GDH 拨码目录页（10-06 起不用；拨码方案 10-08 整体取消）                                               |
| [CVS-04TB/](datasheet/CVS-04TB/)       | `PS_MODE` 拨码 Nidec CVS 系列目录（10-06 锁 `CVS-04TB`，10-08 取消，改电阻默认 + MCU；仅留历史）              |
| [NXS0506/](datasheet/NXS0506/)         | Nexperia SD 3.0 电平转换器（TF 卡，10-06 锁 `NXS0506GU`）                                               |
| [TPS2116/](datasheet/TPS2116/)         | TI 电源多路器（TF VCCB 3.3/1.8 V 切换）                                                                  |
| [TPS22918/](datasheet/TPS22918/)       | TI 负载开关（TF 卡 VDD 可断电）                                                                          |
| [DM3AT/](datasheet/DM3AT/)             | Hirose microSD 卡座 2D 图纸（10-06 锁 `DM3AT-SF-PEJM5`，官方封装已核对）                                 |
| [JL-SSMP-JHD02B/](datasheet/JL-SSMP-JHD02B/) | 板端 SSMP 全擒纵（第二货源，与 GPPO-JHD12 同外形） |
| [JL-SMP-JHD01B-L/](datasheet/JL-SMP-JHD01B-L/) | 对照 SMP，不装 |
| [ADI-articles/](datasheet/ADI-articles/) | ADI 技术文章（相控阵、天线校准、相位噪声、射频数字化、开关等；10-10 由根目录移入）                                  |
| [D9WRW/](datasheet/D9WRW/)             | LPDDR4 `MT53D512M32D2DS-053` 完整手册；同目录 3 页 `MT53D512M32D2DS053AUTD-datasheet.pdf` 为分销商摘要（10-10 由根目录移入，勿作依据） |
| 根目录                                    | 只放 `README.md`，不放 PDF                                                                          |


---



## 4. 环境与工具 `docs/environment/`


| 文档                                                                                           | 内容                              |
| -------------------------------------------------------------------------------------------- | ------------------------------- |
| [host-audit-2026-09-16.md](environment/host-audit-2026-09-16.md)                             | 本机 Vivado/Vitis/KiCad/SW/Git 审计 |
| [tes-4lane-link-bringup.md](environment/tes-4lane-link-bringup.md)                           | TES 4-lane 链路                   |
| [talise-config-wizard-mcr-2026-09-18.md](environment/talise-config-wizard-mcr-2026-09-18.md) | Talise 配置向导 / MATLAB Runtime    |


---



## 5. 手册 `docs/manuals/`

对外用户手册尚未写。现有：[嘉立创PCB工艺信息.txt](manuals/嘉立创PCB工艺信息.txt)（下单勾选原文）。

---



## 6. 硬件仓内文档（非 `docs/`，但是设计沉淀）


| 路径                                                                                         | 内容                                          |
| ------------------------------------------------------------------------------------------ | ------------------------------------------- |
| [hardware/README.md](../hardware/README.md)                                                | KiCad 约定、参考导入边界                             |
| [hardware/kicad/README.md](../hardware/kicad/README.md)                                    | 工程目录：`pascal-sdr-min/`（`tools/gen_frame.py` + 18 个页脚本生成）、项目库 `lib/`、校验 `conncheck.py` / `selftest.py` / ERC |
| [hardware/si/README.md](../hardware/si/README.md)                                          | SI 环境、`lpddr4_corner.py`、Micron IBIS `z11m` |
| `hardware/si/{materials,tline,lpddr4_corner}.py`                                           | 布线前 34/39/44 Ω 角点                           |
| [imports/trenz-te0820-05-4di81ma/](../hardware/imports/trenz-te0820-05-4di81ma/)           | TE0820 公开资料                                 |
| [imports/adrv9009-zu11eg/](../hardware/imports/adrv9009-zu11eg/)                           | RF-SOM 原理图/HDL 对照                           |
| [imports/ADRV9009_Design_File_Package/](../hardware/imports/ADRV9009_Design_File_Package/) | ADI 设计包（含 IBIS-AMI）                         |
| [imports/ad-fmcomms8-ebz/](../hardware/imports/ad-fmcomms8-ebz/)                           | FMCOMMS8                                    |
| [imports/amd-docs/](../hardware/imports/amd-docs/)                                         | ZCU102/104 用户手册镜像；Allegro 因出口合规未下到          |
| [imports/mpsoc-open-hardware/](../hardware/imports/mpsoc-open-hardware/)                   | 开源 MPSoC 板                                  |
| [firmware/README.md](../firmware/README.md) / [NO-OS.md](../firmware/NO-OS.md)             | 固件树、Talise/no-OS                            |
| [firmware/hdl/ps8/README.md](../firmware/hdl/ps8/README.md) | PS8 配置脚本（Vivado 2025.2 已验证）、BD 重建 tcl、MIO 树导出、LPDDR4-2133 时钟设定 |
| [firmware/hdl/pl/README.md](../firmware/hdl/pl/README.md) | PL 引脚 / 功耗验证工程：`gen_top.py` 由引脚表生成顶层与 GTH 约束，`build_pl.tcl` 一键综合实现 + 报告 |
| [enclosure/README.md](../enclosure/README.md)                                              | SolidWorks；壳体射频口草图仍缺                        |


仿真数据与模型副本在 `D:\sim\`（**不入库**）。

---



## 7. Agent 技能与规则（设计执行层）


| 路径                                                      | 用途                                          |
| ------------------------------------------------------- | ------------------------------------------- |
| [.cursor/skills/README.md](../.cursor/skills/README.md) | 技能总表                                        |
| `pascal-sdr-pcb/`                                       | 本板冻结约束与路由                                   |
| Keitark 八件套                                             | 规划 / 锁料 / 审电路 / 可读性 / 布局审 / 发板 / 嘉立创下单 / 门禁 |
| `yibo-pcb-design-guide/`                                | 一博 DFM overlay（不得覆盖 HDI/LPDDR4/JESD）        |
| `.cursor/rules/session-archive.mdc`                     | 会话必须归档                                      |
| `.cursor/rules/repo-layout.mdc`                         | 目录与工具路径                                     |


---



## 8. 会话归档 `docs/sessions/`（按日，完整列表）

约定见 [sessions/README.md](sessions/README.md)。同一天多场为 `-2`、`-3`…。下面只列文件名；结论以 specs 为准。

### 2026-09-16

`bootstrap-and-env-audit` · `mpsoc-memory-selection` · `xazu5ev-sfvc784-full-duplex` · `ps-gtr-cannot-replace-gth` · `adrv9009-full-duplex-min-device`

### 2026-09-17

`adrv9009-datasheet` · `adrv9009-register-debug-docs` · `adrv9009-clock-alternatives` · `ad9528-vs-ad9250` · `datasheet-per-device-folders` · `import-adi-no-os` · `inventory-bom-min-system` · `inventory-dram-vs-d9wqz` · `min-system-hw-framework`

### 2026-09-18

`xazu3eg-xazu4ev-sfvc784-pins` · `2-xczu4ev-e-vs-i` · `3-xc-vs-xa-zu4ev` · `lpddr4-32bit-correction` · `talise-wizard-matlab-runtime`

### 2026-09-19

`xazu4ev-feasibility` · `te0820-xazu4ev-lpddr4` · `2-adrv9009-zu11eg` · `3-pcb-design-skills` · `4-jlcpcb-hdi-prototype` · `tes-link-bringup` · `no-eval-board`

### 2026-09-20

`handheld-terminal-spec` · `2-handheld-six-decisions` · `3-ocxo-selection` · `4-smp-jhd-rf-connector` · `5-rom1490x-3888` · `6-gppo-jhd1` · `7-lock-gppo-jhd1` · `8-ublox-gnss-selection` · `9-lock-zed-f9p-15b-00` · `10-zed-f9p-peripherals` · `11-gtr-typec-priority` · `12-board-size-nvme-1620` · `13-2230-amoled-board-size` · `14-board-layout-diagram`

### 2026-09-21

`1-m2-backside-layout` · `2-f9p-backside` · `3-front-hmi-usbc` · `4-adi-dual-island-layout` · `5-typec-pd-12v` · `6-12v-merge-nanofit` · `7-lock-tps25730-12v` · `8-adrv9009-zu11eg-design-pull` · `9-kicad-allegro-import` · `10-som-gerber-search` · `11-github-gitee-som-gerber` · `12-fmcomms8-te0820-pcb-availability` · `13-mpsoc-open-hardware-survey` · `14-mpsoc-open-hardware-download` · `15-amd-export-compliance-block` · `16-ug583-lpddr4-rules` · `17-d9wqz-topology-gap` · `18-lock-d9wrw-single-rank` · `19-adrv9009-sample-circuit-analysis`

### 2026-09-22

`1-adrv9009-fab-data-measurements` · `2-sample-board-deep-dive` · `3-design-review` · `4-power-architecture-and-review-response` · `4-yibo-pcb-skill` · `5-stackup-impedance-calc`

### 2026-09-23

`1-qspi-nor-selection` · `2-lock-rw299-qspi-nor` · `3-sensor-selection` · `4-bom-audit` · `5-rewrite-bom-map` · `6-imu-selection` · `7-jlcpcb-fab-reply` · `8-hdi-impedance-recalc` · `9-fab-blockers-closed` · `10-si-sim-capability` · `11-si-sim-env-setup` · `12-micron-ibis-download-links`

### 2026-09-24

`1-micron-ibis-verify` · `2-lpddr4-sim-readiness` · `3-lpddr4-corner-sim` · `4-schematic-readiness` · `5-adrv9009-silk-checklist` · `6-adrv9009-silk-closed` · `7-dual-port-protection-x2` · `8-ads7953-x1` · `9-docs-catalog` · `10-si-free-tools` · `11-rf-clk-buck-vcxo` · `12-tps62916-available` · `13-mpsoc-tps82085` · `14-usb-ulpi-ss` · `15-rw320-nor` · `16-lock-rw320` · `17-lock-rv3028` · `18-lock-stm6601` · `19-tps70933-gtr-clk-tps65400` · `20-lock-balun-tcm1-83x`

### 2026-10-01

`schematic-readiness` · `2-core-power-kicad` · `3-kicad-library-audit` · `4-kicad-project-library` · `5-vcc1-adrv-land-sk6805`

### 2026-10-05

`gppo-jhd-eval` · `2-lock-gppo-jhd12` · `3-rf-closed-typec-footprint` · `4-vcxo-oy-check`

### 2026-10-06

`vcxo-taitien-vtem` · `2-lock-vtem` · `3-vcxo-crystek-cdi` · `4-lock-cvhd950` · `5-boot-mode-bank503` · `6-vcxo-pinout-vctrl` · `7-refa-30m72-check` · `8-vcxo-pull-range` · `9-sd-levelshift-gbe` · `10-sd-power-mio` · `11-lock-tf-dm3at` · `12-keys-confirm`

### 2026-10-07

`unlocked-items-audit` · `2-pl-bank-plan` · `3-io-plan-mio` · `4-ps8-config` · `5-ddr-tf-headroom` · `6-pl-build-power` · `7-passive-cap-policy` · `8-m2-socket` · `9-m2-footprint-3d` · `10-m2-standoff-ssd` · `11-small-parts-power-seq` · `12-sourcing-lock-new-parts` · `13-fx23l-60p` · `14-b2b-dual-60p` · `15-b2b-gtr3-standoffs` · `16-tc2050-debug` · `17-tps25730-strap`

### 2026-10-08

| 文件 | 一句话 |
|---|---|
| `te0820-cpld-mcu-eval` | TE0820 CPLD 用途 + 本板是否加外部 MCU 管时序 / `PS_POR_B` / PD |
| `pcb-readiness-audit` | PCB 布线就绪度审计（结论 BLOCKED） |
| `missing-symbols-footprints` | 画图前补齐审计列出的符号 / 封装缺口 |
| `schematic-readiness` | 回手册逐项复评原理图就绪度 |
| `symbol-unit-split` | 大器件符号拆单元，按功能分页 |
| `amoled-fpc-check` | AMOLED 屏 FPC 座型号 / 封装 / 接法核查 |
| `d3-balun-reference` | 铷钟输入改差分 + 巴伦（D3），`ADS7953` 2.5 V 基准选型 |
| `io-audit-d1` | D1（`AD9528` 3.3 ↔ 1.8 V）锁料 + 全芯片接口审计 |
| `footprint-audit` | 82 个器件封装 / 焊盘逐项对照手册 |
| `ncv59744-eval` | 库存 `NCV59744` 替换 `NCV59748` 评估 |
| `surge-protection-review` | 输入浪涌 / 瞬态保护方案审查 |
| `vin-protection-stock-eval` | 库存 `LTC4368` / `LM74700` 等做 VIN 保护评估 |
| `power-tree-html` | 电源路径与上电时序 HTML 总图 |

### 2026-10-09

| 文件 | 一句话 |
|---|---|
| `schematic-readiness-recheck` | `NCV59744` / VIN MLCC / 测试口保护变更后复查开画就绪度 |
| `schematic-hierarchy-frame` | 建"总图 → 模块 → 页"三层框架；MCU 状态灯 / 串口 |
| `schematic-p01-power-entry` | 画 01 页电源入口 / PD / 监管 MCU，画图过程脚本化 |
| `power-tree-docs-and-p02` | 按 01 页更新电源树文档；画 02 / 02b 数字电源 |
| `schematic-p02b-ads-p03` | 02b `ADS7953` + 反馈 / 补偿回填 power-budget；开画 03 |
| `schematic-p03-spacing-p04` | 精修 03 间距，画 04 时钟与 05 MPSoC 电源 / 配置 |
| `schematic-pages-complete` | 生成器补全 05b–14 页 |
| `schematic-refine-10-12-13` | 细化 10 / 12 / 13 页连接器、HMI、RF 座 |
| `schematic-audit` | 01–14 页电气审核、版面目检修正、切换 KiCad 10 新格式 |

### 2026-10-10

| 文件 | 一句话 |
|---|---|
| `power-clock-tree` | 电源树按最新手册更新 + 新建时钟信号树 HTML |
| `mpsoc-decoupling` | 按 PDM / UG583 核实 MPSoC 去耦并修正原理图 |

---



## 9. 尚未形成独立规格页（缺口）

这些需求已在 §13 / 就绪度里点名，**没有**单独 `specs/*-selection.md`：


| 缺口                                        | 挡什么                     |
| ----------------------------------------- | ----------------------- |
| ~~5V_RF / 5V_CLK / VCXO~~ | ✅ [`rf-clk-buck-vcxo-2026-09-24.md`](specs/rf-clk-buck-vcxo-2026-09-24.md) |
| ~~MGTAVCC 0.9 V / VCU / GTR 电源~~ | ✅ [`mpsoc-te0820-tps82085-2026-09-24.md`](specs/mpsoc-te0820-tps82085-2026-09-24.md) |
| ~~ULPI / C1 SS 保护~~ | ✅ [`usb-ulpi-ss-protect-2026-09-24.md`](specs/usb-ulpi-ss-protect-2026-09-24.md) |
| ~~RTC~~ | ✅ [`rtc-rv3028-2026-09-24.md`](specs/rtc-rv3028-2026-09-24.md) |
| ~~开关机 / 高侧开关~~ | ✅ [`pwr-stm6601-tps25947-2026-09-24.md`](specs/pwr-stm6601-tps25947-2026-09-24.md)（含 `TPS70933`） |
| ~~GTR 参考钟~~ | ✅ [`gtr-refclk-9fgv0241-2026-09-24.md`](specs/gtr-refclk-9fgv0241-2026-09-24.md) |
| ~~巴伦族~~ | ✅ [`rf-balun-tcm1-83x-2026-09-24.md`](specs/rf-balun-tcm1-83x-2026-09-24.md) |
| ~~口级 TVS MPN~~ | ✅ [`port-tvs-2026-09-24.md`](specs/port-tvs-2026-09-24.md) |
| ~~Type-C 座最终订货号~~ | ✅ `UT12113-1240H-7H`（客户图已入库；不是 `1250C`） |
| ~~OCXO 电气/脚位~~ | ✅ [`ocxo-rom1490x-2026-09-24.md`](specs/ocxo-rom1490x-2026-09-24.md)（厂码仍询 Rakon） |
| 壳体射频口草图 | 评法已写 [`enclosure-rf-ports-eval-2026-09-24.md`](specs/enclosure-rf-ports-eval-2026-09-24.md)；**坐标未交，布局仍 BLOCKED** |
| ~~各轨电流预算~~ | ✅ [`power-budget-2026-09-25.md`](specs/power-budget-2026-09-25.md) |
| ~~`sourcing-lock.csv`~~ | ✅ [`.pcba-workflow/sourcing-lock.csv`](../.pcba-workflow/sourcing-lock.csv)（216 行状态 PASS；10-11 手头有料。校验器剩 LPDDR4 EOL、SGM3833 NRND） |
| ~~KiCad 工程~~ | ✅ `hardware/kicad/pascal-sdr-min/`（脚本生成，18 张页图）；`.kicad_pcb` 尚无 |
| 用户手册 / 装配说明                               | `manuals/` 空            |


---



## 10. 建议阅读路径（新人 / 开画前）

1. 根 [README.md](../README.md) → 本 [CATALOG.md](CATALOG.md)
2. `handheld-terminal-min-system.md` §2–§4 形态 + **§13 已决**
3. `power-architecture` + `stackup` + `jlcpcb-fab-reply`
4. `bom-audit` + `current-bom-min-system-map` + `schematic-readiness-2026-10-09` + `schematic-hierarchy-2026-10-09`
5. 射频：`adrv9009-w-pcbz-sample-circuit-analysis` + `adrv9009-zu11eg-jesd-reference` + UG-1295
6. 数字岛：`te0820-…` + `lpddr4-routing-rules-ug583` + `hardware/si/README`
7. 再开 `.cursor/skills/pascal-sdr-pcb`

