# 电源余量与去耦审计（2026-10-24）

> Fei 要求：器件/电源芯片输出余量 <10% 列出并整改；芯片去耦按手册 ×1.2 增加。  
> 供应门 **CLOSED**；铜入口/RF/高速/电源 freeze **NO-GO** 未变。无 commit。

## 1. 余量定义

`余量% = (I_rated − I_load) / I_rated × 100`。  
阈值取自 [`power-budget-2026-09-25.md`](power-budget-2026-09-25.md) XPE/手册峰值；额定取器件 DS。

## 2. 电源 IC / 主负载余量表

| 轨 / 器件 | I_load（预算） | I_rated | 余量 | 判定 |
|---|---:|---:|---:|---|
| **3V3_SSD / U0304（原 TPS62913）** | NVMe 峰 2.8 A + µSD 0.4 A ≈ **3.2 A**（页注峰 3.29 A） | **3 A** | **≈ −6.7%～6.7%** | **<10% → 已改** |
| VCCINT / MPM3860 | 3.0 A | 6 A | 50% | OK |
| VCC_PSINTFP+DDR / TPS82085 #5 | 2.5 A | 3 A | 16.7% | OK（监视；完整 HDL 后复核） |
| 其余 TPS82085（VCU/MGT/PSINTLP/IO） | ≤0.7 A | 3 A | ≥77% | OK |
| 1P3_RF / TPS62916 U0301 | 最坏 1.54 A（数字独占） | 6 A | ≈74% | OK |
| 1V65_PRE / TPS62913 U0311 → ADP1763 | ANLG 2.07 A | 3 A (62913) / 3 A (1763) | ≈31% | OK |
| 2V5_PRE / TPS62913 U0303 | TX+BB+AD9545 ≈ 1.0 A | 3 A | ≈67% | OK |
| 3V6_PRE / TPS62913 U0302 | CLK 三路 ≈ 0.86 A | 3 A | ≈71% | OK |
| 1.8V_TX / ADM7154 | 0.455 A | 0.6 A | 24% | OK |
| 1.8V_BB / ADM7154 | 0.08 A | 0.6 A | 87% | OK |
| NCV59744 ×4（AD9545 / CLK1 / VCXO / OCXO） | ≤0.455 A | 3 A | ≥85% | OK |
| TPS65400 SW（数字 5V 等） | 预算内 | 通道额定 | ≥10% | OK（见预算 §3） |

### 2.1 <10% 项与整改

| 项 | 问题 | 整改（已写入生成器） | 整改后余量 |
|---|---|---|---|
| **U0304 → 3V3_SSD** | TPS62913 3 A；NVMe+µSD 峰 ≥2.8–3.2 A | **换 `TPS62916QRPYRQ1` 6 A**（BOM 复用 U0301 同料）；分压仍 15.8k/4.99k→3.333 V；L=1 µH MAPI4020；Cout 4×47 µF；f_SW=1 MHz（S-CONF=GND） | (6−3.2)/6 ≈ **47%**（仅 NVMe 2.8 A → 53%） |

页文件：`hardware/kicad/tools/pages/p03.py`（新 `buck62916_ssd`；去掉 U0304 的 TPS62913 S-CONF 电阻）。

## 3. 去耦 ×1.2 增量

策略：以手册/AR39033/UG-1295 已锁颗数为基线，**count → ceil(n×1.2)**（n=1 → 2）。

| 页 | 芯片/域 | 基线 → 现 | 备注 |
|---|---|---|---|
| **p05** | MPSoC AR39033 表（VCCINT / IO / PSINTFP/LP / VCU / PSPLL / 1.8V_DIG） | 各档 ×1.2 ceil（例：VCCINT 4×100µF→5；100nF 5→6；1.8V_DIG 10µF 6→8、100nF 7→9） | 示意区 100nF 同步上调 |
| **p09** | ADRV9009 子域（Fig.437 / UG-1295） | 每域 1×100nF+1×1µF → **2×100nF+2×1µF**；ANLG 10µF→2；VCO 1µF→2；顶栏轨 100nF×2 + 4.7µF×2 | |
| **p04** | AD9545 VDD 逐脚 | 合计 13→**16**（补 15） | |
| **p04** | AD9528 电源脚 | 合计 19→**23**（补 18）；近端 3P3V_CLK1 100nF 4→5 | |
| **p07** | LPDDR4 1.1V / 1.8V_DIG | 10µF 2→3；4.7µF 2→3；100nF 10→12；1.8V 3→4 | |
| p02 / p02b / p03 LDO | 稳压器 Cin/Cout | 已 ≥ DS 推荐（ADM7154 有效 ≥7µF 现 22µF×3 等） | 本轮不强制再加，避免 Cout 上限冲突 |

## 4. 原理图 regen 状态

- `kisch.write`：**原子** `mkstemp` + `os.replace`（已具备）。
- 本轮：生成器已改；若本机无 KiCad 占用则执行 `gen_frame.py --force` 写回：
  - `03_rf_clk_power.kicad_sch`（及层级名以工程为准）
  - `05_mpsoc_core.kicad_sch` / `09_adrv9009.kicad_sch` / `04_clock.kicad_sch` / `07_lpddr4.kicad_sch`
- **请 Fei 在 regen 前退出 KiCad**；若 KiCad 正打开原理图，先关再跑，避免半截文件。

## 5. 残余风险

1. **PSINTFP 16.7%**：完整产品 HDL + PDM/XPE 后若 >2.7 A，需升到第二颗 82085 或换更高额定。  
2. **9 V 档系统功率**：预算已注明 NVMe 峰值需固件限队列；与本轮 IC 改无关。  
3. **去耦为原理图意图**：BGA/9009 扇出与过孔仍靠 PCB；铜 NO-GO 未解。  
4. **SSD 型号未锁**：若实测峰 >3.2 A，6 A 仍够，但电感/Cout 直流偏压需首板复核。  
5. **供应 CLOSED**：U0304 改用已锁 `TPS62916` 同料，不新开供应项。

## 6. 指针

- 预算：[`power-budget-2026-09-25.md`](power-budget-2026-09-25.md)（文内「TPS62913 #3 → 3V3_SSD」历史叙述保留；以本审计 + p03 生成器为准）  
- MPSoC 去耦：[`mpsoc-decoupling-2026-10-10.md`](mpsoc-decoupling-2026-10-10.md)（基线「满足」；本轮在基线上 ×1.2）  
- 总表：[`remaining-open-sweep-2026-10-24.md`](remaining-open-sweep-2026-10-24.md)  
- 矩阵：[`evaluation-completion-matrix-2026-10-23.md`](evaluation-completion-matrix-2026-10-23.md)
