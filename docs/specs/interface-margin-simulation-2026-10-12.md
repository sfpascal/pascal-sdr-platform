# F05/F06 接口静态裕量仿真

- 日期：2026-10-12
- 范围：XAZU4EV HP bank 64 → RM67162 QSPI；HP bank 65 LVDS → ADRV9009 SYNCIN0/1
- 结论：**F05 的 DC 电平通过，40 MHz 波形仍待模型/实测；F06 典型值通过，但独立最坏界限仍有 −52 mV，保持 OPEN**
- 性质：静态 I/V 与数据手册边界筛选，不是眼图签核

## 1. 复现与证据

```powershell
D:\sim\venv\Scripts\python.exe hardware\si\interface_dc_margin.py
```

输出：`D:\sim\runs\interface_dc_margin\summary.json`。

| 项目 | 证据 |
|---|---|
| FPGA LVCMOS18 | Vivado 2025.2 `zynquplus.ibs`，`HP_LVCMOS18_S_12`，VCCO 1.71/1.80/1.89 V |
| FPGA LVDS | AMD DS925 Rev. 1.30：100 Ω负载、`LVDS_PRE_EMPHASIS=FALSE` 时 `VOCM=1.000/1.250/1.425 V`、`VODIFF=247/350/454 mV` |
| 面板输入 | RM67162 Rev.0.5：VDDI 1.65–3.3 V，VIH ≥ 0.8×VDDI，VIL ≤ 0.2×VDDI，输入漏电 ±1 µA |
| 面板 TE 输出 | RM67162：1 mA 时 VOH ≥ 0.8×VDDI、VOL ≤ 0.2×VDDI |
| ADRV9009 SYNCIN | ADRV9009 Rev.B Table 2：每个输入脚 0.825–1.675 V，差分阈值 ±100 mV，**内部 100 Ω端接已启用** |

## 2. F05 — RM67162 1.8 V QSPI

面板 IOVCC 与 FPGA bank 64 VCCO 都来自 `1.8V_DIG`，因此输入门限随同一电源变化。旧审计把固定 1.44 V 门限与 FPGA 8 mA 保证值跨角比较，且实际面板输入只有 ±1 µA，该比较过度保守。

### 2.1 FPGA → 面板

以下为 AMD `HP_LVCMOS18_S_12` 静态 I/V 结果；1 µA 是面板规格，1 mA 是额外敏感性边界。

| VCCO 角 | 负载 | VOH | VIH | 高电平裕量 | VOL | VIL | 低电平裕量 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.71 V（min） | 1 µA | 1.7099 V | 1.368 V | **+342 mV** | 0.0002 V | 0.342 V | **+342 mV** |
| 1.71 V（min） | 1 mA | 1.6819 V | 1.368 V | **+314 mV** | 0.0307 V | 0.342 V | **+311 mV** |
| 1.80 V（typ） | 1 µA | 1.8000 V | 1.440 V | +360 mV | 0.0001 V | 0.360 V | +360 mV |
| 1.89 V（max） | 1 µA | 1.8897 V | 1.512 V | +378 mV | 0.0001 V | 0.378 V | +378 mV |

### 2.2 面板 TE → FPGA

同轨 1.71 V 最小角、面板按 1 mA 保证值：

- 高：1.368 V 对 FPGA VIH 1.17 V，裕量 **+198 mV**；
- 低：0.342 V 对 FPGA VIL 0.63 V，裕量 **+288 mV**。

**F05 DC 结论：PASS，不需要为静态电平增加转换器。**

仍未关闭的动态证据：

1. 面板资料没有 IBIS，也没有输入电容、FPC 传输线和连接器模型。
2. 需在布局后按实际 FPC/走线做 40 MHz lumped-C 边界扫，检查过冲、下冲、建立保持和串阻。
3. 2026-10-13 已在 `pascal_pl_pins.xdc` 把屏输出（`lcd_sclk/csn/d0–d3/reset_n/swire/ol_en`）写成 `DRIVE 12 SLEW SLOW`，与本报告所用的 `HP_LVCMOS18_S_12` 一致。`lcd_te` 是输入，不加 DRIVE。仍缺综合后 I/O 报告。
4. 首板测 J1201 近端 SCLK、最远 Dn、RESET 和 TE；动态门未关闭前，显示区最终铜仍不能冻结。

## 3. F06 — FPGA LVDS → ADRV9009 SYNCIN

ADRV9009 已明确有内部 100 Ω差分端接，原理图**不应再并联外部 100 Ω**。

| 条件 | 低脚 | 高脚 | ADRV9009 单脚范围 | 结果 |
|---|---:|---:|---:|---|
| AMD 典型 `VOCM=1.25 V`、`VOD=350 mV` | 1.075 V | 1.425 V | 0.825–1.675 V | PASS，各 250 mV |
| 独立最坏：`VOCM(min) − VOD(max)/2` | **0.773 V** | — | ≥0.825 V | **−52 mV，OPEN** |
| 独立最坏：`VOCM(max) + VOD(max)/2` | — | 1.652 V | ≤1.675 V | +23 mV |
| 最小差分摆幅 | — | 247 mV | ≥100 mV | +147 mV |

AMD 的 `HP_LVDS` IBIS 使用 `[ISSO PU/PD]` 差分修正表。只拿单端 Pullup/Pulldown 曲线求静态点会产生不物理结果，不能用来宣称通过；本轮脚本没有伪造该结论。DS925 的 `VOCM(min)` 与 `VOD(max)` 也不一定出现在同一相关角，因此 −52 mV 是保守边界，不等同于已证明的实物失败。

**F06 结论：OPEN。** 继续直连，但必须：

1. 用支持 IBIS 6.x ISSO 的仿真器完成相关 PVT、100 Ω内部端接、实际差分走线的瞬态仿真；
2. 2026-10-13 已在 `rx_sync_*` 与 `rx_os_sync_*` 上写 `LVDS_PRE_EMPHASIS FALSE`，使 DS925 边界与约束一致；仍缺综合后属性报告。
3. 首板分别测 RX_SYNC、ORX_SYNC 的单端最低/最高、共模、差分摆幅和脉宽；
4. 若相关角仍低于 0.825 V，再选输出共模有保证的 1.8 V LVDS buffer/translator；不直接加 AC 耦合或电阻强拉共模。

在 F06 关闭前，SYNCIN 区最终铜仍为 NO-GO。
