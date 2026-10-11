# 上电 / 掉电时序（2026-10-07）

> **10-10 按最新手册复核**：DS925 在线版 v1.30（2026-07-09）Table 1 推荐电压、PS/PL 上电顺序与本地 v1.17 一致；新增 §3.3 按 DS925 v1.23 Table 11 核对各轨上升时间（0.2–40 ms）；ENSW3 线与补 PG#1（VCU），与 10-09 原理图一致；`TPS720` BIAS 改记为 `PSPLL_BIAS`。

> **状态：硬件链已定（10-07）；10-08 补：`PS_POR_B` 监控器锁 `TPS3808G01DBVR`，SSD 与 OCXO 改为 MIO 门控（默认关），监管 MCU 在 SYS 之前做功率判档（[`supervisor-mcu-2026-10-08.md`](supervisor-mcu-2026-10-08.md)）。** 全部用 EN / PG 硬连线完成，**不依赖 `TPS65400` 的 PMBus 配置**（出厂默认即可用）。器件与编号沿用 [`power-budget-2026-09-25.md`](power-budget-2026-09-25.md) §7；小料见 [`small-parts-lock-2026-10-07.md`](small-parts-lock-2026-10-07.md)。

## 1. 约束来源

| 来源 | 要求 |
|---|---|
| DS925 低功耗域 LPD | `VCC_PSINTLP` → `VCC_PSAUX` / `VCC_PSADC` / `VCC_PSPLL` → `VCCO_PSIO` |
| DS925 全功耗域 FPD | `VCC_PSINTFP`（+ `_DDR`）→ `VCC_PS_MGTRAVCC` / `VCC_PSDDR_PLL` → `VCC_PS_MGTRAVTT` / `VCCO_PSDDR`；LPD 先于或同时于 FPD；`PS_POR_B` 释放前 FPD 须已上电 |
| DS925 PL | `VCCINT` → `VCCINT_IO` / `VCCBRAM` / `VCCINT_VCU` → `VCCAUX` → `VCCO` |
| DS925 GTH | `VCCINT` → `MGTAVCC` → `MGTAVTT` |
| DS925 | PS 与 PL 互相独立；掉电建议逆序（非强制） |
| DS925 v1.23 Table 11 | 每条 MPSoC 电源 0 → 95 % 上升时间 **0.2–40 ms**（§3.3） |
| LPDDR4（JESD209-4） | VDD1 1.8 V 先于（或同时）VDD2 1.1 V |
| ADRV9009 手册 p99 | `VDDD1P3_DIG` 与 `VDDA1P3_*` 先上，再上 `VDDA_3P3`、`VDDA1P8_BB`、`VDDA1P8_TX`、`VDDA1P3_DES/SER`；`VDD_INTERFACE` 任意时刻；电源稳定后再拉 `RESET` |
| `TPS720` | VIN 不得高于 VBIAS：BIAS 接 `PSPLL_BIAS` = 5V_DIG 经 `BAT54J`（D0201）+ 10 µF（10-09 审计），5V_DIG 掉电时 BIAS 由电容托住，晚于 1.8V_DIG（VIN）掉电 |
| M.2 | `PERST#` 在 3.3 V 稳定后保持 ≥ 100 ms |

## 2. 关键引脚限制（决定 PG 上拉怎么接）

| 器件 | 引脚 | 限制 | 来源 |
|---|---|---|---|
| `TPS65400` | ENSW1–4 | 精密阈值 **1.20 V**（1.12–1.28），迟滞 130 mV；内部 **2 µA 上拉到 VDDD**；绝对最大 **VDDD 或 3.6 V** | 手册 §7.1 / §7.5 |
| `TPS65400` | CE | VIH 1.3 V，2 µA 上拉；绝对最大 **3.6 V** | 同上 |
| `TPS65400` | 每路 PG | 出厂默认 SSx 引脚是软启动电容，**单路 PG 要 PMBus 改配置** → 本方案不用；ENSW 置位后有默认 t<sub>ON_DELAY</sub> **5 ms** | §8.3.1 |
| `TPS82085` | EN / PG | EN VIH 1.0 V、低电平时内部 400 kΩ 下拉；PG 开漏、上拉 < 6 V；**0.5 V < VIN < UVLO 时 PG 主动拉低**，VIN ≤ 0.5 V 才高阻 | 手册 §6.5、Table 1 |
| `MPM3860` | PG | 开漏，**绝对最大 4 V**（"All other pins −0.3 to +4 V"）；漏电 ≤ 10 µA | 手册 p3 / p5 |
| `MPM3860` | EN | 阈值 1.23 V，绝对最大 = VIN | 手册 |

