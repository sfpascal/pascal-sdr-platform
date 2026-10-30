# Pascal SDR 平台专家评审项目报告

| 字段 | 内容 |
|---|---|
| 文档名称 | Pascal SDR Expert Review Project Report |
| 文档版本 | v1.0（专家评审稿） |
| 数据截止 | **2026-10-28**（Asia/Shanghai） |
| 仓库 | GitHub `sfpascal/pascal-sdr-platform`；本地 `C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform` |
| 常用 HEAD 参考 | `7ba1bbad`（main）；本机另有 **2026-10-26 确认包**未提交 PCB/docs 变更 |
| 受众 | 硬件 / SI / 电源 / RF / 固件专家评审 |
| 编写原则 | **不虚构器件、数值或决策**；凡 OPEN / COND / NO-GO 如实标注；引用 `docs/specs/*` 路径 |

---

## 0. 摘要与评审目的

### 0.1 一句话定位

Pascal SDR 是 **系留便携终端最小产品板**：处理核为 **Zynq UltraScale+ `XAZU4EV-1SFVC784Q`**，射频主芯片为 **`ADRV9009BBCZ`**，通过 USB-C PD（**9–15 V**，硬禁依赖 **20 V PDO**）受电，无电池、无板载天线、无板载以太网 PHY。目标是独立上电、配置 ADRV9009、打通 **JESD204B**（板级锁定为 **4-lane / 4×GTH**），并具备手持人机、M.2 NVMe、GNSS、扩展 B2B 等产品外设。

### 0.2 评审目的

请专家重点审查：

1. **需求与冻结契约是否自洽**（RF 频段、JESD 车道、供电、热、F13–F15 接口）；
2. **器件选型与替代路径**是否合理（含 EOL 本批装机、F24 入口浪涌锁料）；
3. **分模块设计**是否具备首硅风险可控的证据链；
4. **PCB / 叠层 / SI 门禁**是否被正确守住（TRIAL ≠ 铜 GO）；
5. **固件 / HDL / bring-up** 契约与开放项是否足以指导首板验收。

### 0.3 总判（截至 2026-10-28）

| 维度 | 判定 | 说明 |
|---|---|---|
| 应用/接口契约 | 多数 **已冻 / SIGNED** | F01 频段、F12 书面、F13–F15、供应门 CLOSED、`JESD_4LANE_FREEZE` |
| 原理图连通 | **COND / 可推进** | F09 conncheck 等纸面已关；F24 文本已改 |
| PCB 低速试布 | **CONDITIONAL GO（TRIAL）** | LS 25 连通 + F24/RF/电源岛局部 TRIAL；**≠ 铜 GO** |
| 关键 / RF / 入口大电流铜 | **NO-GO** | 待板厂回签、UIS、VNA/EVM、Fei 明示 |
| Placement freeze / 发板 | **NO-GO** | 确认包 3.5 未放行 |
| 产品 HDL / F07 PDM | **OPEN** | 验证工程 ≠ 产品链 |

**关键声明（确认包 2026-10-26）：**「bot 尝试布线」**不等于**自动铜 GO / placement freeze / 发板。见 `docs/specs/fei-confirmation-package-2026-10-26.md`。

---

## 1. 门禁总览（GO / COND / NO-GO）

### 1.1 铜与发板总闸

| 闸门 | 状态 | 关闭条件（摘要） | 证据文档 |
|---|---|---|---|
| 入口大电流最终铜 | **NO-GO** | F24 PAD 目视 + UIS 台架 PASS + Fei 明示 | `f24-pad-uis-paper-status-2026-10-24.md`；`ls-f24-trial-route-2026-10-26.md` |
| RF 最终铜 | **NO-GO** | F28/F29 板级 + VNA/EVM；π 成板数据 | `rf-power-hs-trial-fanout-2026-10-26.md`；`f28-f29-board-sim-plan-2026-10-23.md` |
| 高速最终铜（LPDDR/JESD/SYSREF/GTH/USB3/PCIe/SYNCIN） | **NO-GO** | F25-SI S2–S6（S1 CLOSE） | `f25-si-blocked-checklist-2026-10-24.md` |
| 电源岛最终铜 freeze | **NO-GO** | F25-PWR 补偿/Ceff/热角点 | `f25-pwr-eval-outline-2026-10-23.md` |
| Placement freeze / 发板 | **NO-GO** | 上列闸 + F02/F03 插合签字等 | `blocked-items-handling-2026-10-25.md` |
| 供应门 | **CLOSED** | 不再做供应/AVL/EOL 催签 | `supply-freeze-confirmation-2026-10-23.md` |
| 低速受限试布 | **CONDITIONAL GO** | 避高速/RF/入口走廊 | `ls-lowspeed-admission-boundary-2026-10-24.md` |

### 1.2 Finding 状态摘要（F01–F30 / 工作包）

