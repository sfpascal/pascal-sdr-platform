# 2026-10-10 电源树按最新手册更新 + 时钟信号树 HTML

**目标**：按最新原厂手册和 10-09 审计后的原理图更新 power-tree 相关文档；新建时钟信号树 HTML（信号形状、属性、频率、精度、抖动）。

## 决策与约束

- DS925 在线 v1.30（2026-07-09）Table 1 推荐电压与本地 v1.17 Table 2 一致，上电顺序不变；AMD PDF 下载 404，本地仍存 v1.17。
- 新增 DS925 v1.23 Table 11 上升时间核对（0→95 % 须 0.2–40 ms），全部 PASS：
  - MPM3860 ≈ 3–7 ms
  - TPS82085 ≈ 0.8 ms
  - TPS65400 ≈ 1.2–2.2 ms
  - TPS72012 ≈ 1.4 ms
  - TPS22918 ≈ 2 ms
  - TPS62913 ≈ 5 ms
- **VCC_PSPLL 上的 100 µF 不能删**：TPS72012 的上升时间靠大输出电容拉长；只有 2.2 µF 时只有 140 µs，低于 0.2 ms 下限。
- TI 手册已是官网最新版：TPS65400-Q1、TPS82085 Rev D、TPS62913 Rev B。
- 时钟主链在原理图、no-OS 默认值、Vivado 约束三处一致：
  - OCXO 38.88 MHz → AD9545 输出 30.72 MHz（HCSL，交流耦合）→ AD9528 PLL1（R1 = 1，N1 = 4）锁 122.88 MHz VCXO
  - PLL2：N2 = 10，M1 = 3，VCO 3686.4 MHz → ÷5 = 245.76 MHz
  - DEV_CLK 与 GTH REFCLK0 都是 245.76 MHz；JESD 4 lane × 9.8304 Gb/s，LMFC 7.68 MHz
- AD9528 四路输出统一 LVDS 3.5 mA。手册值：VOD 345–390 mV，共模 1.15–1.35 V，上升/下降 ≤ 216 ps。
- SYSREF 频率尚未定，HTML 中写的是建议值 768 kHz（LMFC/10）。

## 文件变更（未提交）

- `docs/specs/power-sequence-2026-10-07.md`：
  - 加 10-10 复核说明；TPS720 的 BIAS 改为 PSPLL_BIAS。
  - ENSW3 使能条件加 PG#1；HD bank 范围改为 43–46。
  - 新增 §3.3 上升时间表。
- `docs/specs/power-budget-2026-09-25.md`：TPS72012 的 BIAS 说明；NCV 3.3 V 反馈电阻改为 30.9 k / 9.88 k（输出 3.302 V）。
- `docs/specs/small-parts-lock-2026-10-07.md`：BAT54J 增加 TPS72012 BIAS 保持用途（D0201），数量改为 3。
- `docs/specs/power-tree-and-sequence-2026-10-08.html`：
  - 同步上述各项，另加 MIO30 / OE1#。
  - 新增「4.2 上升时间」表；更新页脚和手册版本。
- `hardware/kicad/tools/pages/p05b.py`：说明文字 HD bank 改为 43/44/45/46。已重新生成原理图，检查全部回到基线：
  - conncheck：3959 个引脚，缺失 0、开路 0
  - selftest：242 个网络，问题 0
  - ERC：仍为原有 2 个错误 + 4 个警告（pin_to_pin）
  - 压字检查：0
- **新建** `docs/specs/clock-tree-2026-10-10.html`，共 9 节：
  - 0 总览、1 时钟树、2 频率规划（JESD / PLL 分频推导）
  - 3 信号详表：24 路时钟，含网络、源/目的、频率、波形标准、电平、耦合/端接、精度、抖动/相噪、供电/使能、依据
  - 4 SVG 波形示意（10 种）
  - 5 精度链（锁 GNSS / 锁铷钟 / holdover / OCXO 未开 / PS 域）
  - 6 起钟顺序、7 布局约束、8 冲突 / 待定
- 生成脚本放在 `D:\pascal-build\gen_clock_html.py`（构建目录，不入库）。

## 续：系统设计文档审计

- 用户要求检查 SDR 系统设计文档的内容是否正确、是否为最新。
- 审计范围：
  - `handheld-terminal-min-system.md`
  - `minimum-system-hardware-framework.md`
  - `xazu4ev-min-system-feasibility.md`
  - 各级索引文档
- 共发现约 180 处问题。结果汇总在 `docs/specs/system-doc-audit-2026-10-10.md`，按 P0（技术错误）、P1（成片过时）、P2（待定未更新 / 不一致）分级。
- 已核实："2TX+2RX、TX 重打包、ORx 不能并发"不成立。
  - 依据：逐球表中 GTH 收发各 4 对全部接上；官方 profile 为 RX L=2、ORx L=2、TX L=4。
  - 据此修正 `clock-tree-2026-10-10.html` 的 JESD 速率：RX 9.8304 Gb/s ×2，ORx 与 TX 4.9152 Gb/s。