**统一做法**：从 5V_DIG 分压出 **`PG_PU` ≈ 3.0 V**（~~10.0 kΩ / 15.0 kΩ~~ **10-08 改 2.00 kΩ / 3.01 kΩ**，源阻 1.2 kΩ，多路 PG 漏电不再压低高电平），所有 PG 网络经 47 kΩ 上拉到 `PG_PU`。这样：
- 5V_DIG 未起时 `PG_PU` = 0，PG 线与节点不会因"下游芯片没电、PG 高阻"而误判为好；
- 高电平 3.0 V，低于 `MPM3860` PG 的 4 V 与 `TPS65400` ENSW 的 VDDD（3.3 V）上限；
- PG 网络直接接 `TPS65400` ENSWx 时，内部 2 µA 上拉与外部 47 kΩ 并存，无冲突。

## 3. 上电链

```
VIN(PD 9–15 V)
 └─ TPS70933 → 3.3V_ALWAYS ─ STM6601（按键 / PSHOLD）
    │                       ─ TPS70918 → 1V8_AON → 监管 MCU（读 PD 合约，功率不足时拉 EN_SYS_N）
      └─ STM6601 EN ─(线与 UVLO 分压 + EN_SYS_N)→ TPS259474L EN → SYS
           └─ TPS259474L PG（PGTH ← SYS 523 k / 100 k，7.48 V）→ SYS_PG（100 kΩ 上拉 3.3V_ALWAYS）
                ├─ TPS65400 CE ; ENSW1 悬空(内部上拉) ──→ ① 5V_DIG
                └─ RC 10 ms → TPS62913 #2 EN ──→ ⑨ 3V6_PRE
① 5V_DIG ─ 分压 PG_PU 3.0 V
   ├─ EN_CORE 分压 → TPS82085 #6 ──→ ② VCC_PSINTLP
   └─ EN_CORE 分压 → MPM3860     ──→ ② VCCINT
② PG#6 ──→ #5 ③ VCC_PSINTFP(+DDR)
   PG_MPM ─→ #7 ③ VCCINT_IO+BRAM ; #1 ③ VCCINT_VCU ; #2 ③ MGTAVCC
③ PG#5 ──→ #4 ④ VCC_PS_MGTRAVCC
   PG#2 ──→ #3 ④ MGTAVTT
④ PG#7 ∧ PG#4 ∧ PG#1（线与，10-09 加 VCU）→ TPS65400 ENSW3 ──→ ⑤ 1.8V_DIG   （PG#6 单独一根网络，只接 #5 EN）
⑤ 1.8V_DIG 分压 → ENSW2 ──→ ⑥ 1.1V（LPDDR4 VDD2 + VCCO_PSDDR）
                 → ENSW4 ──→ ⑥ 3.3V_DIG
⑥ 3.3V_DIG ─ TPS22918（ON ← 1.8V_DIG）→ VCCO_HD_3V3（HD bank 43–46）
SSD_PWR_EN（MIO27，4.7 kΩ 下拉）→ TPS62913 #3 EN ──→ ⑦ 3V3_SSD（仅 M.2；microSD 10-08 改由 3.3V_DIG 供）
⑨ 3V6_PRE PG ─→ TPS62913 #1 EN ──→ 2V5_PRE（10-10 由 2V1 提到 2.5 V）
OCXO_EN（MIO28，4.7 kΩ 下拉）→ NCV59744 3P3V_OCXO EN（FSBL 判档后才预热）
   2V5_PRE PG ─→ NCV59744 1.8V_AD9545 EN
RF_EN（PL GPIO，100 kΩ 下拉）→ TPS62916 EN ──→ ⑩ 1P3_RF → VDDD1P3_DIG
                            → TPS62913 #4 EN ──→ ⑩ 1V65_PRE
⑩ PG_1P3（两颗 PG 线与）─→ ADP1763-1.3 EN ──→ ⑩' VDDA1P3_ANLG
⑩' PG_1P3A（ADP1763 PG）─→ ADM7154 1.8V_TX / 1.8V_BB（→ 磁珠 → VDD_INTERFACE）、NCV59744 3P3V_CLK1（AD9528 + 9009 VDDA_3P3）/ 3P3V_VCXO EN
```