| ID | 主题 | 纸面/契约 | 铜/实现 | 备注 |
|---|---|---|---|---|
| F01 | RF 首测频段 A1/A2 | **已冻** | RF 铜 NO-GO；π=0Ω/DNP | n77/78/79 不进主验收 |
| F02 | J1201 屏座 33FXZT | **COND**（官方图已归档） | 挡 placement freeze | 仍缺插合照/pin1 签字 |
| F03 | J1202 风扇座 ACES | **COND** | 同上 | MP 焊盘 0.7 vs 1.2 待决 |
| F04 | PS_REF_CLK 边沿 | 计划+TP0463 原理图 | PCB 靠球 OPEN | DS925 ≤2.22 ns |
| F05 | 屏 40 MHz 动态 | DC PASS；动态 DRAFT | 试布短连+stub | 串阻终值未定 |
| F06 | SYNCIN 共模 | PROBE；TP0962–65 已加 | 布局靠 SYNCIN OPEN；铜 NO-GO | Path B 首板示波 |
| F07 | PDM/XPE | DRAFT 指针 | 等产品 HDL | 验证工程 ≠ CLOSE |
| F08–F11 | EOL伪PASS/ERC/RTC/USB ID | **纸面关** | — | — |
| F12 | 固件 bring-up 契约 | **SIGNED** | 实现/示波 OPEN | 代码待硬件确认后 |
| F13 | 风扇 MCU_PID | **SIGNED** Cond.GO | 固件实现+0%真停首板 | `G071_SCOPE=SUPERVISOR_THERMAL`；FAILSAFE=FULL |
| F14 | TC2050 | **LABEL SIGNED** | 丝印三行定稿待落层 | 专用，不共享 |
| F15 | B2B | **COLD SIGNED** | SOP 跟踪 | 冷插；HOT 改版备忘 |
| F16–F23 | RF/时钟/去耦已修 | **fixed** | 布线邻近复核 | — |
| F24 | 入口浪涌 | 锁料A+文本+PAD COND PASS | UIS OPEN；铜 NO-GO | TVS1800+SQJQ980EL+SMAJ24CA |
| F25-PWR | 电源环路/Ceff | 大纲 | 铜 freeze NO-GO | SW→L→Cout TRIAL 局部 |
| F25-SI | 高速 SI | **BLOCKED**（S1=**CLOSE**） | S2–S6 仍开；铜 NO-GO | [signoff 2026-10-30](f25-si-jlcpcb-signoff-2026-10-30.md) |
| F26–F27 | GNSS/M.2 | **fixed** | — | — |
| F28/F29 | TCCH / 100pF | 器件 PASS；板级 DRAFT | RF 铜 NO-GO | 近端 stub TRIAL |
| F30 | DIFF_TERM 100Ω | **证据摘录** | 高速铜 NO-GO | io.rpt |
| CY | courtyard | Pass1–3 HH 可动项清完 | soft 轻推续 | USER_REVIEW 残留 |
| OUT | 板框/叠层 | 82×96 已记；叠层回签 **CLOSE** | 壳体 STEP/风道仍 OPEN | — |
| HDL | JESD 200 MHz | **4 GTH 已冻** | 产品链 OPEN | 8-lane 需更大 MPSoC |
| LS | 低速试布 | **25 连通** | 铜不冻 | 2026-10-26 |

来源：`application-freeze-table-2026-10-23.md`、`evaluation-completion-matrix-2026-10-23.md`、`blocked-items-handling-2026-10-25.md`、确认包与 TRIAL 纪要。

---

## 2. 产品与系统需求

### 2.1 产品定位

| 项 | 内容 | 出处 |
|---|---|---|
| 形态 | 系留便携终端（非续航手持；配合笔记本雷电/USB-C 数据口） | `handheld-terminal-min-system.md` §1.1 |
| 供电 | 双 Type-C PD **9–15 V** + Nano-Fit 实验室口；**无电池** | 同上；`power-architecture-2026-09-22.md` |
| 明确不做 | 第二片 9009、片外 PA/LNA、板载网口、eMMC/HDMI、电池充电、结构量产散热模组 | `minimum-system-hardware-framework.md` §1 |
| 天线 | **全部外接**；板端 GPPO；无板载天线净空 | handheld §1.3 |

### 2.2 功能与性能（首板）

| 域 | 需求 | 备注 |
|---|---|---|
| 处理 | `XAZU4EV-1SFVC784Q`，PL GTH Quad 224 收发各 4 lane 全接 | 板级 `JESD_4LANE_FREEZE` |
| 内存 | 1× D9WRW LPDDR4 ×32 单 rank **2 GB** | `MT53D512M32D2DS-053 AUT:D` |
| 射频 | ADRV9009；TX×2 / RX×2 / ORx×2 出 GPPO；ORX 首板全装 | 主链硬件目标 75 MHz–6 GHz |
| JESD | 官方 200 MHz 意图；DEV_CLK **245.76 MHz**；RX L=2 / ORx L=2 / TX L=4 | 4 GTH；8-lane 需产品 spin |
| 时钟 | OCXO 38.88 → AD9545 → AD9528 + VCXO 122.88 | 双环锁定后才放 9009 RESET |
| 启动 | QSPI32（2×RW320）+ TF + JTAG/UART0（TC2050） | BOOT 由监管 MCU 控制 |
| 人机 | 1.91" AMOLED QSPI；3 侧按；RGB 灯；风扇 4pin | F05/F13 |
| 扩展 | FX23L-60 ×2 B2B；M.2 2230 PCIe×2；ZED-F9P GNSS | F15=COLD |

