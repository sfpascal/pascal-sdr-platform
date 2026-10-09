# PL 引脚 / 电源验证工程与 Vivado 功耗复核（2026-10-07）

状态：**PL 验证工程实现通过**（布线后 DRC 0、时序全部满足、0 条严重警告）；**`report_power` 已替代 `[XPE]` 估值做首轮复核**，结论：核电方案（`MPM3860` + 7 × `TPS82085`）**不改**，`VCCINT_VCU`、`VCC_PSPLL`、`MGTAVTT` 三条轨的预算上调。

> **10-08 复跑**：风扇 3 脚（bank 44）移到监管 MCU，并补上此前漏更新的 bank 46 端口后重新生成 `pascal_top.v`，用同一脚本复跑：DRC 0、WNS +0.520 ns / WHS +0.012 ns、SSN Passed，片上功耗 4.142 / 4.773 W（典型 / 最大，50 °C），结论不变。
>
> **10-10 与固件对齐后复跑两次**（`gen_top.py` / `bd_pl.tcl` 已改，详见 [`firmware/hdl/pl/README.md`](../../firmware/hdl/pl/README.md)）：
> 1. **GTH 按实际 JESD 配置**：RX 2 lane × 9.8304 Gb/s、TX 4 lane × 4.9152 Gb/s、ORx 2 lane × 4.9152 Gb/s，全部走 QPLL0（VCO 9.8304 GHz）。替代下文 §1 的「4 lane 9.8304 Gb/s」。BUILD_DONE，WNS +0.520 ns；GTH 0.877 → **0.775 W**，片上典型 4.142 → **4.028 W**，最大 4.644 W，Tj 79.7 °C。
> 2. **EMIO / SPI0 与 no-OS 对齐**：PS SPI0 走 EMIO（SS0 = AD9528、SS1 = ADRV9009），EMIO 32–62 按 ADI ZCU102 约定分配给 9009 GPIO / RESETB / TX/RX_EN / AD9528 RESETB / SYSREF_REQ / STATUS0/1，其余引脚轮流共享剩余 59 位。BUILD_DONE，DRC 0、关键告警 0，WNS +0.520 ns / WHS +0.010 ns；片上 **4.040 / 4.657 W**（典型 / 最大），Tj 79.8 °C。SPI 脚落在 W8 / Y8 / U9 / V9 / U8。报告存 `D:\pascal-build\pl_run1_gth`、`pl_run2_emio`。

器件：`xazu4ev-sfvc784-1Q-q`；Vivado 2025.2；PS8 配置来自 [`firmware/hdl/ps8/`](../../firmware/hdl/ps8/)（LPDDR4-2133 ×32、APU 1.2 GHz、GEM3 走 EMIO、USB3 + PCIe GTR）。

---

## 1. 验证工程内容

脚本在 [`firmware/hdl/pl/`](../../firmware/hdl/pl/)，构建目录默认 `D:/pascal-build/pl`（环境变量 `PASCAL_PL_OUT` 可改）。

| 部分 | 内容 | 目的 |
|---|---|---|
| PS8 | `source ps8_bd.tcl`（与 PS8 配置工程同一份） | 让功耗 / 时钟 / MIO 与实际配置一致 |
| `bd_pl.tcl` | EMIO GPIO 95 位；PL0 100 MHz；**PL1 375 MHz（IOPLL 1500 MHz / 4）**；`gmii_to_rgmii` 4.1（含共享逻辑、IDELAYCTRL）接 GEM3 GMII + MDIO；`proc_sys_reset` | GEM3 → RGMII → `RTL8211F` 的 PL 侧通路 |
| `jesd204_phy` 4.1 | 4 lane、9.8304 Gb/s、refclk 245.76 MHz、QPLL0、`X0Y4`–`X0Y7`（quad 224） | GTH 引脚 / 时钟 / 收发器功耗 |
| `gen_top.py` | 由 [`hardware/pinout/pascal_pl_pins.csv`](../../hardware/pinout/pascal_pl_pins.csv) 生成 `pascal_top.v` 与 `pascal_gth_timing.xdc`：每个 PL 引脚都接到真实缓冲器（IBUFDS / OBUFDS / IOBUF / IBUFDS_GTE4），LVCMOS 输入异或汇聚、输出由 EMIO GPIO 驱动，GTH TX 用 32 位 LFSR | 保证引脚不被优化掉，让 DRC / IO / SSN / 功耗报告覆盖全部 164 个 PL IO |

不含：JESD204B 链路层、DMA、DSP 数据通路（真实设计的 PL 逻辑功耗未计入，见 §3）。

### 1.1 实现结果