> **10-10 改**（[`adrv9009-supply-noise-2026-10-10.md`](adrv9009-supply-noise-2026-10-10.md)，用户选方案 A）：9009 模拟 1.3 V 加 `ADP1763` 后级，数字 1.3 V 独占 `TPS62916`；1.8V_TX / BB 改 `ADM7154`。DIG 与 1V65 同时起，模拟 1.3 V 在 DIG 之后（DS p99 允许 DIG 先），1.8 / 3.3 V 在模拟 1.3 V 之后。

> **10-08 接口审计更正**（[`io-interface-audit-2026-10-08.md`](io-interface-audit-2026-10-08.md) P2 / P3 / §3 #8 / §4）：
> - 原 ENSW3 = PG#6 ∧ PG#7 ∧ PG#4 与“PG#6 → #5 EN”共节点，#5 要等 PG#4、#4 又要等 PG#5 → **死锁**。改为 ENSW3 = PG#7 ∧ PG#4；PG#4 有效已蕴含 #6、#5 均好。
> - `TPS259474L` 第 4 脚是 PGTH（不是 FLT），不接分压 PG 永不释放；加 SYS → 523 kΩ / 100 kΩ。
> - microSD 卡电与 `TPS2116` VIN2 原挂 `3V3_SSD`，BootROM 阶段无电，SD 启动失效 → 改 3.3V_DIG。
> - 3P3V_VCXO 原跟 3V6 PG 先上电，`RF_EN` 前一直经 VCXO_IN 倒灌未上电的 `AD9528` → 改跟 1P3_RF PG。

### 3.1 各级说明