### 2.3 RF 首测频段冻结（F01，2026-10-23 Fei）

| 档 | 频段/频点 | 首板用途 |
|---|---|---|
| **A1 主验收** | **400–960 MHz** | TX/RX 单音、回损、EVM/ACLR；π 第一套 |
| **A2 主验收** | **1710–2690 MHz** | 蜂窝中频；π 第二套或可换网络 |
| **B 必测点** | 145/433/700/850/900/1800/2100/2450/2600/5800 MHz | 防单窗过拟合 |
| **C 边界** | 75–100 与 5.8–6.0 GHz | 冒烟 |
| **D GNSS** | L1/L2/L5 | 独立口；不当主链验收 |
| **不进主验收** | n77/n78/n79（3.3–5 GHz） | 明确不冻为「已调好」 |

π 网络：**串联 0 Ω / 并联 DNP**，直至成板 VNA/EVM。仿真预估路径见 `f01-sim-software-estimate-2026-10-26.md`（建议 ADI 模型 + scikit-rf；有 ADS 优先 ADS）。

### 2.4 供电与热环境

| 项 | 值 | 出处 |
|---|---|---|
| 全功能预算 | **约 35.2 W @15 V**；NVMe 峰值 **约 41.8 W** | handheld 速查表 |
| eFuse | `TPS259474L`：UVLO 8.1 V / OVLO 16.4 V / 5.0 A | handheld |
| 散热 | 风道强制对流为主；风扇失效须立即降档（安全相关） | handheld §1.2 / §4.14 |
| F13 | 冷→风扇 OFF；热→自动 ON + PID-PWM；FAILSAFE=FULL | memory / F13 契约 |

### 2.5 合规与使用环境

- 使用环境：实验室或空旷实验场地；**IP 防护不作要求**（handheld §1.2）。
- 硬禁：**20 V PDO**（保护 TPS65400 输入 ≤18 V 余量与 F24 选型边界）。
- 供应：本阶段供应门 **永久 CLOSED**——不挡电气/铜/UIS。

---

## 3. 系统架构

### 3.1 顶层数据流（文字框图）

```
USB-C PD×2 / Nano-Fit
        │
   入口保护 (F24: TVS1800 / SQJQ980EL / SMAJ24CA) + TPS25730×2
        │
   eFuse TPS259474L → SYS
        │
   ┌────┴────┬──────────────┬─────────────┐
   │         │              │             │
 数字岛    射频/时钟岛     人机/外设      扩展
 MPM3860   AD9545/AD9528   AMOLED/按键   FX23L×2
 TPS65400  ADRV9009        风扇/灯       M.2 / TF
 TPS82085×n GPPO×8         STM32G071     ZED-F9P
 XAZU4EV ←──GTH 4TX+4RX──→ 9009
   │ LPDDR4 ×32
   │ QSPI×2 / TC2050
   │ PS-GTR: PCIe×2 / USB3 / B2B
```

### 3.2 原理图分页（层级）

依据 `schematic-hierarchy-2026-10-09.md` / `minimum-system-hardware-framework.md`（生成器 `hardware/kicad/tools/pages/p*.py`，约 18 页）：

| 模块 | 内容（摘要） |
|---|---|
| M1 电源入口 | Type-C×2、Nano-Fit、PD、入口 TVS/FET、eFuse、监管 MCU 上电 |
| M1 数字/核电 | TPS65400、MPM3860、TPS82085 簇、数字 LDO |
| M1 RF/时钟电 | 3V6/2V5/1P3/1V65 等预调与 LDO；3V3_SSD=`TPS62916` |
| M2 时钟 | OCXO、AD9545、AD9528、VCXO、9FGV 等 |
| M3 MPSoC | XAZU4EV、PS/PL 电源去耦、MIO |
| M4 ADRV 数字/RF | SPI/JESD/SYNC；巴伦/π/TCCH/100pF；GPPO |
| M5 外设 | 屏、按键、灯、风扇、RTC、IMU、GNSS、B2B、M.2、TF |

### 3.3 数据面关键接口

| 接口 | 实现 | 门禁 |
|---|---|---|
| JESD204B | GTH 4TX+4RX ↔ 9009 SERDIN/SERDOUT | 高速铜 NO-GO；F30 内部 100Ω 纸面有 |
| LPDDR4 | PS DDR，×32 单 rank | F25-SI；UG583 |
| USB3 | PS-GTR + HD3SS3212 正反插 | S5 OPEN |
| PCIe Gen2 ×2 | M.2 2230 | PERST 时序契约 F12 |
| Display QSPI | HP bank 64 @1.8 V → 33P FPC | F05 动态 OPEN |
| 调试 | TC2050（JTAG+UART0） | F14=LABEL |

