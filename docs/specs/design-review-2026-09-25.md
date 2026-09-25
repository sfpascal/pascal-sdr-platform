# 整体方案复盘（2026-09-25）：异常点与原理图前置步骤

对象：`docs/specs/` 全部冻结页 + `.cursor/skills/pascal-sdr-pcb/` 基线表 + `firmware/README.md`。
方法：以 **最新决策** 为准（PD 9–15 V、1 × D9WRW、SSMP `JL-SSMP-JHD02B` ×8、近正方形 95–105 mm、ORx 保留、OCXO ROM1490X 3.3 V CMOS），逆向核对每份文档还在「当现行值用」的旧数；再对链路关键电气参数做一次原文核验。
上一轮评审：[`design-review-2026-09-22.md`](design-review-2026-09-22.md)（A1–A5、B1–B5 均已处置，本页不重复）。

---

## 0. 一句话结论

**架构本身没有硬冲突**：XAZU4EV-1 (4 GTH) ↔ 单片 9009 4 lane 9.83 Gb/s ↔ AD9545/OCXO→AD9528 ↔ PD 9–15 V 三级电源，链路自洽。
**异常集中在两类**：
1. **文档漂移**——三处「冻结基线表」（技能页、闸门页、能力表）还是 9 月 20 日前的旧值，会误导后续任何按技能行事的会话；
2. **五项电气边界没写进文档**（GTH 数据路径宽度、OCXO 进 AD9545 幅度、OCXO 加热在 LDO 上的耗散、TPS62916 从 15 V 直降 1.3 V 的最小导通时间、NCV59748 颗数）。

原理图**可以开画符号与网名**，但**全面连线**前必须先闭合 §3 的 P0 项。

---

## 1. A 类：必须改（冻结基线互相矛盾）

| # | 位置 | 现文 | 现行决策 | 危害 |
|---|---|---|---|---|
| A1 | `.cursor/skills/pascal-sdr-pcb/SKILL.md` 冻结基线表 | 「2 × D9WQZ 双 rank」「输入 12 V」 | 1 × D9WRW 单 rank 2 GB；PD 9–15 V | 技能被每次会话读取，会把旧值当法条 |
| A2 | `.cursor/skills/pascal-sdr-pcb/sdr-gates.md` L35/L54/L55/L60/L66/L79 | 2 × D9WQZ；「巴伦 + 匹配 + SMA」「ORx SMA」「SMA 外壳多过孔」「12 V 入」「PHY 复位 MIO」 | D9WRW；SSMP ×8；12 V→PD；**无 PHY** | 闸门检查会去找不存在的 PHY 与 SMA |
| A3 | `.cursor/skills/pascal-sdr-pcb/competency-map.md` L14/L16 | RGMII、SMA | 网口不做；SSMP | 同上 |
| A4 | `firmware/README.md` L16 | 目标器件 `xazu2eg` / `xazu3eg` | `XAZU4EV-1SFVC784Q` | 固件工程建错器件 |
| A5 | `minimum-system-hardware-framework.md` 顶部修正框 | 「GPPO-JHD1 ×8」 | `JL-SSMP-JHD02B` ×8（SSMP≠GPPO 尺寸族） | 采购按 GPPO 询价 |

**处置**：A1–A5 本次已改（见 §5）。

## 2. B 类：主文档内部残留（`handheld-terminal-min-system.md`）

作废横幅之后仍有「已锁定」措辞或旧数，读者跳读会误判：

| # | 行（约） | 内容 | 现行值 |
|---|---|---|---|
| B1 | L52/L54/L720/L1837/L1864/L1965 | 板框 **140 × 68 mm** | **近正方形 95–105 mm**（§13 已改，其余段落未同步） |
| B2 | L294–334、L361–379、L670、L1114–1116、L1150、L1158、L1670 | 「已锁定：strap 2.5 A / 3 A **@ 12 V**」 | PD **9–15 V**，15 V×3 A；12 V 「有就用」 |
| B3 | L994/996/1101/1828/1882/1925 | **GPPO** | SSMP `JL-SSMP-JHD02B` |
| B4 | L46 | 「电池接口留焊盘」 | 系留手持已定；焊盘是否保留请在 §13 明示（现两处矛盾） |
| B5 | L155 | `HD3SS3220`（USB-C Mux） | 电源架构页已改为 `TPS25730D` 双口，L155 的 Mux 是否仍在 BOM 需一句话定案 |
| B6 | L1429 | GNSS 用 **MHF4L** 内置天线座 | §1.3 已定「天线全部外接」，GNSS 走第 7 个 SSMP |
| B7 | `xazu4ev-min-system-feasibility.md` §2/§7、L283 | 12 V / RGMII / SMA / 旧 PMIC；「双片 LPDDR4」 | 同上；1 × D9WRW |
| B8 | `enclosure-rf-ports-eval-2026-09-24.md` L74–75；`port-tvs…` L104；`bom-audit-2026-09-23.md` L9/L94；jlcpcb 两页 140×68 | GPPO / 140×68 残留 | SSMP / 近正方形 |
| B9 | `mpsoc-memory-selection-2026-09-16.md` L17 vs `xazu4ev-min-system-feasibility.md` §2 | 一处说「200 MHz 双工需重打包 profile」，一处按官方 profile 直写 | 以可行性页为准：**TX L=4→L=2 重打包，固件契约里写明** |