- `p13.py`：M.2 PET/PER 的注释与网络名写反了（实际连线正确，依据 M.2 r1.0 Table 35）。
  - 网络名 `M2_PER*` 改为 `M2_PET*`，并重新生成原理图。
  - 检查结果：conncheck、selftest 均无问题；ERC 仍为原有的 2 个错误 + 4 个警告；压字检查 0。
- 用户选择的修订方式：
  - 系统文档：P0 逐条改正；P1 改写为现行方案，旧内容只留删除线或作废指针；P2 待定项改为已定，并补全索引。
  - 文档有要求但原理图没做到的 5 项：风扇、VCXO、GNSS 三项补原理图；I²C 上拉和 AD9528 REFB 旁路两项改文档。

### 原理图补充

| 页 | 改动 |
|---|---|
| p12 | `5V_DIG` → FB1201 `BLM31KN121`（6 A / 9 mΩ）→ `FAN_5V_IN`（10 µF，PWR_FLAG）→ TPS22918 → `FAN_5V`（10 µF + 100 nF）。四线风扇自带驱动，不加续流管 |
| p04 | `3P3V_VCXO` → FB0401 `BLM18KG471` → `VCXO_VDD`（10 µF + 100 nF，PWR_FLAG）→ Y0402 脚 4 |
| p11 | `GNSS_3V0` 在 F9P VCC 旁补 4.7 µF 0603 + 100 nF + 10 nF；LP5907 总输出电容约 5.8 µF，未超 10 µF |

- 重新生成后检查：

  | 检查 | 结果 |
  |---|---|
  | conncheck | 3973 个引脚（+7 器件），缺失 0、开路 0 |
  | selftest | 0 问题 |
  | ERC | 2 个错误 + 4 个警告（与基线相同） |
  | 压字检查 | 0 |

### 文档修订

- `handheld-terminal-min-system.md`：升为 v1，§0–§15 全部同步：
  - 9–15 V PD、eFuse、MCU 判功率
  - 9FGV 两路分配、PL 余量约 89、B2B 改为 FX23L
  - GTH 收发各 4、ORx 可并发
  - 风扇改由 MCU 控制，加磁珠
  - GNSS 外围、AD9545 封装 7×7 mm、功耗约 1.2 W
  - §5 改为摘要 + 链接
  - §13 未决 / 已决重排
  - 板框约 100 mm 近正方形
  - I²C 上拉接受 2.2 kΩ；AD9528 REFB 不留旁路
- `minimum-system-hardware-framework.md`：整篇重写为现行框架。
- `xazu4ev-min-system-feasibility.md`：加更正横幅；JESD、ORx、VCU、器件表、内存、阻抗改正。
- 单行修正：`stackup-impedance-10l`（JESD 8 对，两处）、`power-budget:49`、`pl-bank-plan:82`（AD9528 输出改 LVDS）。
- `docs/specs/README.md`、`docs/CATALOG.md`、`docs/README.md`：补齐 8 份文档的索引及 10-08～10-10 的会话索引，更新过时状态。
- `frame_data.py`：10 / 11 页射频座的说明文字改为 GPPO-JHD12。
- datasheet 根目录 6 个 PDF 用 `git mv` 移入 `D9WRW/` 和 `ADI-articles/`（已暂存），所有引用已同步。
- `clock-tree-2026-10-10.html`：VCXO 供电补注 FB0401。

## 待办 / 开放问题

- 文档与原理图不一致，待同步：
  - OCXO → XOA 衰减：原理图 1.00 k / 330 Ω，small-parts-lock 写 1.50 k / 560 Ω。
  - DEV_CLK 耦合：io-interface-audit:101 写直流耦合，与原理图的交流耦合矛盾。
  - PS RTC 晶体 Y0501 贴不贴。
  - AD9528 REFB 外部基准旁路位。
  - TIMEPULSE2 的接法。
- 以下专题文档过时，须按现行接法修订：
  - gtr-refclk-9fgv0241：DIF 去向、OE1#、交流耦合电容值。
  - ps-mio-plan：USB 参考钟 Ref Clk2。
  - power-budget / pl-bank-plan：AD9528 输出仍写 HSTL。
  - vcxo-taitien-vtem：AD9545 输出仍按 10 MHz 算。
- no-OS 的 `app_clocking.c` 要改两处：`osc_in_cmos_neg_inp_en` 改为 0；输出通道映射改为 OUT0/5/6/12。
- 固件待定：SYSREF 分频；AD9545 DPLL 环宽、参考优先级、holdover 条件；F9P TIMEPULSE 配置。
- PS_REF_CLK 振荡器边沿（≤ 5 ns @ 15 pF）是否满足 DS925，首板实测。