---

## 4. 器件选型总表

> 供应维：**已冻结关闭**（`supply-freeze-confirmation-2026-10-23.md`）。下表为**电气/功能选型**，非供应评估。

### 4.1 核心与存储

| 功能 | MPN | 备注 / 替代 |
|---|---|---|
| MPSoC | `XAZU4EV-1SFVC784Q` | 焊盘可预留 `XAZU5EV-SFVC784`；GTH 仍 4 |
| LPDDR4 | `MT53D512M32D2DS-053 AUT:D`（D9WRW） | EOL 本批装机豁免；量产替代另备忘 |
| QSPI NOR | Micron `MT25QU01GBBB8E12-0AUT`（RW320）×2 | dual-parallel x8 = 256 MB |
| RF 收发 | `ADRV9009BBCZ` | 196-ball CSP_BGA |

### 4.2 时钟

| 功能 | MPN | 备注 |
|---|---|---|
| 系统驯服 | `AD9545` + OCXO `ROM1490X` 38.88 MHz | GNSS PPS→REFB；铷钟→REFA/REFAA |
| JESD 时钟 | `AD9528BCPZ` + VCXO `CVHD-950X-122.880` | DEV_CLK 245.76；LVDS 3.5 mA |
| PS_REF_CLK | YXC `OT201633.3333MJBA4SL`（现行） | F04 边沿风险：球端 vs DS925 |

### 4.3 电源与入口保护

| 功能 | MPN | 备注 |
|---|---|---|
| PD 控制器 | `TPS25730D` ×2 | strap 1/5/3/1；9–15 V / 3 A |
| eFuse | `TPS259474L` | UVLO/OVLO/5 A |
| 数字多路 | `TPS65400-Q1` | Vin 4.5–18 → 禁 20 V PDO |
| 核电 | `MPM3860GQW-Z`（VCCINT）+ `TPS82085` ×多 | 原 LP87524 已撤 |
| 3V3_SSD | **`TPS62916`**（原 62913，余量不足已改） | `power-margin-decouple-audit-2026-10-24.md` |
| RF 预调/LDO | TPS62913/16、ADP1763、ADM7154、NCV59744 等 | 见电源预算 |
| F24 VBUS TVS | **`TVS1800DRVR`**（D0101/D0102） | 锁料 A |
| F24 FET | **`SQJQ980EL`**（Q0110，80 V PowerPAK dual） | 替换 SQJQ900E 路径 |
| Nano-Fit TVS | **`SMAJ24CA` KEEP**（D0113） | — |
| VIN TVS | `TVS2200DRVR` KEEP（D0112） | — |

### 4.4 RF 前端无源（已冻器件，π 值未冻）

| 功能 | MPN | 状态 |
|---|---|---|
| 巴伦 | `TCM1-83X+` | 已冻 |
| 隔直 | Murata **100 pF** | 已冻；F29 板级 OPEN |
| 扼流 | `TCCH-80+` | 已冻（替代旧 43 nH）；F28 板级 OPEN |
| 匹配 π | 0 Ω / DNP | 成板后填 A1/A2 |
| 射频座 | `GPPO-JHD12` ×8（第二货源 JL-SSMP-JHD02B） | 边沿分配见 floorplan |

### 4.5 人机 / 连接器 / 监管

| 功能 | MPN | 状态 |
|---|---|---|
| 监管 MCU | `STM32G071EBY6TR` WLCSP-25 | SCOPE=SUPERVISOR_THERMAL |
| AON LDO | `TPS70918DBVR` | 1V8_AON |
| POR | `TPS3808G01DBVR` | PS_POR_B |
| 开关机 | `STM6601CM2D` + eFuse | 不经 CPU |
| RTC | `RV-3028-C7` + `ML414H` | — |
| 屏偏置 | `SGM3833B` | EOL 本批豁免 |
| 屏 FPC | JST `33FXZT-SM1-GAN-TF`（J1201） | F02 COND |
| 风扇座 | ACES `50207-00471-001`（J1202） | F03 COND |
| 风扇 | 台达 `KDB0305HA3-00` | 30×30×3.4 |
| 按键 | ALPS `SKRTLAE010` ×3 | — |
| RGB | `SK6805-1515`（5 V） | 需电平转换 |
| B2B | Hirose `FX23L-60S-0.5SV` ×2 | 冷插 F15 |
| 调试 | TC2050-IDC-NL | F14 专用 |
| IMU | `ISM330DHCXTR` | 不用库存 MPU |
| GNSS | ZED-F9P | — |
| Type-C | JAE `DX07S024XJ1R1100` 等候选 | 核沉板高度 |

更全库存映射：`current-bom-min-system-map.md`；源表 `current_bom.xlsx`。

---

## 5. 分模块设计

