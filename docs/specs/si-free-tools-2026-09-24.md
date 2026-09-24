# 免费 SI 工具能否用于本板（2026-09-24）

对照本机已有链（ngspice / scikit-rf / PipBERT / openEMS，见 [`hardware/si/README.md`](../../hardware/si/README.md)）与本板接口：LPDDR4、JESD204B 9.83 Gb/s、RF 匹配 ≤6 GHz、PDN。

**总判：都能「用上一部分」，没有一款能当签核；和现有免费链互补，不能替代。**

| 软件 | 本板能做什么 | 不能做什么 | 建议 |
|---|---|---|---|
| **PipBERT（PyBERT）** | 串行通道 + 眼图（统计/时域），通用 CTLE/FFE/DFE | 不跑厂商 IBIS-AMI DLL；不做并行 DRAM | **保留（已装）**；JESD 通道级 |
| **QucsStudio / Qucs-S** | 原理图级 SPICE / S 参数 / 谐波平衡、巴伦+π 匹配、简易 PDN AC | 无版图抽取、无 3D 过孔、KIBIS≠IBIS 5.0 | **可装 QucsStudio 做射频匹配**；数字瞬态继续 ngspice |
| **FEMM** | **单层**铜皮 DC 压降 / 电流密度（Current Flow） | 多层过孔并联、AC PDN、去耦阻抗 | **布线后抽一层平面扫瓶颈**；不作电源完整性签核 |
| **Saturn PCB Toolkit** | Z₀、过孔电感、串扰经验式 | 不是仿真器；叠孔/HDI 不准 | **手算对照**嘉立创阻抗表 |
| **Sonnet Lite** | 小块平面全波（匹配、耦合微带） | 64 MB、**2 层信号+地**、**≤6 口**、3 个集总件 | **只做 9009 巴伦焊盘级**；整条 JESD/LPDDR 不行 |

---

## 1. 通道与眼图：PyBERT = PipBERT

包名必须是 **`PipBERT`**（本机已装 11.0）。PyPI 的 `pybert` 是无关 NLP 包。

| 能 | 不能 |
|---|---|
| 导入通道 Touchstone，扫均衡，看眼图/浴盆 | **不能加载** ADRV9009 `tgen3v1_tx_64.dll` / AMD GTH AMI（那是 Windows AMI，要 ADS / HyperLynx / QCD） |
| USB3 Gen1、PCIe Gen2 ×2 的**通道级**插损+通用均衡 | LPDDR4（并行 + IBIS，不是串行 AMI） |
| GTH 侧 AMI 拿不到时，用通用 CTLE/DFE **偏保守**估 JESD | 替代板厂/AMI 签核 |

本板用法：布线前用理想 T 线或 Saturn/JLC 线宽估插损 → PyBERT；布线后用 openEMS/Sonnet 抽一小段过孔 S 参数再级联。**9009 侧 AMI 仍只能在商业工具里跑全链路。**

---

## 2. 电路拓扑与射频：QucsStudio / Qucs-S

二者同源、**不是同一程序**。

| | **QucsStudio** | **Qucs-S** |
|---|---|---|
| 许可 | Windows 免费闭源，更新勤 | 开源前端 |
| 射频 | 自带 S 参数、谐波平衡、微带/带状线/共面模型 | RF 要用 **QucsatorRF** 或 ngspice≥37 的 S 参数；HB 要 Xyce / QucsatorRF |
| 与本仓 | 补「有 GUI 的 ADS 子集」 | 与 KiCad **ngspice** 重复度高 |

适合：巴伦厂商 `.s2p` + π 网络、9009 差分口理想巴伦、LDO PSRR 小电路、简单 PDN 阻抗扫频。

不适合：IBIS 5.0（Micron z11m）、JESD IBIS-AMI、10 层叠孔场、从 KiCad 自动抽通道。

**选型：要射频匹配就装 QucsStudio；数字角点继续 `hardware/si/lpddr4_corner.py`。不必两套都当主工具。**

---

## 3. DC-IR Drop：FEMM

FEMM 有独立求解器 **`csolv`（Current Flow）**，不是只能算磁。行业上确有人用「Current Flow + 导入平面 DXF」做 **单层**压降与电流密度。

硬限制：

- **一次一层**；多层要各算 DCR 再并联，**忽略过孔电阻与层间分流不均**
- 0.8 mm BGA  antipad 密网：DXF 要手工简化，否则剖分失败
- **没有 AC**：看不到 1.3 V 七子域铁氧体后的 PDN 阻抗、去耦反谐振

对本板：VIN / 5V_DIG 大平面、风扇口、入口 MOSFET 附近的 **直流瓶颈** 有价值；`VCCINT` / 9009 `1.3V` 球阵仍应靠铜皮宽度估算 + 样板去耦配方，而不是 FEMM 签核。

布线进 KiCad 之后，更省事的同类开源是 **padne**（读 kicad_pcb 做 2.5D 压降）；那是后话。

---

## 4. 小工具：Saturn / Sonnet Lite

### Saturn PCB Toolkit

解析公式计算器：微带/带状线 Z₀、过孔电感、串扰、平面谐振粗估。与嘉立创阻抗计算器**对照用**。**不能**代表 `Y1-2116` 叠孔、内层到孔边 6.7 mil 的场。JESD 3.5 mil 线宽以板厂表 + [`stackup-impedance-10l-2026-09-22.md`](stackup-impedance-10l-2026-09-22.md) 为准。

### Sonnet Lite（v18.53）

真 2.5D 平面全波（矩量法），免费档官方限制（[sonnetsoftware.com/products](https://www.sonnetsoftware.com/products/sonnet-suites/suite-prices.html)）：

- 分析内存 **64 MB**
- **2 层信号导体 + 地**
- 电路端口 **≤ 6**
- 理想内嵌元件 **≤ 3**
- 单参数扫描

够用：单端/一对差分匹配、巴伦焊盘、短耦合微带、小段共面（6 GHz）。

不够：10 层一阶 HDI 叠孔、LPDDR4 字节组、JESD 4 lane、多端口封装 `.s16p` 级联（口数超了）。叠孔 S 参数继续 **openEMS**。

---

## 5. 和本板四条链路怎么配

| 链路 | 主工具（已有或建议） | 这批软件里可用的 |
|---|---|---|
| LPDDR4 | ngspice 角点 + UG583 规则 | Saturn 估 Z₀；Qucs 可做等效电路；**不要** PyBERT/Sonnet Lite 整总线 |
| JESD GTH↔9009 | PyBERT 通道眼图 + ADI `.s4p/.s16p`；AMI 全链仍缺商业求解器 | Saturn 线宽；openEMS 过孔 |
| RF 巴伦/座 | QucsStudio（电路）+ Sonnet Lite（小块平面） | 样板抄 [`adrv9009-w-pcbz-sample-circuit-analysis.md`](adrv9009-w-pcbz-sample-circuit-analysis.md) |
| PDN 直流 | 线宽估算；FEMM 单层抽查 | AC 去耦仍用 SPICE/Qucs，不是 FEMM |
| USB3 / PCIe | scikit-rf + PyBERT | Saturn 差分阻抗 |

**签核边界不变：** 免费链 = 布线前风险与局部场；发板前 LPDDR 眼图/JESD AMI 若要供应商级结论，仍要 ADS/Sigrity/HyperLynx 一类。
