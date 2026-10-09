# 系统设计文档审计（2026-10-10）

**范围**
- `handheld-terminal-min-system.md`（总规格，约 2050 行）
- `minimum-system-hardware-framework.md`
- `xazu4ev-min-system-feasibility.md`
- `docs/specs/README.md`、`docs/CATALOG.md`、`docs/README.md`

**依据优先级**：原理图生成脚本 `hardware/kicad/tools/pages/p*.py` > `pascal_pl_pins.csv` / Vivado tcl > 10-07～10-10 专题文档 > 原厂手册。

**结论**：三份系统文档都没跟上 10-07～10-09 的原理图定稿，共约 180 处问题：

| 文档 | 问题数 |
|---|---|
| handheld §0–4.12 | 33 |
| handheld §4.13–4.16 | 33 |
| handheld §5–15 | 56 |
| framework | 20 |
| feasibility | 17 |
| 索引 | 约 20 |

技术错误约 33 处，其余为过时、前后不一致、已决未更新。

## P0：技术错误，会误导设计或固件

| 位置 | 原文 | 事实 / 依据 |
|---|---|---|
| feasibility 8/23–27/92–120/255/262/284；framework 39/51/137–146/331；handheld 3/1314；stackup 103 | 4 GTH = 2TX+2RX；TX 须从 L=4 重打包成 L=2；ORx 不能与 RX 并发 | GTH 收发各 4 对全接（`pascal_pl_pins.csv` gth_rx0–3 ← SERDOUTA–D，gth_tx0–3 → SERDINA–D）。官方 profile 是 RX L=2（0x03）+ ORx L=2（0x0C）+ TX L=4（0x0F），不用重打包，ORx 可以并发（`talise_config.c:234,256,276`） |
| handheld 412 | USB-C 输入保护 OVP≈13–14 V、OCP 3.5–4 A | 现行协商 9–15 V，15 V 合约下会误断。eFuse `TPS259474L` 实际为 UVLO 8.1 V / OVLO 16.4 V / 5.0 A（`p01b.py`） |
| handheld 275/280/293 | 9FGV0241 一路给 PCIe、一路给 USB3，各有 OE# | DIF0 → PS_MGTREFCLK0，PCIe 与 USB3 共用，OE0# 接地常开；DIF1 → M.2，OE1# 接 MIO30（`p04.py:244-263`） |
| handheld 213/243/247 | PL I/O 余量 200+；B2B 用 bank 66 的 52 脚 + bank 45 的 24 脚 | 余量约 89 脚（已用 163/252）；B2B 实际为 bank 66 的 42 脚 + bank 45 的 24 脚 + bank 46 的 12 脚 + GTR3 |
| handheld 970–971 | AD9545 + OCXO 约 0.4 W；AD9545 封装 10×10 mm | 稳态约 1.2 W（`power-budget:52,221`）；封装为 LFCSP-48 7×7 mm（`p04.py:20`） |
| handheld 1047/1133 | ZED-F9P 有 TIMEPULSE + TIMEPULSE2；驱动约 4 mA | 只有脚 53 一路，板上用 LVC2G17 做 1:2 扇出；输出 2 mA，最大 5 mA |
| handheld 1123/1049/1132/1224/1199 | 天线偏置取 F9P `VCC_RF`；UART 做 1.8↔3.3 V 转换；GNSS 用 3.3 V LDO | `VCC_RF` 悬空，天线偏置为 3.3V_DIG → `TPS2552-1` → Bias-T；电平为 1.8↔3.0 V（`SN74LVC1T45` ×2）；电源为 `LP5907-3.0`（`p11.py`） |
| handheld 960 | 3.3 V CMOS 经 AC 耦合直接进 AD9545 XOA | 先经 1.00 k / 330 Ω 衰减到约 0.78 Vpp，再 AC 耦合（`p04.py:38-41`） |
| handheld 1306 | AMOLED 背光 PWM | AMOLED 没有背光，亮度由 ELVDD/ELVSS + SWIRE 控制 |
| handheld 580 | 短按开机 → SYS 上电 → PD 协商 | 实际顺序：PD 先协商 → MCU 判定功率 → 放开 `EN_SYS_N` → 按键开机 |
| framework 70；feasibility 80 | ZU4EV 必须给 VCCINT_VCU 供电 | UG583 允许不用 VCU 时接地；本板独立供 0.90 V 属于设计选择 |
| framework 157/313 | `RESETB` 走 PS MIO；接口契约有 GEM PHY 复位 | `adrv9009_reset_b` 在 PL bank 65 的 T7；板上没有 PHY |
| framework 262；feasibility 215 | LPDDR4 走 100 Ω 差分 | LPDDR4 为单端 39 Ω / 差分 76 Ω；USB3 为 90 Ω；PCIe 为 85 Ω（stackup §6） |
| handheld 1572 | 装壳复测是 §7 第 36 项 | 实际是第 47 项 |

## P1：过时的成片内容（建议整段重写或加作废框）

- **handheld §4.1（325–418、563）**：12 V PD 方案的 strap 表、"下游一律按 12 V"、汇流示意。
  - 现行：9–15 V、strap 1/5/3/1、Nano-Fit 支路为 LTC4368-2 + LM74700 + SQJQ900E、eFuse 方案。
- **handheld §5 电源树（1182–1226）**：仍是 12 V / 射频 5V 组 / 1.3 V LDO / 屏幕 2.8 / 3.7 V 的旧拓扑。
  - 处理：以 `power-tree-and-sequence-2026-10-08.html` 为准，替换图并加链接。