### 5.1 电源与入口保护（F24）

**架构要点**（`power-architecture-2026-09-22.md`）：

- 双 Type-C PD 电源对称 OR（最高电压者胜）；**不做双口功率求和**。
- Min 9 V strap → 笔记本 5 V 口自然不取电，退化为数据口。
- Nano-Fit：`LTC4368-2` + `LM74700` + 背靠背 FET 路径（历史 SQJQ900E；产品 FET 锁为 SQJQ980EL）。

**F24=A 冻结（2026-10-23）**：

| 位号 | 器件 | 状态 |
|---|---|---|
| D0101/D0102 | TVS1800DRVR | 文本已改；TRIAL stub |
| Q0110 | SQJQ980EL | PAD 纸面 COND PASS（bot 2026-10-26） |
| D0113 | SMAJ24CA KEEP | TRIAL stub |
| D0112 | TVS2200 KEEP | — |

**仍 OPEN：** UIS/脉冲台架；入口大电流最终铜；Fei 目视 PAD 无镜像。TRIAL 12 处厚焊盘缝合 ≠ GO（`ls-f24-trial-route-2026-10-26.md`）。

### 5.2 MPSoC / 存储 / 高速

- 数字岛参考 TE0820 / `mpsoc-pdn-layout-2026-10-10.md`。
- 去耦：2026-10-24 按手册基线 **×1.2**（p05/p09/p04/p07）。
- PSINTFP 余量约 **16.7%**：完整 HDL+PDM 后若 >2.7 A 需第二颗 82085 或升额。
- JESD：板载 **4 GTH**；官方 profile RX2+ORx2+TX4 占满；**8-lane 需更大 MPSoC / 产品 spin**。
- F25-SI：S1=**CLOSE**；S2–S6 未满足 → 整体仍 **BLOCKED**；高速铜 NO-GO。

### 5.3 ADRV9009 RF 前端

- 拓扑：巴伦 TCM1-83X+、100 pF、TCCH-80+、π 占位、GPPO 出板。
- 首测：A1/A2 主验收 + B 点测；π 不填终值。
- 2026-10-26：RF 近端 stub **19** 段 TRIAL；**无**天线长走线、无整面覆铜。
- F01 仿真：低成本路径 ADI + scikit-rf（`f01-sim-software-estimate-2026-10-26.md`）。

### 5.4 时钟 / SYNC（F06）

- 树：OCXO→AD9545→AD9528(+VCXO)→DEV_CLK/SYSREF/GTH 参考。
- F06 Path=**PROBE**：禁止盲目 AC 耦合；FAIL 才上 LVDS buffer。
- 原理图 TP0962–65 已加；**PCB 靠 U0901 SYNCIN 仍 OPEN**（确认包授权试放）。
- SYNCIN 最终铜 **NO-GO**。

### 5.5 人机与显示（F05）

- 面板 QSPI @ 目标 40 MHz；DC/IBIS 静态 PASS；动态过冲/建立保持 OPEN。
- 试布：短连 + stub（`f05-display-trial-route-2026-10-26.md`）；端到端待 CY/走廊。
- 链 F02 客户图（FPC 长/补强）。

### 5.6 连接器（F02 / F03）

| 座 | PN | 纸面 | 仍缺 |
|---|---|---|---|
| J1201 | 33FXZT-SM1-GAN-TF | 官方 2D/STEP 已归档；bot 尺寸核验 | 1:1 插合照；pin1↔FPC 同侧签字 |
| J1202 | 50207-00471-001 | 同上 | MP 0.7 vs 推荐 1.2 是否加宽 |

归档：`f02-f03-connector-archive-2026-10-23.md`。供应冻结 **≠** 本项关闭。

### 5.7 监督 MCU + 热（F13）

| 项 | 冻结值 |
|---|---|
| SCOPE | **SUPERVISOR_THERMAL**（非逐轨时序器；硬接线 sequencer 保留） |
| 热控 | **MCU_PID**：冷 OFF / 热 ON+PID-PWM；I2C 至 MPSoC |
| FAILSAFE | **FULL** |
| 引脚 | WLCSP-25 GPIO 20/20 满配 ENOUGH；若 MCU 管逐轨 EN/PG 则 SHORT |
| Cond.GO | 可行性 Cond.GO；契约 SIGNED；**0% PWM 真停仍首板验证** |

固件实施清单（无代码）：`f13-firmware-impl-checklist-2026-10-26.md`。

### 5.8 调试口（F14）

- **F14=LABEL**：TC2050 **专用**标签；禁止标准 Cortex GNDDetect 与外部 UART 同时接。
- 丝印三行定稿已写入 stub；PCB 文字层落地跟踪。

### 5.9 B2B 插拔（F15）

- **F15=COLD**：仅冷插拔；扩展板 **不得反供**；HOT 仅改版备忘 `f15-hotplug-delta-plan-2026-10-24.md`。
- 丝印：COLD / NO LIVE / NO BACKFEED。

### 5.10 叠层与 SI（F25）

