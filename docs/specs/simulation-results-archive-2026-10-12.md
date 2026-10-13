# 仿真结果回溯档案（2026-10-12）

- 日期：2026-10-12（本档整理于 2026-10-13）
- 目的：把本轮全部仿真输入、复现命令、数值结果、门禁结论和原始产物路径收成一份，便于日后对照审计与整改
- 性质：**拓扑筛选 / 静态边界**；不是最终匹配签核或眼图签核
- 关联整改：[`pcb-remediation-plan-2026-10-12.md`](pcb-remediation-plan-2026-10-12.md) 的 F28/F29/F05/F06

---

## 0. 总览

| 项 | 审计编号 | 脚本 | 详细报告 | 原始输出（不入库） | 结论 | PCB 边界 |
|---|---|---|---|---|---|---|
| TX 偏置扼流 43 nH | F28 / D05 | `hardware/si/rf_frontend_sweep.py` | [`rf-frontend-simulation-2026-10-12.md`](rf-frontend-simulation-2026-10-12.md) | `D:\sim\runs\rf_frontend_sweep\` | **FAIL** | 射频区不得冻结器件值与最终铜 |
| TX/RX 串联隔直 | F29 / D06 | 同上 | 同上 | 同上 | 18 pF **FAIL**；2026-10-13 已改 100 pF，**未签核** | 射频区仍不得冻结最终铜 |
| RM67162 QSPI DC | F05 / E04 | `hardware/si/interface_dc_margin.py` | [`interface-margin-simulation-2026-10-12.md`](interface-margin-simulation-2026-10-12.md) | `D:\sim\runs\interface_dc_margin\` | **DC PASS**；40 MHz 动态 OPEN | 不加电平转换器；动态证据前不冻结屏线铜 |
| FPGA LVDS→SYNCIN | F06 / E05 | 同上 | 同上 | 同上 | **OPEN**（独立最坏 −52 mV） | SYNCIN 区最终铜 NO-GO；不加外部 100 Ω |

一键复现：

```powershell
D:\sim\venv\Scripts\python.exe hardware\si\check_env.py
D:\sim\venv\Scripts\python.exe hardware\si\rf_frontend_sweep.py
D:\sim\venv\Scripts\python.exe hardware\si\interface_dc_margin.py
```

环境：`D:\sim\venv`（scikit-rf / numpy / matplotlib）；模型与运行产物在 `D:\sim\`，不入库。说明见 `hardware/si/README.md`。

---

## 1. F28 / F29 — 射频前端扫频

### 1.1 输入资产

| 资产 | 路径 | 用途 / 限制 |
|---|---|---|
| ADRV9009 TX 端口 | `hardware/imports/.../s-parameters/TX_Z_Packaged_Model.s1p` | 差分一端口；0–6 GHz、125 MHz 步进；**无原生 75 MHz 点**（脚本对数插值） |
| Murata 43 nH NG | `D:\sim\models\murata_lqw18an\LQW18AN43NG00.s2p` | 官方包；20 ℃、小信号、无 DC bias |
| Murata 43 nH NJ | `D:\sim\models\murata_lqw18an\LQW18AN43NJ00.s2p` | 对照；本轮典型曲线与 NG 相同 |
| TCM1-83X+ | Mini-Circuits 性能表标量插损 | **无复数 S2P**；只估插损 |
| 隔直电容 | 理想 18/47/100/220/1000 pF | **无** 0402 ESL/ESR/SRF |
| 本板装料 | `p10.py` = `LQW18AN43NG00D`；锁料 C113126 | NJ 仅评估对照，非首装 |

### 1.2 模型假设（写入 `summary.json`）

1. 理想 1:1 巴伦把 50 Ω 单端负载折成 50 Ω 差分。
2. 两腿 choke 到 AC 地，差分等效 `2 × Z_L`。
3. TX 路径 = 理想串联 C + 实测 choke 差分并联；RX 路径 = 仅串联 C（无 TX choke）。
4. 省略 π 位、PCB、焊盘、GPPO、温度角、约 200 mA 偏置。

### 1.3 F28 结果 — 43 nH 扼流

判据：`|2 × Z_L| ≥ 150 Ω`（3×50 Ω）。首次达标约 **277 MHz**；典型 SRF 翻转约 **4.55 GHz**（手册 SRF min ≈ 2.7 GHz）。

| 频率 | 单腿 `ZL`（NG） | 差分 `|2×ZL|` | 150 Ω | 性质 |
|---:|---:|---:|---|---|
| 75 MHz | `0.72 + j20.63 Ω` | **41.29 Ω** | **FAIL** | 感性 |
| 100 MHz | `0.86 + j27.39 Ω` | 54.80 Ω | FAIL | 感性 |
| 400 MHz | `1.87 + j108.57 Ω` | 217.17 Ω | PASS | 感性 |
| 1 GHz | `4.47 + j280.27 Ω` | 560.60 Ω | PASS | 感性 |
| 3 GHz | `55.19 + j1361.47 Ω` | 2725.18 Ω | PASS（典型） | 感性 |
| 6 GHz | `253.29 − j1819.35 Ω` | 3673.80 Ω | 幅值过但不可按电感签核 | **容性** |

理想 choke 边界（差分 `|2×jωL|`，仅量级参考；频率序 75/100/400/1000/3000/6000 MHz）：

| L | 75 MHz | 100 MHz | 备注 |
|---:|---:|---:|---|
| 100 nH | 94.2 Ω | 125.7 Ω | 75 MHz 仍不足 |
| 160 nH | 150.8 Ω | 201.1 Ω | 刚好摸到 150 Ω，**不能**据此直接换料 |
| 220 nH | 207.3 Ω | 276.5 Ω | 低频余量更大，SRF 未验证 |
| 330 nH | 311.0 Ω | 414.7 Ω | 同上 |

**F28 = FAIL。** 380 mA 额定不替代 RF 阻抗判据。

### 1.4 F29 结果 — 18 pF 隔直

75 MHz 时 18 pF 容抗 ≈ **117.9 Ω**。

| 电容 | TX@75（含 choke） | TX+巴伦≈1.63 dB | RX@75（仅 C） | TX@100 | 判断 |
|---:|---:|---:|---:|---:|---|
| **18 pF（现装）** | **5.48 dB** | **7.10 dB** | **3.78 dB** | 2.81 dB | **TX/RX FAIL** |
| 47 pF | 1.41 dB | 3.04 dB | 0.81 dB | 0.59 dB | 候选，TX 仍偏高 |
| 100 pF | 1.03 dB | 2.66 dB | 0.19 dB | 0.57 dB | **TX 本模型最优候选** |
| 220 pF | 1.19 dB | 2.82 dB | 0.04 dB | 0.72 dB | **RX 候选**；TX 非最优 |
| 1000 pF | 1.41 dB | 3.04 dB | <0.01 dB | 0.87 dB | RX 理想低损，SRF 未覆盖 |

**F29 = FAIL。** 未改 `p10.py` 终值；候选须等 C0G 官方 S2P。

### 1.5 整改路径（仿真后建议，未实施）

| 方案 | 方向 | 建议 |
|---|---|---|
| A | 最低频率抬到约 300 MHz | 仅产品允许时 |
| B | 分频段装料 | **优先评估** |
| C | 多级宽带 bias-tee | 预留布局后仿真 |
| D | 宽带 choke / 专用 bias-tee | 器件调研 |
| E | 单颗约 160 nH 替换 | **不直接实施** |

### 1.6 原始产物

| 文件 | 内容 |
|---|---|
| `D:\sim\runs\rf_frontend_sweep\summary.json` | 全频点数值 |
| `D:\sim\runs\rf_frontend_sweep\rf_frontend_sweep.png` | choke 阻抗曲线 + 串联 C 路径损耗 |

---

## 2. F05 / F06 — 接口静态裕量

### 2.1 输入资产

| 资产 | 路径 / 依据 |
|---|---|
| AMD LVCMOS18 IBIS | `D:\AMDDesignTools\2025.2\...\ibis\zynquplus.ibs` → `HP_LVCMOS18_S_12` |
| AMD LVDS 数据手册 | DS925 Rev. 1.30：`VOCM=1.000/1.250/1.425 V`，`VODIFF=247/350/454 mV`，`RT=100 Ω`，`PRE_EMPHASIS=FALSE` |
| RM67162 | Rev.0.5：VIH≥0.8×VDDI，VIL≤0.2×VDDI，Iin±1 µA |
| ADRV9009 SYNCIN | Rev.B Table 2：每脚 0.825–1.675 V；差分阈值 ±100 mV；**内部 100 Ω** |
| 本板拓扑 | bank 64 / 65 与面板 IOVCC 共 `1.8V_DIG`；SYNCIN 无外部 100 Ω |

### 2.2 F05 — RM67162 QSPI DC

旧审计用 8 mA 保证 VOH≈1.35 V 对固定 VIH=1.44 V（约 −90 mV），忽略共轨与 ±1 µA 负载。本轮按共轨 + IBIS I/V：

| VCCO | 负载 | VOH | VIH | 高裕量 | VOL | VIL | 低裕量 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.71 V min | 1 µA | 1.7099 V | 1.368 V | **+342 mV** | ≈0 V | 0.342 V | **+342 mV** |
| 1.71 V min | 1 mA | 1.6819 V | 1.368 V | **+314 mV** | 0.031 V | 0.342 V | **+311 mV** |
| 1.80 V typ | 1 µA | 1.800 V | 1.440 V | +360 mV | ≈0 V | 0.360 V | +360 mV |
| 1.89 V max | 1 µA | 1.890 V | 1.512 V | +378 mV | ≈0 V | 0.378 V | +378 mV |

TE → FPGA（1.71 V、面板 1 mA）：高 **+198 mV**，低 **+288 mV**。

**F05 DC = PASS，不加转换器。** 仍 OPEN：面板无 IBIS/Cin、40 MHz、FPC、XDC 显式 `DRIVE`、首板波形。

### 2.3 F06 — LVDS → SYNCIN

ADRV9009 内部 100 Ω → **禁止再并联外部 100 Ω**。AMD `HP_LVDS` 含 ISSO，单端 Pullup/Pulldown 静求解无效，本轮只用 DS925 边界：

| 条件 | 低脚 | 高脚 | 相对 0.825–1.675 V | 结果 |
|---|---:|---:|---|---|
| 典型 VOCM=1.25、VOD=350 mV | 1.075 V | 1.425 V | 各 +250 mV | PASS |
| 独立最坏 VOCM(min)−VOD(max)/2 | **0.773 V** | — | **−52 mV** | **OPEN** |
| 独立最坏 VOCM(max)+VOD(max)/2 | — | 1.652 V | +23 mV | 边界紧 |
| 最小差分 247 mV | — | — | 相对 100 mV +147 mV | PASS |

**F06 = OPEN。** 继续直连；关闭需 ISSO 瞬态仿真或台架；失败再考虑 LVDS buffer，禁止盲目 AC 耦合。

### 2.4 原始产物

| 文件 | 内容 |
|---|---|
| `D:\sim\runs\interface_dc_margin\summary.json` | F05 各角负载表 + F06 DS925 边界 |

---

## 3. 与审计 / 准入状态对照

| 文档 | 写回要点 |
|---|---|
| `schematic-audit-2026-10-12.md` | D05/D06 = 失败；E04 = DC 通过 / 动态 OPEN；E05 = OPEN |
| `pcb-start-readiness-2026-10-12.md` | RF NO-GO；屏接口 CONDITIONAL PASS；JESD SYNC 仍 OPEN/MAJOR |
| `pcb-remediation-plan-2026-10-12.md` | §2.2 / §2.4 / §2.5 已挂仿真结论 |
| `.pcba-workflow/circuit-review.md` | F28/F29 proven defect；F05 conditional；F06 open |
| `.pcba-workflow/sourcing-lock.csv` | L1001–L1004 = `LQW18AN43NG00D` / C113126 |

---

## 4. 明确未做（防假 PASS）

| 缺口 | 影响 |
|---|---|
| TCM1-83X+ 复数 S2P | 无相位/回损/群时延签核 |
| 100 pF C0G 与宽带 choke 官方 S2P | 100 pF 只是理想模型首装，不能签核 |
| PCB/焊盘/GPPO/π 位 S 参数 | 无板级通道签核 |
| 200 mA / 温度 / 容差角 | choke 与电容未覆盖 |
| RM67162 IBIS / Cin / FPC | F05 40 MHz 未签核 |
| IBIS 6.x ISSO 瞬态 | F06 独立最坏相关性未证明 |
| 综合后 I/O report（F30） | XDC `DIFF_TERM_ADV=TERM_100` 待证明 |

---

## 5. 建议下一轮（按优先级）

1. **产品决策**：75 MHz–6 GHz 是否要求同一 BOM（决定方案 A/B）。
2. **F28/F29**：取候选 C、宽带 choke、TCM1-83X+ 复数 S，再级联 PCB/GPPO；TX/RX 分列候选。
3. **F06**：ISSO-capable 相关角瞬态或首板测 RX_SYNC/ORX_SYNC。
4. **F05**：布局后 lumped-C 40 MHz + 首板 J1201。XDC 已写 `DRIVE 12`。
5. **F30**：PL 综合后导出三对 LVDS I/O 属性。`LVDS_PRE_EMPHASIS FALSE` 已写入 SYNC 输出。

2026-10-13 已按本档做的调整：四颗实贴隔直改为 100 pF C0G；同系列 100–470 nH 对照后 43 nH 不换；屏输出 `DRIVE 12`；SYNC 输出预加重关闭。F28 仍 FAIL，F29/F05 动态/F06 仍未关闭。不得把 43 nH + 100 pF 冻结为全频段签核值。