| 级 | 电源 | 由谁使能 | 满足的约束 |
|---|---|---|---|
| ① | 5V_DIG（SW1） | SYS_PG → CE；ENSW1 悬空 | SYS_PG 上拉 3.3V_ALWAYS ≤ CE 的 3.6 V |
| ② | PSINTLP（#6）、VCCINT（MPM3860） | `EN_CORE`：24.9 kΩ 上拉、10.0 kΩ下拉，`5V_DIG × 10.0/(24.9+10.0)`（5 V 时 1.43 V） | MPM3860 在 5V_DIG ≈ 4.3 V 时开启；#6 VIH ≤ 1.0 V → 不晚于 3.5 V（同时受其 2.4 V UVLO）。PS 与 PL 独立，先后不限 |
| ③ | PSINTFP（#5） | PG#6 | LPD 先于 FPD |
| ③ | INT_IO+BRAM（#7）、VCU（#1）、MGTAVCC（#2） | PG_MPM（`PG_PU` 上拉，≤ 4 V） | VCCINT 先 |
| ④ | PS_MGTRAVCC（#4） | PG#5 | PSINTFP 先 |
| ④ | MGTAVTT（#3） | PG#2 | MGTAVCC 先 |
| ⑤ | 1.8V_DIG（SW3）：PSAUX、PSADC、VCC_PSPLL（`TPS720` 1.2 V）、VCCO_PSIO、PSDDR_PLL、PS_MGTRAVTT（铁氧体）、VCCAUX、VCCO_HP、LPDDR4 VDD1 | **PG#7 ∧ PG#4 ∧ PG#1** 线与直接接 ENSW3（10-08 去掉 PG#6，消除死锁；10-09 加 PG#1） | PSAUX 在 PSINTLP 后；VCCAUX 在 INT_IO/BRAM/**VCU** 后（DS925 PL 顺序）；PS_MGTRAVTT 在 PS_MGTRAVCC 后 |
| ⑥ | 1.1 V（SW2）、3.3V_DIG（SW4） | 1.8V_DIG × 36.5 kΩ / (10.0 + 36.5) kΩ 分压（1.8 V 时 1.41 V），同时接 ENSW2、ENSW4 | 1.8V_DIG 达 1.53 V（阈值上限时 1.63 V）后开启；LPDDR4 VDD2 在 VDD1 后；VCCO_PSDDR 在 PSINTFP 后 |
| ⑥ | VCCO_HD_3V3 | `TPS22918` ON ← 1.8V_DIG，CT 设慢启动 | HD VCCO 在 VCCAUX 后（`pl-bank-plan` §3、§5） |
| ⑦ | 3V3_SSD | **10-08 改**：`SSD_PWR_EN`（MIO27）直驱 `TPS62913` #3 EN（门限 0.97–1.04 V，MIO V<sub>OH</sub> ≥ 1.26 V）；4.7 kΩ 下拉保证 FSBL 前 ≤ 0.31 V（< 0.87 V 关断门限） | FSBL 读 MCU 档位后再开；再拉低 MIO30（`9FGV0241` OE1#，开 M.2 参考钟，10-10），≥100 µs 后且距上电 ≥ 100 ms 释放 M.2 `PERST#`；关 SSD 时先拉 `PERST#`、再停钟、再关电 |
| ⑨ | 3V6_PRE → 2V5_PRE → 时钟 LDO | SYS_PG 经 RC；3V6 PG → 2V5 EN（3P3V_VCXO 10-08 移到 ⑩） | **10-08 改**（LDO 换 `NCV59744`）：1.8V_AD9545 VBIAS 来自 3V6_PRE（10-10 起 1.8V_TX / BB 改 `ADM7154`，无 VBIAS）；3.3 V 三路 VBIAS 来自 `5V_BIAS`（5V_DIG 经磁珠，① 级即有，早于 3V6_PRE 约 10 ms）。两组 VBIAS 都先于各自 VIN |
| ⑨' | 3P3V_OCXO | **10-08 改**：`OCXO_EN`（MIO28）直驱 `NCV59744` EN（V<sub>IH</sub> ≥ 1.1 V / V<sub>IL</sub> ≤ 0.4 V，与 `NCV59748` 相同）；4.7 kΩ 下拉 | 5V_BIAS（VBIAS）与 3V6_PRE（VIN）都远早于 FSBL，VBIAS 先于 EN 成立；OCXO 预热推迟约 1 s，可接受 |
| ⑩ | 1P3_RF（DIG）+ 1V65_PRE → ADP1763 → VDDA1P3_ANLG → 9009 / AD9528 其余轨 | 固件确认 PD 合约后拉 `RF_EN`；PG_1P3 → ADP1763 EN；PG_1P3A → 四颗 LDO EN（10-10） | DIG 先于或同时于模拟 1.3 V；9009 的 1.3 V 先于 3.3 / 1.8 V |

### 3.2 与 DS925 推荐顺序的小偏差（可接受）

| 偏差 | 说明 |
|---|---|
| `VCC_PSAUX` 与 `VCCO_PSIO` 同在 1.8V_DIG，同时上电 | DS925 允许同电压同源的 VCCAUX 与 VCCO 同时上电；TE0820 同做法 |
| `VCC_PS_MGTRAVTT` 与 `VCC_PSDDR_PLL` 同时上电 | 两者都在 1.8V_DIG，PS_MGTRAVCC 已先就绪，满足 FPD 内部"RAVCC 先于 RAVTT" |
| `VCCAUX` 与 `VCCO_HP`（1.8 V）同时上电 | 同上，同电压同源 |

### 3.3 上升时间核对（DS925 v1.23 Table 11：0.2–40 ms，10-10）

| 电源轨 | 稳压器 / 软启动 | 0 → 95 % 估算 | 结论 |
|---|---|---|---|
| VCCINT | `MPM3860`，SS 内置 22 nF + 外接 22 nF，I<sub>SS</sub> 4–8 µA，V<sub>REF</sub> 0.6 V | 约 3–7 ms | PASS |
| PSINTLP / PSINTFP / INT_IO+BRAM / VCU / MGTAVCC / MGTAVTT / PS_MGTRAVCC | `TPS82085` 内置软启动 t<sub>SS</sub> 0.8 ms（到 95 %） | 0.8 ms | PASS |
| 1.8V_DIG 及其磁珠支路（PSAUX、PSADC、VCCAUX、VCCO_PSIO、VCCO_HP、PSDDR_PLL、PS_MGTRAVTT/MGTVCCAUX、VCCADC） | `TPS65400` SW3，SS 15 nF，I<sub>SS</sub> 4.1–7.3 µA | 约 1.2–2.2 ms | PASS |
| VCCO_PSDDR（1.1V） | `TPS65400` SW2，同上 | 约 1.2–2.2 ms | PASS |
| VCC_PSPLL | `TPS72012` 启动 140 µs（C<sub>OUT</sub> 2.2 µF），启动电流限 100 mA + I<sub>LOAD</sub> | 现 C<sub>OUT</sub> 约 113 µF → 约 1.4 ms | PASS；**若删掉 AR39033 加的 100 µF，上升时间回到约 0.14 ms < 0.2 ms**，PDM 复算时此颗不可删 |
| VCCO_HD_3V3 | `TPS22918`，CT 1000 pF（手册 5 V 时 t<sub>R</sub> 2.54 ms） | 约 2 ms | PASS |