见第 6 章。F25-SI 开门条件：

| ID | 条件 | 现状 |
|---|---|---|
| S1 | 板厂叠层/阻抗书面回签 | **CLOSE**（2026-10-30 企微文字；Fei 明示 CLOSE） |
| S2 | 高速走廊规则进 PCB | 部分预算；铜 0 |
| S3 | LPDDR UG583 + 仿真/抽测计划 | OPEN |
| S4 | F06 关闭或风险接受 + 4 GTH 映射 | F06 OPEN；GTH 已冻 |
| S5 | USB3/PCIe 约束 | OPEN |
| S6 | Fei 明示铜 GO | OPEN |

---

## 6. PCB / 机械 / 叠层与工艺

### 6.1 板框与分区

| 项 | 值 |
|---|---|
| 板框 | **82 × 96 mm**（射频边 82、深 96） |
| 叠层结构号 | **`JLCH101611Y1-2116`**（一阶 HDI Y1） |
| 成品厚 | 标称 **1.55 mm** ±10% |
| 铜厚 | 外/内 **1 oz** |
| 最小线宽线距 | **3.5 / 3.5 mil**（避免难度费） |
| 表面处理意向 | ENIG 2u″（交厂勾选；回签包） |
| 旧询价板框 | ~~140×68~~ **已作废** |

分区：射频岛 y<30 mm；数字岛高度集成；FX23L/M.2/TF/F9P 背面；HMI 在人机边。详见 `board-outline-floorplan-2026-10-10.md`。

### 6.2 阻抗目标（§6.2 / F25 回签包）

| netclass | 目标 | 层 | 线宽/线距 (mil) |
|---|---|---|---|
| RF_50 | 50 Ω 单端 | L1 | 7.0 |
| JESD_100 | 100 Ω 差分 | L3 | 3.7 / 10 / 3.7 |
| USB3_90 | 90 Ω | L3 | 4.0 / 6 / 4.0 |
| PCIE_85 | 85 Ω | L3 | 4.7 / 6 / 4.7 |
| LPDDR4 DQ/CA L5 | 39 Ω | L5 | 6.3 |
| LPDDR4 DQS/CK L5 | 76 Ω | L5 | 5.4 / 6 / 5.4 |
| LPDDR4 DQ/CA L8 | 39 Ω | L8 | 7.0 |
| LPDDR4 DQS/CK L8 | 76 Ω | L8 | 6.0 / 6 / 6.0 |

**注意：** 嘉立创对 <50 Ω 按 **±5 Ω**（39→34–44），不能特批 ±10%；**S1 回签 ≠ SI CLOSE**。

### 6.3 2026-10-26 TRIAL 进度（未抬门禁）

| 项 | 结果 | 门禁 |
|---|---|---|
| LS 低速 | 25 ROUTED + 4 VIA；soft courtyard 轻推 18 | COND 试布 |
| F24 | 12 TRIAL stubs/stitches | **≠ 铜 GO**；UIS OPEN |
| 电源岛 | SW→L→Cout 约 8+4 | **≠ freeze GO** |
| RF | 近端 stub 19 | **≠ RF GO** |
| 高速整段 | **SKIP**（S1 CLOSE；等 S2–S6） | NO-GO |

纪要：`ls-f24-trial-route-2026-10-26.md`、`rf-power-hs-trial-fanout-2026-10-26.md`、`cy-relayout-pass1/2/3-2026-10-26.md`。

### 6.4 板厂回签包（可交厂）

附件路径（仓库 / 本机 `docs/specs/`）：

- `stackup-impedance-10l-2026-09-22.md` §6
- `jlcpcb-fab-reply-2026-09-23.md`
- `out-mech-stackup-paper-status-2026-10-24.md`
- `f25-si-fab-stackup-impedance-signoff-pack-2026-10-26.md`
- `f25-si-blocked-checklist-2026-10-24.md`

厂方六条已回（企微）；**F25-SI S1 = CLOSE**（仍非高速铜 GO）。

---

## 7. 固件 / HDL / Bring-up 契约与验证

### 7.1 首板验收顺序（F12 SIGNED）

1. 空载电源 / `SYS_PG` / `PS_POR_B`
2. SoC + QSPI（FSBL）
3. DDR
4. AD9545 → AD9528 **双环锁定**（STATUS0）
5. 释放 ADRV9009 `RESET_B` → Talise CLKPLL
6. JESD 三链（RF 单音可后贴）

**硬约束摘要：** `osc_in_diff_en=0`；未锁钟不得放 9009 RESET；`POR_MR_N` 开漏；M.2 距 3V3_SSD ≥100 ms 才释 PERST；B2B 冷插；TC2050 专用；风扇不以 0% 作停转假设（首板验）。

出处：`firmware-bringup-contract-2026-10-23.md`。

### 7.2 HDL