| 项 | 结果 |
|---|---|
| 资源 | LUT 394、FF 625（< 0.5 %）；IO 164 / 252；GTH 4 / 4 |
| 引脚 | 164 个 PL IO 与 4 路 GTH 全部落在 `pascal_pl_pins.xdc` 规划的位置；GTH 通道 `X0Y4`–`X0Y7` 与 quad 224 引脚一致 |
| DRC | **0**（`report_drc`，routed） |
| 时序 | WNS **+0.520 ns**、WHS **+0.016 ns**、脉宽无违例；1229 个端点全部满足 |
| 严重警告 | **0**（综合、实现各阶段） |

### 1.2 时钟约束要点（构建中发现）

1. **批处理模式不跑 PS 时钟求解**：只写 `PSU__CRL_APB__PL1_REF_CTRL__FREQMHZ` 无效，必须 `PSU__OVERRIDE__BASIC_CLOCK 1` 后手写 SRCSEL / DIVISOR。PL1 = IOPLL 1500 MHz / 4 / 1 = 374.996 MHz。
2. **`gmii_to_rgmii` 在 UltraScale+ 上要 375 MHz `clkin`**：内部 MMCM VCO 与 IDELAYCTRL REFCLK（374.95 MHz 校验）都依赖它。用 533 MHz 或 300 MHz 会出 MMCM FVCO 越界或 IDELAYCTRL 频率不符。
3. PS8 自动生成的 `clk_pl_1` 周期是按请求值算的，与实际 374.996 MHz 有偏差，触发 IDELAYCTRL Timing 38-470 和 GMII TX 时钟最小周期检查。处理：在 `pascal_gth_timing.xdc` 里对 `PS8_i/PLCLK[1]` 重新 `create_clock -period 2.667`。
4. **MDIO 跨时钟**：`gmii_to_rgmii` 的 MDIO 寄存器在 `clk_pl_1`，PS8 的 `mdio3_mdc_clock` 周期 480 ns，两者无相位关系。加 `set_max_delay -datapath_only 10.000` 双向约束（MDC ≤ 2.5 MHz，10 ns 足够）。
5. `rgmii_rxc` 需用户自建 125 MHz 时钟（IP 不生成）。

---

## 2. 功耗结果（`report_power`，routed）

环境：环境温度 50 °C、无风、无散热器、板模型 10"×10" 12–15 层（Vivado 默认）。**手持板远小于该板模型，实际 θJA 更大，下面的结温偏乐观**，热设计另算。

| | 典型工艺 | 最坏工艺（maximum） |
|---|---|---|
| **片上总功耗** | **4.146 W** | **4.778 W** |
| 动态 | 3.159 W | 3.159 W |
| 静态 | 0.987 W | 1.618 W |
| 结温（Vivado 板模型） | 76.5 °C | 80.6 °C |

动态分解：PS8 **2.011 W**、GTH **0.877 W**、I/O 0.151 W、MMCM 0.089 W、时钟 + 信号 + 逻辑 0.03 W。置信度 Low（I/O 翻转率用默认值）。

### 2.1 逐轨对比（预算见 [`power-budget-2026-09-25.md`](power-budget-2026-09-25.md) §1.3）

| 轨 | 电压 | Vivado 典型 | Vivado 最坏工艺 | 上电电流（最坏工艺） | 原 `[XPE]` 预算 | 结论 |
|---|---|---|---|---|---|---|
| VCCINT | 0.85 | 0.717 A | 1.176 A（静态 0.924） | — | 3.0 A | **保持 3.0 A**：缺 PL 数据通路动态（原估 2.3 A）；TJ 100 °C 静态还会升；`MPM3860` 6 A 不变 |
| VCCINT_IO + VCCBRAM | 0.85 | 0.065 A | 0.088 A | **0.300 A** | 0.25 A | 稳态够；上电峰值 0.30 A，`TPS82085` #7（3 A）无问题，预算改 **0.30 A** |
| VCC_PSINTFP + `_DDR` | 0.85 | 1.718 A | **1.974 A** | — | 2.5 A | **< 2.7 A 门限 → `TPS82085` #5 锁定，不改第二颗 `MPM3860`**；预算保持 2.5 A |
| VCC_PSINTLP | 0.85 | 0.272 A | 0.307 A | **0.614 A** | 0.35 A | 稳态够；上电峰值 0.61 A，`TPS82085` #6（3 A）无问题 |
| **VCCINT_VCU** | 0.90 | 0.102 A | **0.237 A** | — | **0.10 A** | **超预算**（VCU 不用，纯漏电，随工艺 / 温度上升）→ 预算改 **0.30 A**；`TPS82085` #1 不变 |
| VMGTAVCC | 0.90 | 0.260 A | 0.270 A | — | 0.70 A | 预算偏大，保持 0.70 A（留给 RX 均衡 / 更高线速） |
| **VMGTAVTT** | 1.20 | 0.378 A | 0.378 A | — | **0.40 A** | 余量仅 5 % → 预算改 **0.45 A**；`TPS82085` #3 不变 |
| VMGTVCCAUX | 1.80 | 0.012 A | 0.012 A | — | 0.05 A | 够 |
| VPS_MGTRAVCC | 0.85 | 0.170 A | 0.170 A | — | 0.20 A | 够 |
| VPS_MGTRAVTT | 1.80 | 0.026 A | 0.026 A | — | 0.10 A | 够 |
| **VCC_PSPLL** | 1.20 | 0.069 A | 0.069 A | — | **0.06 A** | **超预算** → 预算改 **0.10 A**；待锁的 1.2 V LDO 额定 **≥ 150 mA** |
| VCCAUX + VCCAUX_IO | 1.80 | 0.186 A | 0.173 A | **0.491 A** | 0.25 A | 稳态够；上电峰值 0.49 A，算进 1.8V_DIG（SW3 2 A）瞬态 |
| VCC_PSAUX + PSADC + PSDDR_PLL | 1.80 | 0.005 A | 0.005 A | 0.122 A（PSAUX） | 0.15 A | 够 |
| VCCO_PSDDR | 1.10 | 0.213 A | 0.213 A | — | 0.40 A | 够（LPDDR4-2133；2400 时略增） |
| VCCO 1.8 V（PL HP / HD 1.8 V bank） | 1.80 | 0.033 A | 0.033 A | — | 0.30 A（与 MIO 合计） | 够 |
| VCCO 3.3 V（HD bank） | 3.30 | 0.018 A | 0.018 A | — | — | 小 |