**处置**：B 类不在本次一次性重写（主文档 2 000 行，逐行改易引入新错），改为在主文档 §0 加「现行值速查表」一段，列出 5 个最易被误读的数（板框、PD 电压、射频座、内存、天线），其余段落**保留历史**并在速查表声明「以本表为准」。见 §5。

## 3. C 类：电气边界未写入（原理图前必须闭合）

| # | 项 | 原文依据 | 状态 | 处置 |
|---|---|---|---|---|
| C1 | **GTH -1 档 9.83 Gb/s 的数据路径宽度** | DS925 Table 97 注 4：`-1E/-1I/-1Q` 16/20-bit 内部数据路径**只能 <6.25 Gb/s**；>6.25 必须 32/40-bit。`F_GTHMAX(-1) = 12.5 Gb/s`（SFVC784 封装同为 12.5）；`-1LI @0.72 V` 降到 10.3125 | 文档只写「-1 够 12.5」，**没写 40-bit 与 VCCINT 0.85 V 的前提** | 写进固件契约：JESD204B 8b/10b 用 **40-bit** 内部路径（ADI `util_adxcvr` GTH4 默认即 40-bit，需确认例化参数）；**禁止 -1LI/0.72 V 变体**；QPLL0 9.8–12.5 范围覆盖 9.83（下限 9.8，**余量 0.3 %**，若改 profile 降速率则掉出 QPLL0 范围，要换 QPLL1 8.0–12.5）。**结论：可行，但要把 QPLL 选择写死。** |
| C2 | **OCXO 3.3 V CMOS → AD9545 XOA** | ROM1490X §7.0：3.3 V 摆幅，VOH ≥ 90 % Vcc；AD9545 XOA/XOB 系统时钟输入有 **摆幅上限**（数据手册 Table「System Clock Input」，单端交流耦合） | **未核**——手持文档 §4.16.1 只写「AC 耦合进 XOA」，未算幅度 | 原理图上按 **交流耦合 + 串阻/π 衰减 DNP** 预留；用 AD9545 手册 Table 值反推衰减；**必须在画 03 页前查表** |
| C3 | **OCXO 加热期 LDO 耗散** | ROM1490X 预热 1200/1500 mW @3.3 V ≈ 0.45 A；从 5V_CLK 经 NCV59748（压差 1.7 V）→ **LDO 自身 ≈ 0.77 W**，且与 AD9545 同源 | `rf-clk-buck-vcxo` 页写「另颗 LDO」，**没算热** | 两选一并写死：① 5V_CLK 单独一颗 NCV59748 只喂 OCXO，DFN 焊盘接大铜皮，0.77 W 可接受；② OCXO 从 TPS65400 的 3.3 V 数字轨取电，只让 AD9545 走干净 LDO（OCXO 输出经 π 已隔离）。**建议 ②**，省一颗 LDO 与 0.77 W |
| C4 | **TPS62916 从 VIN 15 V 直降 1.3 V** | 15 V→1.3 V 占空比 8.7 %；2.2 MHz 时导通 ≈ **39 ns**，接近器件最小导通时间量级 | `rf-clk-buck-vcxo` §2 把「VIN 独立 buck」当已锁，未看 15 V 工况 | 查 TPS62916-Q1 手册 `t_ON(min)`；不够则 **选 1 MHz 模式**或把 1P3_RF 挂在 5V_RF 之后（此时 5V_RF 的 TPS62913 电流预算要加 1.3 V × 3.6 A / 5 V ≈ 1 A）。**必须定案，因为它决定 5V_RF 那颗 buck 的电流等级** |
| C5 | **NCV59748 颗数与 LP87524 通道分配** | `power-architecture` 与 `rf-clk-buck-vcxo` 两页各给部分子网 | **从未汇总**；`current-bom-min-system-map` 无 LDO 逐颗表 | 见 §4 步骤 1–2 |
| C6 | **手持人机尺寸** | 近正方形 95–105 mm 板 + 壳体 → 整机宽 ≥ 105 mm，1.91" 屏 | 上轮定的 140×68 是「单手握」尺寸；改正方形后**握持方式改变**（双手/平放）未被评估 | `USER_REVIEW`：接受「平放/双手」定位，或缩到 ≤ 90 mm 边（射频边 7 个 SSMP 最小需 ~85 mm）。不挡原理图，挡壳体 |
| C7 | **GNSS 口与 TX 同边** | `rf-ssmp-edge-assignment` 顺序 GNSS—RX—墙—ORx—墙—TX | 已按「远 TX 角」放，但 TX 最大输出与 GNSS −130 dBm 灵敏度之间**只有板内隔离，无壳体腔** | 布局闸门项：GNSS 座加独立屏蔽罩 + 前置 SAW，写入 layout 约束；原理图上 GNSS 前端预留 SAW 位 |
| C8 | **仅 5 V 主机（笔记本雷电口）时无法启动** | `design-review-2026-09-22` A4：雷电口只出 15 W | 已知，但**没有「低功耗维护模式」**：仅 5 V 时至少让 PS 起来做固件更新 | 决定是否做「5 V 仅 PS 模式」（TPS65400 数字域可在 5 V 工作，9009/GTH/OCXO 全关）。**建议做**，写入 §7 阶段表；影响 PD 控制器 GPIO 与电源使能树，故属原理图前 |