- 现有：`firmware/hdl/` 下 **pin/power 验证工程**（含 jesd204_phy 类），**≠** 产品 ADI 全链。
- `JESD_4LANE_FREEZE`（2026-10-24）：4 GTH 预算已冻。
- F07：产品 HDL 导入后跑 PDM/XPE；指针 `f07-pdm-xpe-pointer-2026-10-24.md` / `hdl-jesd-200mhz-pointer-2026-10-23.md`。
- F12 代码实现：**待硬件完全确认后再开发**（确认包 1.14）。

### 7.3 验证 Checklist（记录状态，截至报告日）

| 项 | done? |
|---|---|
| F01 频段契约冻结 | 是 |
| F12 书面审签 | 是 |
| F13–F15 契约冻结 | 是 |
| F30 DIFF_TERM 纸面证据 | 是 |
| F24 锁料+原理图文本 | 是 |
| F24 UIS 台架 | 否 |
| F25-SI S1 厂签 | **CLOSE**（企微依据；PDF 按 Fei 暂缓） |
| F06 球端示波 P3–P5 | 否 |
| F02/F03 插合+pin1 签字 | 否 |
| 产品 HDL + F07 PDM | 否 |
| Placement freeze / 发板 | 否 |

---

## 8. 设计与门禁流程

### 8.1 推荐流程（Steps）

1. **需求/应用冻结** — 完成：定位、RF、JESD 4-lane、F12–F15、供应门。
2. **原理图生成与审计** — 完成主干；F24 文本已改；持续 DRC/conncheck。
3. **纸面评估矩阵** — F01–F30 盘点（`evaluation-completion-matrix`）。
4. **受限低速 / 探点 / TRIAL 扇出** — 进行中（确认包授权）；**不抬铜 GO**。
5. **板厂叠层阻抗书面回签（S1）** — **CLOSE**（2026-10-30 企微文字 + Fei 明示 CLOSE；PDF 备份暂缓）。
6. **UIS / F06 / F28–F29 / F25-PWR 证据** — 实验室与仿真。
7. **Fei 明示分项铜 GO** — 入口 / RF / 高速 / 电源岛分别放行。
8. **Placement freeze → 发板** — 当前 **NO-GO**。
9. **首板 bring-up** — 按 F12 顺序 + F13 0% 停转等。

### 8.2 当前卡点（Top）

1. 入口大电流铜 — PAD 目视 + UIS  
2. RF 最终铜 — 板级仿真 + VNA/EVM + π  
3. 高速铜 — F25-SI S2–S6（S1 已 CLOSE）  
4. 电源岛 freeze — F25-PWR  
5. F02/F03 机械签字 — 挡 placement freeze  
6. 产品 HDL — 挡 F07 与正式 JESD bring-up 声称  

---

## 9. 开放项与风险；专家重点审题

### 9.1 按阻塞等级

| 等级 | 项 |
|---|---|
| **挡发板/铜 GO** | F24 UIS；F25-SI；RF F28/F29；电源 F25-PWR；F06 SYNCIN；placement |
| **挡量产释放/freeze** | F02/F03 插合与 pin1；壳体 STEP/风道 |
| **挡 bring-up 闭环声称** | F12 §3 示波；F13 0% 真停；产品 HDL |
| **残余工程风险** | PSINTFP 16.7%；SSD 峰流首板；39 Ω 厂规 ±5 Ω vs UG583 ±10% |
| **已关不重开** | 供应门；F01 频段契约；F08–F11；F30 I/O 属性；F13–F15 契约本身 |

### 9.2 建议专家重点审的问题

1. **4 GTH / JESD_4LANE_FREEZE** 是否满足产品性能边界？8-lane spin 时机？  
2. **F24=A** TVS1800 + SQJQ980EL 相对 TPS25730 28 V / 浪涌能量裕量是否足够？UIS 判据是否完备？  
3. **硬禁 20 V PDO** 与双口 PD 用户场景是否可接受？  
4. **A1/A2 π=0Ω/DNP 首装** 策略 vs 宽带 75 MHz–6 GHz 宣称边界是否清晰？  
5. **39 Ω LPDDR** 在嘉立创 ±5 Ω 规则下 SI 风险接受度？  
6. **G071 仅 SUPERVISOR_THERMAL** 是否满足风扇失效安全降档？  
7. **F15 仅冷插** 是否满足扩展板产品场景？  
8. **TRIAL 布线** 是否被误读为可发板？流程门禁是否需更强签署？  
9. **EOL 本批**（D9WRW、SGM3833）量产替代计划是否需在评审纪要中强制登记？  
10. **F04 PS_REF_CLK** 边沿风险：坚持首板测还是预先 SWAP？  

---

## 10. 附录

### 10.1 关键文档索引（`docs/specs/`）

