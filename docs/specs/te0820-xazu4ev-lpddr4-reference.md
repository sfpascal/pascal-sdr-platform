# XAZU4EV 最小系统：TE0820-05 参考 + LPDDR4 替换

日期：2026-09-19。参考 SoM：Trenz **TE0820-05-4DI81MA**（TRM-TE0820-05，2 GB DDR4）。本项目数字岛在 KiCad 10 重画，**内存按已冻结的 1 × D9WRW LPDDR4 ×32 单 rank 2 GB**（2026-09-21 改定，原 2 × D9WQZ 双 rank），不抄 Trenz 的 DDR4 电源与走线。

导入文件与版权说明：[`hardware/imports/trenz-te0820-05-4di81ma/README.md`](../../hardware/imports/trenz-te0820-05-4di81ma/README.md)。

## 1. 这张参考能干什么

TE0820 是 4×5 cm **SoM**（B2B、CPLD、eMMC、板上 PHY），不是 ADRV9009 产品板。可抄的是 **同一封装 SFVC784 上 ZU4EV 已经量产过的数字岛**：

| 可参考 | 不要抄进本板 |
|--------|----------------|
| U1 SFVC784 扇出、Bank 504 朝向、去耦密度（UG583） | LSHM B2B、40×50 mm 板框、3.3 V 单供 |
| EV 的 `VCCINT_VCU` 独立轨（ZU4EV 必须有） | Lattice MachXO2 CPLD、eMMC、USB3320 |
| GTH Quad 224 球位（SFVC784 仅 4 路 GTH） | 把 4 GTH 当成满配 8 lane 产品 |
| QSPI、PS_REF_CLK、RGMII GEM、JTAG 思路 | 板上 Marvell 88E1512 / 双 512 Mbit QSPI 原样 BOM |
| PS DDR **数据总线是 ×32**（两颗 ×16 DDR4） | DDR4 的 1.2 V / VTT / VREF / fly-by |

本板仍是 **12 V 单板**：MPSoC + LPDDR4 + QSPI + UART + RGMII + AD9528 + ADRV9009。TE0820 只当 PS/PL 电源与 DDR 岛的对照，不当载板堆叠。

SFVC784 的 ZU4EV 只有 **4 个 PL GTH**。**本产品最小系统已冻结为 2 TX + 2 RX**（ORx 无独立 lane，TDD 可链路共享），见 [`xazu4ev-min-system-feasibility.md`](xazu4ev-min-system-feasibility.md)。另一产品线若要 8 lane / 并发 ORx，仍走 SFVD784，见 [`adrv9009-full-duplex-200mhz-mpsoc.md`](adrv9009-full-duplex-200mhz-mpsoc.md)。

## 2. 器件对照

| 功能 | TE0820-05-4DI81MA | 本项目 XAZU4EV 最小系统 |
|------|-------------------|-------------------------|
| MPSoC | `XCZU4EV-1SFVC784I` | `XAZU4EV-1SFVC784Q`（车规 XA；焊盘同 SFVC784） |
| 内存 | 2 × Samsung `K4A8G165WC-BITDTCV`（512M×16，8 Gb，DDR4-2400） | **1 × Micron `MT53D512M32D2DS-053 AUT:D`（丝印 D9WRW，2 GB ×32 LPDDR4）** |
| 总线 | PS DDR4 **×32 单 rank，共 2 GB** | PS LPDDR4 **×32 单 rank，共 2 GB**（CS0_A/CS0_B） |
| DDR 电源 | `DDR_1V2` + 板级 **VTT** + VREF | **1.1 V** `VDD2`/`VDDQ` + **1.8 V** `VDD1`，**无 VTT、无外置 VREF** |
| 启动 | 双 QSPI + eMMC + CPLD 选模式 | 单 1.8 V QSPI + JTAG + UART；eMMC 本版不做 |
| 网口 | 板上 88E1512，MDI 出 B2B | 板上 RGMII PHY + 磁座（外购） |
| 时钟 | 板上 SiT MEMS + 可编程钟 | 库存 33.333 MHz → `PS_REF_CLK`；122.88 MHz VCXO + AD9528 → 9009/GTH |
| 供电 | 载板 3.3VIN + VIN | 单路 **12 V**，见最小系统电源树 |
| 射频 | 无 | ADRV9009 + AD9528 |

PCN-20231007：4DI21MA → 4DI81MA，U2/U3 由 `K4A8G165WB-BIRC` 改为 `K4A8G165WC-BITDTCV`。时序可能要重配，拓扑未改。

## 3. 内存：从 DDR4 换成 LPDDR4

两边都是 **PS Bank 504、32-bit 数据**。不要把 TE0820 理解成 ×64。`PS_DDR_DQ32–71` 在 SFVC784 上有球，LPDDR4 模式不能用（DS891 / UG1075 Table 2-3）。

### 3.1 必须丢掉的 DDR4 电路

原理图分页 `DDR4-RAM.SchDoc` / `DDR4-RAM_2.SchDoc` 以及电源页上的：

- `DDR_1V2` 给颗粒 VDD/VDDQ
- `VTT` 稳压（TE0820 测试点 TP6）及 fly-by 末端电阻
- `VREFA`（TP8）分压
- DDR4 命令：`ACT_N`、`BG`、`BA`、`PAR`、`ALERT_N`、`TEN`、`RESET_N`（DDR4 含义）
- 两颗 ×16 的 96-ball 封装与 fly-by 等长