## 4. 复位与时钟释放（固件侧）

1. `PS_POR_B`：**10-08 锁 `TPS3808G01DBVR`**。SENSE 经 140 kΩ / 100 kΩ 监测 1.1 V（PS 链最后一级，门限 0.972 V），CT 悬空 20 ms，VDD 接 3.3V_ALWAYS，RESET 10 kΩ 上拉 1.8V_DIG；`MR` 接监管 MCU 的 `POR_MR_N`。**PA1 必须配置成开漏，只允许拉低或高阻释放**；若推挽输出 1.8 V，高电平低于 MR 的 2.31 V 最小 VIH，会落入未定义区。详见 `supervisor-mcu` §5.1。原理图保留 `PS_POR_B` 测试点。
1a. **启动时自动上电的负载**：SSD、OCXO 改为 FSBL 判档后再开，避免 18 W 适配器在判档前被约 26 W 的瞬时负载拖垮重启（`external-mcu-eval` §1）。
2. `9FGV0241`（GTR 参考时钟）须在 FSBL 初始化 PS-GTR 之前稳定输出。
3. `RF_EN` 之前，PL 驱动 9009 的 SPI、`RESET`、`TX/RX_ENABLE`、`SYSREF`、`SYNC` 必须为低或高阻，避免向未上电的 9009 灌电流（`pl-bank-plan` §5 第 3 条已要求这些脚板上下拉）。
4. 1P3_RF、VDDA1P3_ANLG 及四颗 LDO 稳定（`PG_1P3A` 有效）→ AD9528 配置并锁定 → 拉低再释放 9009 `RESET` → Talise 初始化。

## 5. 掉电

1. 软件先拉低 `RF_EN`：9009 / AD9528 各轨随 1P3 PG 失效一起关断（LDO EN 跟 PG 走）。
2. Linux 关机流程结束后释放 `PSHOLD` → `STM6601` 拉低 `TPS259474L` EN → SYS 掉电，下游各级随输入塌陷而关闭。
3. DS925 的逆序掉电只是建议；`TPS82085` / `TPS62913` 均有输出放电（TPS62913 由 S-CONF 电阻选择放电开启，10-09 起三路均为 18.2 k / 22.1 k 到地），掉电时间短，不另做逆序电路。
4. 异常掉电（拔线、eFuse 过流 / OVLO）同第 2 步，属可接受的非受控掉电。

## 6. 门禁

| 项 | 状态 |
|---|---|
| EN / PG 链与 DS925 / LPDDR4 / ADRV9009 顺序一致 | **PASS**（10-08 修正 ENSW3 死锁、eFuse PGTH 后） |
| `STM6601` 订货码 | **LOCKED（10-08）**：`STM6601CM2DDM6F`，V<sub>TH+</sub> 3.10 V（≤ 3.20 V < 3.267 V），t<sub>ON_BLANK</sub> 5.6 s；原 `AQ2B` 作废（`io-interface-audit` P1） |
| 引脚电压上限（ENSW、CE、MPM3860 PG） | **PASS**（统一 `PG_PU` 3.0 V） |
| 分压阻值 | 已给出；画原理图时按 E96 复核 |
| `PS_POR_B` 监控器 | **LOCKED（10-08）**：`TPS3808G01DBVR`，C19653 |
| SSD / OCXO 门控 | **DONE（10-08）**：MIO27 / MIO28，4.7 kΩ 下拉，EN 门限已核 |
| 上电实测（各级延时、过冲） | 首板 bring-up |