| 文档 | 用途 |
|---|---|
| `application-freeze-table-2026-10-23.md` | 应用冻结总表 |
| `evaluation-completion-matrix-2026-10-23.md` | F01–F30 矩阵 |
| `blocked-items-handling-2026-10-25.md` | 纸面关不掉项 |
| `remaining-open-sweep-2026-10-24.md` | 剩余开放总表 |
| `fei-confirmation-package-2026-10-26.md` | 试布授权边界 |
| `supply-freeze-confirmation-2026-10-23.md` | 供应门 CLOSED |
| `minimum-system-hardware-framework.md` | 最小系统框架 |
| `handheld-terminal-min-system.md` | 产品外设与速查 |
| `power-architecture-2026-09-22.md` | 电源架构 |
| `power-margin-decouple-audit-2026-10-24.md` | 余量与去耦×1.2 |
| `stackup-impedance-10l-2026-09-22.md` | 叠层阻抗 §6 |
| `jlcpcb-fab-reply-2026-09-23.md` | 板厂答复 |
| `f25-si-fab-stackup-impedance-signoff-pack-2026-10-26.md` | 交厂回签包 |
| `f25-si-blocked-checklist-2026-10-24.md` | SI 开门条件 |
| `firmware-bringup-contract-2026-10-23.md` | F12 契约 |
| `board-outline-floorplan-2026-10-10.md` | 板框坐标 |
| `ls-f24-trial-route-2026-10-26.md` | LS+F24 TRIAL |
| `rf-power-hs-trial-fanout-2026-10-26.md` | RF/电源 TRIAL |
| `current-bom-min-system-map.md` | BOM 抽料映射 |
| `schematic-hierarchy-2026-10-09.md` | 原理图层级 |

GitHub raw 示例（需权限）：`https://github.com/sfpascal/pascal-sdr-platform/blob/main/docs/specs/<name>.md`

### 10.2 缩写表

| 缩写 | 含义 |
|---|---|
| MPSoC | Multi-Processor System-on-Chip（XAZU4EV） |
| JESD | JESD204B 高速串行接口 |
| GTH | UltraScale+ PL 收发器 |
| PD | USB Power Delivery |
| UIS | Unclamped Inductive Switching（FET 浪涌能力） |
| TRIAL | 受限试布草稿，**≠ GO** |
| COND | Conditional（有条件通过/推进） |
| NO-GO | 禁止冻结/发板/宣称通过 |
| PDM/XPE | Xilinx Power Design Manager / XPE |
| B2B | Board-to-Board（FX23L） |
| GPPO | 板端超小同轴座 |

### 10.3 变更记录

| 日期 | 版本 | 说明 |
|---|---|---|
| 2026-10-28 | v1.0 | 专家评审稿：汇总冻结表、矩阵、确认包、TRIAL、回签包与记忆中的产品冻结；不发明新决策 |

### 10.4 已知资料缺口（未编造填补）

1. 本报告**未**重新打开完整 `current_bom.xlsx` 逐行 BOM（以 map/冻结表为准）。  
2. 原理图 PDF / 完整 netlist 未全文重读；层级以 hierarchy 与框架为准。  
3. F25-SI S1 已 **CLOSE**（企微依据；PDF 备份按 Fei 暂缓）。  
4. 2026-10-26 PCB TRIAL **可能未 push** 至 GitHub `7ba1bbad`；以本机 `docs/specs/*trial*` 与 KiCad 工程为准。  
5. 壳体完整 STEP / 风道签字文件：OUT 仍 OPEN。  
6. 部分历史 MD 存在编码损坏字符；解读时以可辨字段与交叉引用为准。  

---

*本报告供专家评审。铜门禁与供应门状态以冻结表及确认包为准；任何「试布完成」叙述均不构成发板授权。*

---

## 附录 A — F25-SI 板厂回签更新（2026-10-30 Asia/Shanghai）

> 详见独立归档：[f25-si-jlcpcb-signoff-2026-10-30.md](f25-si-jlcpcb-signoff-2026-10-30.md)。本附录仅同步门禁，不重写全文。

| 项 | 原状态（报告正文） | 2026-10-30 |
|---|---|---|
| F25-SI S1 | 材料包已齐；PDF 回签未到 | **CLOSE**（嘉立创六条；依据=企微；Fei 明示 CLOSE；PDF 暂缓） |
| 高速 / RF / 入口铜 | NO-GO | **仍 NO-GO**（零放行） |
| 39 Ω | 厂规 ±5 Ω 预期 | **确认**：≥50 Ω ±10%、&lt;50 Ω ±5 Ω，**不能特殊管控** |
| 盲孔钻径 | 0.125 mm | **OK**（离散允许 0.075/0.1/0.125/0.15） |
| 叠孔 | 待书面 | **可做**；盲埋铜厚 **仅 1OZ**；&lt;3.5/3.5 mil 加难度费 → 设计锁 **≥3.5/3.5** |
| OUT 板厂回签 | OPEN | **CLOSE**（同 S1）；壳体 STEP/风道仍 OPEN |

**S1 CLOSE 已生效（2026-10-30）：** 企微文字 + Fei「按企微依据标 CLOSE」。可选：PDF/截图备份；设计锁 1OZ + ≥3.5/3.5 mil 仍须遵守。**高速/RF/入口铜仍 NO-GO。**