## 4. 绘制原理图还需要的步骤（按顺序）

> 前提：符号/网名可以先画（01 电源入口、05 MPSoC、06 9009 三页的**器件与网名已够**）。下面是**全面连线**前的闸门。

| 步 | 内容 | 输出 | 闸门 |
|---|---|---|---|
| 1 | **电流预算表**：每条轨最坏电流（MPSoC 用 XPE 估、9009 手册 Table 2、OCXO 预热、显示 4 轨、GNSS、风扇、LED） | `docs/specs/power-budget-2026-09-xx.md` | P0 |
| 2 | 由步 1 定 **NCV59748 颗数、LP87524 四通道分配、TPS62913 ×2 电流等级**；同时定 C3（OCXO 供电）与 C4（1.3 V buck 拓扑） | 更新 `power-architecture` + `rf-clk-buck-vcxo` | P0 |
| 3 | **周边电源/电平**：显示 4 轨（AVDD/ELVDD/ELVSS/IOVCC 或屏厂给的等价）、SK6812 5 V 与 1.8→5 V 电平、PSHOLD 1.8→3.3、RTC 3.0 V LDO + I²C 电平转换、25 MHz 晶体（PS_REF_CLK 33.33 MHz 用哪颗也要定）、GNSS Bias-T/备电/UART 电平 | `peripheral-rails-2026-09-xx.md` | P0 |
| 4 | **保护链**：OVP/UVLO 比较器、OCP 分流放大、TPS25730D strap 表（9/15 V 请求、GPIO 分配）、C8 的 5 V 维护模式使能逻辑 | 更新 `power-architecture` §保护 | P0 |
| 5 | **C1/C2 查表**：AD9545 XOA 幅度上限 → 衰减值；GTH 40-bit + QPLL0 写入固件契约 | 更新 `ocxo-rom1490x` 与 `jesd` 契约页 | P0 |
| 6 | **连接器 MPN 冻结**：TF 座、屏 FPC、M.2 2230 Key-E、风扇 2P、UART JST-GH 3P、JTAG TC2050、Nano-Fit 测试口、Type-C ×2 | 更新 `current-bom-min-system-map` | P1（可边画边补） |
| 7 | **`sourcing-lock.csv`**：全部 MPN + LCSC/嘉立创 编号 + 库存快照；`$qualify-pcba-sourcing` 出 `PASS/USER_REVIEW` | `.pcba-workflow/sourcing-lock.csv` | P1 |
| 8 | **修文档漂移**：§1 A 类（已做）、§2 B 类速查表（已做）；`feasibility` §2/§7 打「历史」标 | — | P1 |
| 9 | 建 KiCad 工程 `hardware/kicad/pascal-sdr-min/`，页序：01 入口/PD → 02 数字电源 → 03 时钟（OCXO/AD9545/AD9528）→ 04 射频电源 → 05 MPSoC 电源与配置 → 06 MPSoC 高速/MIO → 07 LPDDR4 → 08 9009 数字/SPI → 09 9009 射频与 SSMP → 10 GNSS → 11 人机/存储 → 12 保护与测试点 | `.kicad_sch` | P0（步 1–5 完后） |
| 10 | 每页画完跑 `$design-and-review-circuit`；ERC 零错；网名与 `sdr-gates.md` 对表 | `.pcba-workflow/schematic-review.md` | 闸门 |

**非阻塞项**（可与原理图并行）：OCXO 工厂订货码、SSMP→SMA 跳线 MPN、π 网元件值、壳体 SMA 精确坐标、C6 握持方式。

## 5. 本次已改

- `.cursor/skills/pascal-sdr-pcb/SKILL.md` 冻结基线：内存→1 × D9WRW；输入→PD 9–15 V；加 SSMP 与板框行。
- `.cursor/skills/pascal-sdr-pcb/sdr-gates.md`：D9WQZ→D9WRW；SMA→SSMP；12 V→PD 9–15 V；删 PHY 复位；ORx 改「座保留、可 DNP」。
- `.cursor/skills/pascal-sdr-pcb/competency-map.md`：RGMII→（网口不做）；SMA→SSMP。
- `firmware/README.md`：目标器件改 `XAZU4EV-1SFVC784Q`。
- `minimum-system-hardware-framework.md` 修正框：GPPO→`JL-SSMP-JHD02B`。
- `handheld-terminal-min-system.md` §0 增「现行值速查表」。

## 6. 参考

- DS925 v1.30（2026-07-09）Table 97 GTH 开关特性与注 1–5：`F_GTHMAX` 与内部数据路径宽度限制。
- ROM1490X Issue D §7.0 / §预热功耗。
- 上轮评审 [`design-review-2026-09-22.md`](design-review-2026-09-22.md)。