> 上电电流（power-up）是 Vivado 给出的上电瞬间最小供电能力需求，稳压器限流 / 软启动不得低于它；`TPS82085` 3 A、`MPM3860` 6 A 都远高于这些值。

---

## 3. 解读与余量

1. **PSINTFP 是原来唯一可能改方案的点**：最坏工艺 1.97 A，离 2.7 A 门限还有 0.73 A，`TPS82085` #5 定下来。PS8 动态 2.0 W 用的是 Vivado 默认 PS 活动率（APU 满频）；实测若明显偏高再看。
2. **VCCINT 当前远低于预算**：验证工程只有约 400 LUT。真实设计会加 JESD204B 链路层 ×4、DMA、200 MHz 级数据通路和 DSP，原估动态 2.3 A 仍是合理上限。完整 HDL 出来后用同一脚本重跑 `report_power` 再收紧。
3. **三条预算上调**（`VCCINT_VCU` 0.10 → 0.30 A、`MGTAVTT` 0.40 → 0.45 A、`VCC_PSPLL` 0.06 → 0.10 A）都不改稳压器，只影响 5V_DIG 汇总（+0.3 W 左右）和 PSPLL LDO 选型。
4. **MPSoC 合计**：Vivado 最坏工艺 4.8 W + PL 数据通路估 ≈ 2 W ≈ 6.8 W，原预算 ≈ 7.5 W 仍成立。
5. **热**：Vivado 用的 10"×10" 12–15 层板模型对手持板偏乐观；4.8–7 W 在小板上无风必然过热，风扇方案维持，结温需按实际外壳 / 风道另算。

---

## 4. 复现

```powershell
cd firmware/hdl/pl
py gen_top.py                      # 引脚表改动后重新生成 pascal_top.v / pascal_gth_timing.xdc
$env:PASCAL_PL_OUT = "D:/pascal-build/pl"
cd D:/pascal-build/pl
D:\AMDDesignTools\2025.2\Vivado\bin\vivado.bat -mode batch -nojournal -log build_pl.log `
  -source C:/Users/ThinkPad/Desktop/PascalSDR/pascal-sdr-platform/firmware/hdl/pl/build_pl.tcl
```

输出：`util.rpt`、`drc.rpt`、`timing.rpt`、`io.rpt`、`clock.rpt`、`ssn.rpt`、`power_typ_50C.rpt`、`power_max_50C.rpt`、`pascal_pl_routed.dcp`。约 7 分钟。

---

## 5. Gate

| 项 | 状态 |
|---|---|
| PL 引脚规划可实现（DRC / IO / GTH 位置） | **PASS** |
| GEM3 EMIO → RGMII 时钟方案（PL1 375 MHz） | **PASS**（时序满足） |
| PSINTFP ≤ 2.7 A（`TPS82085` #5 可用） | **PASS**（1.97 A 最坏工艺） |
| VCCINT ≤ 3.0 A | **暂 PASS**（无 PL 数据通路；完整 HDL 后复跑） |
| `VCC_PSPLL` LDO 额定 | **改 ≥ 150 mA**，MPN 待锁 |
| 手持板热模型 | **OPEN** |
