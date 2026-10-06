# ADRV9009 板级时钟选型

单片 ADRV9009 的第一版硬件：继续用 **AD9528**。HMC7044 只在多片同步或更苛刻的抖动/电平需求时更合适，不是默认升级。

UG-1295 原文：AD9528 is a good choice for systems and is used on the Analog Devices evaluation platform（双环 PLL + 多路输出 + 片内 JESD204B SYSREF）。

## 本板实际要几路钟

| 负载 | 典型频率 | 电平 |
|------|----------|------|
| ADRV9009 DEV_CLK | 122.88 或 245.76 MHz | LVDS |
| ADRV9009 SYSREF | kHz 级，N-shot | LVDS |
| FPGA GTH 参考 | 与 JESD lane 成整数比，常 122.88/245.76 MHz | LVDS |
| FPGA SYSREF | 与 9009 SYSREF 同源 | LVDS |

四路就够一颗 9009。AD9528 与 HMC7044 都是 14 路，路数不是分界点。

## 候选对照

| 器件 | 定位 | 抖动（12 kHz–20 MHz，手册典型） | 输出电平 | 和本仓库的贴合度 | 结论 |
|------|------|--------------------------------|----------|------------------|------|
| **AD9528** | ADI JESD204B/C 时钟 + SYSREF | 122.88 MHz 绝对抖动 **&lt;160 fs** | LVDS / HSTL | ADRV9009-W/PCBZ、UG-1295、no-OS/Talise 默认 | **默认** |
| **HMC7044** | ADI 双环整数 N 抖动衰减器 | 约 **44 fs**（CML，983.04 MHz 等条件） | CML / LVPECL / LVDS / LVCMOS | ADRV9009-ZU11EG 多 SOM 时钟树；no-OS/Linux 有驱动 | 多片/低抖动时再上 |
| HMC7043 | 仅扇出，无 PLL | 加性抖动很低 | 同 HMC7044 一类 | 级联在 HMC7044 后面 | 单板用不上 |
| LMK04828 / LMK04832 | TI JESD204 时钟树 | 与 HMC7044 同量级 | LVDS / LVPECL 等 | 驱动与原理图都要自建 | 供应链偏 TI 时再考虑 |
| ADF4030 | 分布式 SYSREF / 阵列 | 亚 ps 级 SYSREF 对齐 | 多路 | 雷达/多板阵列 | 单 9009 过重 |
| LTC6952 | 超低抖动 JESD 时钟 | 很好 | 多路 | **Last Time Buy** | 新设计不用 |
| AD9545 | GPS / IEEE 1588 驯服 | 参考净化 | 不面向转换器 DEV_CLK | 可放在 AD9528 参考入口之前 | 不能替代 SYSREF 发生器 |

AD9250 是 ADC，见 [`ad9528-vs-ad9250.md`](ad9528-vs-ad9250.md)。

## 什么时候 HMC7044 更合适

满足任一条件再换，不要为了“更新”而换：

1. **两片及以上 ADRV9009**，或 FPGA 与射频要跨板相位对齐（ZU11EG：顶层 HMC7044 + 各板 HMC7044/HMC7043）。
2. 同一块板还要给 **GSPS ADC/DAC** 供样点钟，需要 ~50 fs 量级。
3. 走线长或混频器/时钟输入要 **LVPECL/CML**，AD9528 只有 LVDS/HSTL。
4. 需要更灵活的 SYSREF 脉冲引擎、SYSREF valid 中断、多参考切换。

代价：BOM 和功耗更高（多组 3.3 V）、寄存器更复杂。评估板上把 AD9528 改成 HMC7044 后，出现过 DEV_CLK 频率/电平不对导致 Talise CLKPLL 校准超时，时钟规划必须单独验证。

## 什么时候不必换

- 单片 9009 + 本板 FPGA，DEV_CLK 122.88/245.76 MHz。
- 抖动预算由 9009 片内 CLKPLL / RF 综合器主导，160 fs 相对 44 fs 对 EVM 通常不是第一瓶颈。
- 要尽快对齐评估板原理图、Talise 初始化和 no-OS 时钟脚本。

## 本阶段决定

原理图时钟树：**AD9528 + 122.88 MHz VCXO**，输出至少覆盖上表四路。多片同步或外加高速 ADC 时，再评估 HMC7044，而不是现在改默认。

## 2026-09-20 增补：手持终端加 AD9545 驯服级

手持终端方案在 AD9528 **之前**加一级 **AD9545**，与本文上表「可放在 AD9528 参考入口之前」的判断一致：

```
GNSS 1 PPS / 外部铷钟 10 MHz → AD9545（DPLL 窄环 + holdover）→ 30.72 MHz → AD9528 REFA → PLL1 → 122.88 MHz VCXO
```

（2026-10-06：AD9545 → AD9528 由 10 MHz 改 30.72 MHz。AD9528 PLL1 N1 最大 1023，10 MHz 锁 122.88 MHz 需 N1 = 1536；30.72 MHz 与 ADI no-OS ADRV9009 默认配置 `refa_r_div = 1`、`pll1_feedback_div = 4` 一致。见 [`vcxo-crystek-cdi-2026-10-06.md`](vcxo-crystek-cdi-2026-10-06.md) §5.3。）

- AD9545 的参考输入**能直接吃 1 PPS**，这是加它的主要理由；AD9528 的 PLL1 参考频率下限吃不了 1 Hz。
- 两级分工不可合并：AD9545 管**长期频率准确度与 holdover**，AD9528 管**低相噪与 JESD SYSREF**。AD9545 仍然**不能替代 SYSREF 发生器**。
- **不要**让 AD9545 直接产生 122.88 MHz 去喂 9009，那会绕过 VCXO 的相噪净化。
- holdover 质量由 **AD9545 自己的系统时钟振荡器**决定（TCXO vs OCXO），与 GNSS 无关。手持机上 OCXO 的功耗与预热是主要矛盾。

详见 [`handheld-terminal-min-system.md`](handheld-terminal-min-system.md) §4.16。本文的单板基线（AD9528 + VCXO）不变。
