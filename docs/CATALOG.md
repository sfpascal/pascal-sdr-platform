# Pascal SDR 产品设计文档目录

梳理日期：2026-09-24。范围：仓库内**已沉淀**的产品/硬件设计文档（规格、选型、评审、DFM、手册、参考导入、SI、技能门禁）。不含 `firmware/no-OS` 上游源码树、不含 KiCad 工程（`hardware/kicad/` 仍空）。

**怎么用：** 先读 §0 权威顺序，再按主题进 §2。`docs/sessions/` 是会话痕迹，**不能覆盖** `docs/specs/` 已决表。

---

## 0. 权威顺序（冲突时以上层为准）

| 级 | 文档 | 角色 |
|---|---|---|
| 1 | [`specs/handheld-terminal-min-system.md`](specs/handheld-terminal-min-system.md) **§13 已决表** | 产品形态与已锁决策（VIN、双 Type-C、器件、接口） |
| 2 | [`specs/power-architecture-2026-09-22.md`](specs/power-architecture-2026-09-22.md) | 电源树、PD、保护 ×2、ADS7953 通道 |
| 2 | [`specs/stackup-impedance-10l-2026-09-22.md`](specs/stackup-impedance-10l-2026-09-22.md) + [`specs/jlcpcb-fab-reply-2026-09-23.md`](specs/jlcpcb-fab-reply-2026-09-23.md) | 10 层叠层 / 阻抗 / 板厂已确认工艺 |
| 3 | [`specs/schematic-readiness-2026-09-24.md`](specs/schematic-readiness-2026-09-24.md) | 现在能不能画原理图（仍 **BLOCKED**） |
| 3 | [`specs/bom-audit-2026-09-23.md`](specs/bom-audit-2026-09-23.md) + [`specs/current-bom-min-system-map.md`](specs/current-bom-min-system-map.md) | 已锁 MPN、库存抽料、缺口 |
| 4 | [`specs/minimum-system-hardware-framework.md`](specs/minimum-system-hardware-framework.md) | 早期最小系统框架；手持形态下**部分被取代**（桶座/SMA/网口/电源链），拓扑与 9009 七子轨仍引用 |
| 5 | `docs/sessions/` | 决策过程；结论须已回写 specs 才算冻结 |