LPDDR4 用片内 ODT，**板级不要 VTT 岛**。

### 3.2 按 LPDDR4 重画

| 项 | 做法 |
|----|------|
| 颗粒 | **1 × D9WRW**，DQ[31:0] / DQS / DM 点对点，**单 rank（CS0_A/CS0_B）** |
| 通道 | 按 Micron 数据手册把封装的 CHA/CHB（各 ×16）接到控制器的 LPDDR4 双通道；球位表用 **UG1085 / UG1075 的 LPDDR4 映射**，禁止沿用 TE0820 的 `DDR4-A*` 网名 |
| 电源 | 1.1 V 给 `VDD2`+`VDDQ`（可同源，星形/平面按数据手册）；1.8 V 给 `VDD1`；`VCCO_PSDDR_504` 跟 1.1 V |
| ZQ | **ZQ0（A5）240 Ω 到 VDDQ**；`MT53D512M32D2DS` 球位表 A8 为 NC，没有 ZQ1（10-09 更正）；FPGA 侧 ZQ 240 Ω 到 GND。不要抄 DDR4 的 ZQ 值当 LPDDR4 |
| 封装 | D9WRW 是 LPDDR4 **200-ball WFBGA 10 × 14.5 × 0.8 mm（DS）**，与 K4A8G165 的 96-ball **焊盘完全不同**，KiCad 新做封装 |
| 布线 | **点对点**（UG583 Table 45），字节组内等长；不要 fly-by，也不留第二颗的分支桩 |
| 速率 | DS925 Table 30：SFVC784 −1Q 单 rank LPDDR4 **最高 2400 Mb/s**（远低于颗粒 3733 MT/s）。PCB 按 2400 约束设计，首板固件用 2133，见 [`ddr-tf-headroom-2026-10-07.md`](ddr-tf-headroom-2026-10-07.md) |

`PS_DDR_CK0/CK1`、`CKE0/1`、`CS_N0/1`、`ODT0/1` 在 LPDDR4 模式下功能与 DDR4 不同，必须按控制器 LPDDR4 脚表重命名。

## 4. 从 TE0820 数字岛带走的要点

1. **ZU4EV 电源**：`VCCINT_VCU` 五球（U21/V20/V21/W21/Y21）独立供电，不要和 `VCCINT` 短接；不用 VCU 也要按 UG1075/UG583 接到规定电位。
2. **GTH 224**：SFVC784 仅这一组（RX/TX 见 [`xazu3eg-vs-xazu4ev-sfvc784.md`](xazu3eg-vs-xazu4ev-sfvc784.md)）。JESD 走这 4 lane；`MGTAVCC` / `MGTAVTT` / `MGTVCCAUX` 独立滤波。点负载已锁 `TPS82085SILR` ×5，见 [`mpsoc-te0820-tps82085-2026-09-24.md`](mpsoc-te0820-tps82085-2026-09-24.md)。
3. **去耦**：REV05 按 UG583 v1.23 把 4.7 µF 改成 10 µF 并加了电容，抄密度和就近过孔，不要抄 SoM 的 3.3 V 转换器型号。
4. **PS_AVCC / PS_AVTT**：模拟 PLL 轨与核电分开，Trenz REV04 已按 DS925 把 `PS_AVCC` 调到 0.85 V。
5. **装配图**：看 U1 与 U2/U3 的相对位置——DDR 必须贴在 Bank 504 一侧。LPDDR4 换封装后重新摆位，保持“短、对称、参考完整地平面”。
6. **不要**把 TE0820 的 CPLD 上电状态机搬过来；本板用库存 TPS3106 / PMIC 做 `POR_B`，9009 `RESETB` 晚于 AD9528 锁定。

## 5. KiCad 工程怎么用这份参考

工程仍计划放 `hardware/kicad/pascal-sdr-min/`。建议分页：

| 页 | 内容 | 参考 |
|----|------|------|
| 03–04 | MPSoC 电源、配置球、Bank | TE0820 电源/PS 页 + UG1085，电压按 12 V 树重画 |
| 05 | **LPDDR4**（新画） | 只借用 TE0820 的“Bank 504 在哪、×32 多宽”；网表按 LPDDR4 |
| 06 | QSPI / UART / ETH / JTAG | TE0820 的 MIO 分配可对照，PHY 用本板外购料 |
| 07 | GTH 224 → 9009 | TE0820 无射频；球位用 BSDL/UG1075 |
| 其余 | 12 V、AD9528、ADRV9009 | 与 Trenz 无关 |

不要用外部工具把 PDF 原理图“矢量化导入”当可编辑原理图。

## 6. 未决

- ~~LPDDR4 在 XA −1 的确定速率（DS925）尚未写死。~~ 10-07 已定：上限 2400，首板 2133（[`ddr-tf-headroom-2026-10-07.md`](ddr-tf-headroom-2026-10-07.md)）。
- 4 条 GTH 的 2TX+2RX vs ORx 时分尚未锁 lane 表。
- 公开包没有 SoM Gerber；叠层/阻抗按本板自己的层叠设计，只参考 Integration Guide 的常识（完整地、短回流）。