- **handheld §4.14 风扇（724–797）**：控制走 PL HD44、低边开关、AAVID 风扇、JST GH 座。
  - 现行：监管 MCU 的 PA6 / PA15，`TPS22918` 高边开关（ON 接 SYS_PG），`Si2302` 开漏 PWM，Molex `53261-0471`。
- **handheld §10 / §11 / §15**：DF40、140×68 mm 板框、一批"未选型"条目。
  - 现行：FX23L ×2、约 100 mm 近正方形，以及已锁的 LVC1T45、TPS2552、TPS70930 + PCA9306、S3225 晶体、NV3、TPS62913 #3 等。
- **feasibility §7 器件表（237–249）、§2 框图**：仍是 LP87525 / ADP5056 / TPS3106 / RGMII PHY / SMA。
- **framework**：
  - 冻结器件仍列"以太网 PHY + 磁座"；
  - AD9528 OUT 写成 A–D，未用现行编号 OUT0/5/6/12（245.76 MHz，全 LVDS）；
  - 上电顺序缺 OCXO / AD9545；
  - JTAG 仍写 FTSH + TC2030；
  - 仍有 BOOT 拨码；
  - 分页指向 10-01 版文档。

## P2：已决未更新 / 不一致（摘要）

**已决项仍写成 `[待定]`（handheld）**

| 行 | 内容 | 现行结论 |
|---|---|---|
| 30、467 | PS_POR_B 监控器 | `TPS3808G01` |
| 160、1381 | GTR lane 号 | lane0/1 PCIe，lane2 USB，lane3 B2B |
| 166 | GTR 参考钟 | 100 MHz，与 RefClk0 共用 |
| 439 | LED 电平转换 | LVC1T45 转 5 V |
| 517、535 | 屏 QSPI 频率与脚位 | 40 MHz；FPC 14/15/18/19 |
| 651 | VCC_PSBATT | 接地 |
| 916、1051、1812 | TIMEPULSE 扇出 | 已定 |
| 953 | OCXO | ROM1490X 已锁 |
| 967 | AD9545 控制 | I²C0 0x4A |
| 1404 | 3V3_SSD 电源 | 已定 |
| 1814 | NVMe | NV3 已定 |

**型号或接法与原理图不一致（handheld）**

| 行 | 文档写法 | 现行 |
|---|---|---|
| 179 | HD3SS3220 | HD3SS3212 |
| 436 / 1239 / 1307 / 2017 | SK6812 | SK6805-1515 |
| 913 / 977 / 1010 / 1246 / 1760 / 1865 / 2049 | 铷钟接"第二参考" | 铷钟接 REFA，PPS 接 REFB |
| 679 | PS RTC 晶体不贴 | 原理图已贴 Y0501 |
| 1405 | 有 PEWAKE# | p13 未接 |
| 1407–1417 | 要求"带 DRAM" | NV3 无 DRAM |
| 1631 / 1668 | SMP / SSMP | GPPO |

**文档有要求、原理图没做到（需定是改图还是改文档）**

| 行 | 文档要求 |
|---|---|
| 700 | I²C 上拉大于 5 kΩ（原理图为 2.2 kΩ） |
| 727 / 788 | 风扇支路加磁珠、续流管、单独滤波 |
| 1007 | VCXO 电源加铁氧体 |
| 1010 / 1865 | AD9528 REFB 留旁路位 |
| 1082 | GNSS 去耦（原理图只有 1 颗 1 µF） |

**索引**

- `specs/README.md` 漏收 7 份：
  - clock-tree-2026-10-10.html
  - power-tree-and-sequence-2026-10-08.html
  - mpsoc-decoupling-2026-10-10
  - ncv59744-eval
  - surge-protection-review
  - vin-protection-stock-eval
  - rf-edge-sma-square-layout
- `specs/README.md` 其他过时：页图数写 15，实际 18；TPS62913 写 ×2，实际 ×3；PS_POR_B 仍为待议。
- `CATALOG.md`：
  - 仍停在 09-24 的"原理图为空"；
  - 现行版本指向 schematic-readiness 10-08，应为 10-09；
  - 会话索引缺 10-08 下半天、10-09、10-10；
  - 仍写 DF40 和拨码。
- `datasheet/` 根目录还散放 6 个 PDF，应按器件建子目录。

## 本次已顺手修正

- **`p13.py`**：M.2 PET/PER 的注释写反了，经 220 nF 后的网络名也写错了（`M2_PER*` 应为 `M2_PET*`）。
  - 实际连线本来就正确：主机 TX → PET 43/41、31/29；PER 49/47、37/35 → 主机 RX。依据 M.2 规范 r1.0 p95 与 Table 35。
  - 重新生成后检查全部回到基线：conncheck 无开路；selftest 0；ERC 2 个错误 + 4 个警告（原有）；压字 0。
- **`clock-tree-2026-10-10.html`**：JESD 速率按官方 profile 分链路写：
  - RX：9.8304 Gb/s × 2；
  - ORx：4.9152 Gb/s × 2；
  - TX：4.9152 Gb/s × 4。
  - 三条链路的 LMFC 都是 7.68 MHz，SYSREF 建议值不变。

## 范围外的连带问题

- `power-budget:49`、`pl-bank-plan:82` 仍写 AD9528 输出为 HSTL。
- `frame_data.py:94` 写第 10 页用 `JL-SSMP-JHD02B` ×7，与 `p10.py` 实际的 GPPO-JHD12 不一致。
- 验证 HDL `build_pl.tcl` 按 4 lane @ 9.8304 Gb/s 设置，要与固件选定的 profile 对齐。