Agent 画板入口：[`.cursor/skills/pascal-sdr-pcb/SKILL.md`](../.cursor/skills/pascal-sdr-pcb/SKILL.md) + [`sdr-gates.md`](../.cursor/skills/pascal-sdr-pcb/sdr-gates.md)。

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
├── kicad/                     ← 产品原理图（空）
├── fabrication/               ← 发板包（空）
└── imports/                   ← 评估板 / 开源对照（勿当本板原理图）
firmware/README.md, NO-OS.md
enclosure/README.md
.cursor/skills/                ← 画板/审板技能
.cursor/rules/                 ← 仓库规则（session-archive、repo-layout）
```

---

## 2. 规格 `docs/specs/`（按主题）

图：[`assets/`](specs/assets/)（叠孔剖面、阻抗截图、Micron FBGA 丝印）。库存原表：[`current_bom.xlsx`](specs/current_bom.xlsx)。

### 2.1 产品定义与评审

| 文档 | 状态 | 一句话 |
|---|---|---|
| [handheld-terminal-min-system.md](specs/handheld-terminal-min-system.md) | **活规格** | 手持终端：资源、接口、布局岛、§11 待选、**§13 已决** |
| [minimum-system-hardware-framework.md](specs/minimum-system-hardware-framework.md) | 基线 / 部分取代 | 最小板上电+JESD 框架、原理图分页草案、9009 七子轨 |
| [xazu4ev-min-system-feasibility.md](specs/xazu4ev-min-system-feasibility.md) | 冻结 | `XAZU4EV-1SFVC784Q` + 4 GTH + 1×D9WRW + 10 层 |
| [adrv9009-full-duplex-200mhz-mpsoc.md](specs/adrv9009-full-duplex-200mhz-mpsoc.md) | 冻结 | 200 MHz 双工对 GTH/MPSoC 的约束 |
| [design-review-2026-09-22.md](specs/design-review-2026-09-22.md) | 评审记录 | A/B/C 级问题；后续电源/NOR 已在别页闭合 |
| [schematic-readiness-2026-09-24.md](specs/schematic-readiness-2026-09-24.md) | **开工门** | 器件分档；全面开画仍 BLOCKED |
| [si-free-tools-2026-09-24.md](specs/si-free-tools-2026-09-24.md) | 工具对照 | 免费 SI：PyBERT/Qucs/FEMM/Saturn/Sonnet Lite |

### 2.2 电源、监测、BOM

| 文档 | 状态 | 一句话 |
|---|---|---|
| [power-architecture-2026-09-22.md](specs/power-architecture-2026-09-22.md) | 定案稿 | 9–15 V PD、双口保护 ×2、两级三域、**ADS7953 ×1** |
| [current-bom-min-system-map.md](specs/current-bom-min-system-map.md) | 活 | 库存采用/实验室/禁用/外购 |
| [bom-audit-2026-09-23.md](specs/bom-audit-2026-09-23.md) | 活 | 已锁 MPN、缺口、风险、处置顺序 |
| [adrv9009-silk-verify.md](specs/adrv9009-silk-verify.md) | ✅ 闭合 | 库存 **ADRV9009BBCZ** |

### 2.3 器件选型专题

| 文档 | 状态 | 一句话 |
|---|---|---|
| [mpsoc-memory-selection-2026-09-16.md](specs/mpsoc-memory-selection-2026-09-16.md) | 历史+对照 | XA 封装与内存 BOM 演进 |
| [xazu3eg-vs-xazu4ev-sfvc784.md](specs/xazu3eg-vs-xazu4ev-sfvc784.md) | 冻结 | 同封装引脚差；LPDDR4 不能 ×64 |
| [qspi-nor-selection-2026-09-23.md](specs/qspi-nor-selection-2026-09-23.md) | ✅ | `RW299` = `MT25QU512ABB8E12-0AUT` ×2 |
| [sensor-selection-2026-09-23.md](specs/sensor-selection-2026-09-23.md) | ✅ | `SHT40-AD1F-R2` + `TMP1075DSGR` ×3 |
| [imu-selection-2026-09-23.md](specs/imu-selection-2026-09-23.md) | ✅ | `ISM330DHCXTR`；9 轴 DNP |
| [adrv9009-clock-chip-selection.md](specs/adrv9009-clock-chip-selection.md) | ✅ | 首版 AD9528，非 HMC7044 |
| [ad9528-vs-ad9250.md](specs/ad9528-vs-ad9250.md) | 澄清 | AD9250 是 ADC，不是时钟 |

### 2.4 PCB / 叠层 / 板厂

| 文档 | 状态 | 一句话 |
|---|---|---|
| [stackup-impedance-10l-2026-09-22.md](specs/stackup-impedance-10l-2026-09-22.md) | 实算 | 嘉立创 10 层阻抗；后被 fab-reply 改 `Y1-2116` |
| [jlcpcb-hdi-prototype-process.md](specs/jlcpcb-hdi-prototype-process.md) | DFM | 一阶 HDI 打样勾选项（对照 manuals 原文） |
| [jlcpcb-fab-inquiry-2026-09-22.md](specs/jlcpcb-fab-inquiry-2026-09-22.md) | 话术 | 给板厂的确认项 v2 |
| [jlcpcb-fab-reply-2026-09-23.md](specs/jlcpcb-fab-reply-2026-09-23.md) | ✅ 工艺 | 叠孔可做、埋孔 0.15 mm、线到孔边 6.7 mil、JESD ≥3.5 mil |
| [lpddr4-routing-rules-ug583.md](specs/lpddr4-routing-rules-ug583.md) | 规则 | UG583 摘录 + 本板冲突 + netclass 草案 |
| [pcb-design-skills-comparison.md](specs/pcb-design-skills-comparison.md) | 流程 | 采用 Keitark 技能，不用创客技能树当规范 |

### 2.5 参考板与开源对照（抄电气，不抄球位/板框）

| 文档 | 对照对象 |
|---|---|
| [te0820-xazu4ev-lpddr4-reference.md](specs/te0820-xazu4ev-lpddr4-reference.md) | Trenz TE0820 数字岛；DDR4 → 1×D9WRW |
| [adrv9009-zu11eg-jesd-reference.md](specs/adrv9009-zu11eg-jesd-reference.md) | ADRV9009-ZU11EG：GTH/JESD/SYSREF（禁止抄 FFVF1517） |
| [adrv9009-w-pcbz-sample-circuit-analysis.md](specs/adrv9009-w-pcbz-sample-circuit-analysis.md) | ADRV9009-W/PCBZ Rev B：电源/去耦/时钟/RF 取舍 |
| [mpsoc-open-hardware-references.md](specs/mpsoc-open-hardware-references.md) | 开源 MPSoC PCB 索引与许可 |

分主题索引（较短）：[`specs/README.md`](specs/README.md)。

---

## 3. 原厂手册 `docs/datasheet/`

版权属原厂，仅对照。`*.pdf` / `*.zip` 走 Git LFS。

| 路径 | 内容 |
|---|---|
| [README.md](datasheet/README.md) | 分目录约定 |
| [ADRV9009/](datasheet/ADRV9009/) | 数据手册、UG-1295、API/Profile、SD 镜像、DPD、[寄存器调试说明](datasheet/ADRV9009/adrv9009-register-and-debug.md) |
| [AD9528/](datasheet/AD9528/) | JESD 时钟发生器 |
| [AD9250/](datasheet/AD9250/) | 对照用 ADC（产品不用） |
| [MPSOC/](datasheet/MPSOC/) | **UG583 v1.29**（LPDDR4/GTH PCB 唯一依据） |
| [amoled/](datasheet/amoled/) | RM67162 / QT18 1.91" MIPI 模组与 Gerber |
| 根目录 PDF | ADI 应用笔记（相控阵、DPD、相位噪声、开关等） |
| `MT53D512M32D2DS053AUTD-datasheet.pdf` | LPDDR4 D9WRW 手册 |

---

## 4. 环境与工具 `docs/environment/`

| 文档 | 内容 |
|---|---|
| [host-audit-2026-09-16.md](environment/host-audit-2026-09-16.md) | 本机 Vivado/Vitis/KiCad/SW/Git 审计 |
| [tes-4lane-link-bringup.md](environment/tes-4lane-link-bringup.md) | TES 4-lane 链路 |
| [talise-config-wizard-mcr-2026-09-18.md](environment/talise-config-wizard-mcr-2026-09-18.md) | Talise 配置向导 / MATLAB Runtime |

---

## 5. 手册 `docs/manuals/`

对外用户手册尚未写。现有：[嘉立创PCB工艺信息.txt](manuals/嘉立创PCB工艺信息.txt)（下单勾选原文）。

---

## 6. 硬件仓内文档（非 `docs/`，但是设计沉淀）

| 路径 | 内容 |
|---|---|
| [hardware/README.md](../hardware/README.md) | KiCad 约定、参考导入边界 |
| [hardware/kicad/README.md](../hardware/kicad/README.md) | 工程计划目录（空板） |
| [hardware/si/README.md](../hardware/si/README.md) | SI 环境、`lpddr4_corner.py`、Micron IBIS `z11m` |
| `hardware/si/{materials,tline,lpddr4_corner}.py` | 布线前 34/39/44 Ω 角点 |
| [imports/trenz-te0820-05-4di81ma/](../hardware/imports/trenz-te0820-05-4di81ma/) | TE0820 公开资料 |
| [imports/adrv9009-zu11eg/](../hardware/imports/adrv9009-zu11eg/) | RF-SOM 原理图/HDL 对照 |
| [imports/ADRV9009_Design_File_Package/](../hardware/imports/ADRV9009_Design_File_Package/) | ADI 设计包（含 IBIS-AMI） |
| [imports/ad-fmcomms8-ebz/](../hardware/imports/ad-fmcomms8-ebz/) | FMCOMMS8 |
| [imports/amd-docs/](../hardware/imports/amd-docs/) | ZCU102/104 用户手册镜像；Allegro 因出口合规未下到 |
| [imports/mpsoc-open-hardware/](../hardware/imports/mpsoc-open-hardware/) | 开源 MPSoC 板 |
| [firmware/README.md](../firmware/README.md) / [NO-OS.md](../firmware/NO-OS.md) | 固件树、Talise/no-OS |
| [enclosure/README.md](../enclosure/README.md) | SolidWorks；壳体射频口草图仍缺 |

仿真数据与模型副本在 `D:\sim\`（**不入库**）。

---

## 7. Agent 技能与规则（设计执行层）

| 路径 | 用途 |
|---|---|
| [.cursor/skills/README.md](../.cursor/skills/README.md) | 技能总表 |
| `pascal-sdr-pcb/` | 本板冻结约束与路由 |
| Keitark 八件套 | 规划 / 锁料 / 审电路 / 可读性 / 布局审 / 发板 / 嘉立创下单 / 门禁 |
| `yibo-pcb-design-guide/` | 一博 DFM overlay（不得覆盖 HDI/LPDDR4/JESD） |
| `.cursor/rules/session-archive.mdc` | 会话必须归档 |
| `.cursor/rules/repo-layout.mdc` | 目录与工具路径 |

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

`1-micron-ibis-verify` · `2-lpddr4-sim-readiness` · `3-lpddr4-corner-sim` · `4-schematic-readiness` · `5-adrv9009-silk-checklist` · `6-adrv9009-silk-closed` · `7-dual-port-protection-x2` · `8-ads7953-x1` · `9-docs-catalog`（本目录）

---

## 9. 尚未形成独立规格页（缺口）

这些需求已在 §13 / 就绪度里点名，**没有**单独 `specs/*-selection.md`：

| 缺口 | 挡什么 |
|---|---|
| 5V_RF / 5V_CLK 独立 buck、122.88 MHz VCXO | 电源树与 JESD 时钟链 |
| MGTAVCC 0.9 V、ULPI PHY、RTC、开关机控制器、GTR 参考钟 | 对应分页 |
| 巴伦族、口级 TVS MPN、Type-C 座最终订货号 | 射频/入口 |
| OCXO `ROM1490X` 确切订货码、壳体射频口草图 | §13 红线（勿画 03 页以后 / 勿布局） |
| 各轨电流预算、`sourcing-lock.csv`、KiCad 工程 | 锁料与原理图 |
| 用户手册 / 装配说明 | `manuals/` 空 |

---

## 10. 建议阅读路径（新人 / 开画前）

1. 根 [README.md](../README.md) → 本 [CATALOG.md](CATALOG.md)  
2. `handheld-terminal-min-system.md` §2–§4 形态 + **§13 已决**  
3. `power-architecture` + `stackup` + `jlcpcb-fab-reply`  
4. `bom-audit` + `current-bom-min-system-map` + `schematic-readiness`  
5. 射频：`adrv9009-w-pcbz-sample-circuit-analysis` + `adrv9009-zu11eg-jesd-reference` + UG-1295  
6. 数字岛：`te0820-…` + `lpddr4-routing-rules-ug583` + `hardware/si/README`  
7. 再开 `.cursor/skills/pascal-sdr-pcb`
