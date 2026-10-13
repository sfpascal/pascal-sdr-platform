# XAZU4EV 最小系统可行性分析（冻结方案）

日期：**2026-09-19**。结论：**可行**。本文件冻结三项架构决策，并给出信号完整性、带宽、固件与采购的完整论证。

> ⚠ **2026-10-10 更正（按原理图定稿同步）**：本文 09-19 关于 JESD 的结论有误，已就地改正；其余历史分析保留。依据 [`system-doc-audit-2026-10-10.md`](system-doc-audit-2026-10-10.md)、`hardware/pinout/pascal_pl_pins.csv`、官方 profile `talise_config.c`。
>
> 1. **GTH 不是 2TX+2RX**：SFVC784 的 4 个 GTH 是 4 个**全双工**通道，收发各 4 lane，原理图全部接到 9009（gth_rx0–3 ← SERDOUTA–D，gth_tx0–3 → SERDINA–D）。
> 2. **不需要 TX 重打包**：官方 200 MHz profile 为 RX L=2（serializer `0x03`，9.8304 Gb/s）+ ORx L=2（`0x0C`，4.9152 Gb/s）+ TX L=4（deserializer `0x0F`，4.9152 Gb/s），原样可用。
> 3. **ORx 可以与 RX 并发**：RX 与 ORx 合计 4 条 serializer，正好在 9009 上限内；是否启用由固件 profile 决定。原 §4.3「放弃并发 ORx 的损失」不成立。
> 4. **`VCCINT_VCU` 不是必须供电**：UG583 允许不用 VCU 时接地；本板独立供 0.90 V 是设计选择。
> 5. §2 框图、§7 器件表已换成现行设计（USB-C PD 9–15 V、OCXO/AD9545 时钟链、无板载 RGMII PHY、GPPO 射频座）；内存为**单片** D9WRW，首板 LPDDR4-2133。
>
> 现行设计以原理图生成脚本 `hardware/kicad/tools/pages/p*.py` 与 [`minimum-system-hardware-framework.md`](minimum-system-hardware-framework.md)（10-10 同步）为准。

| 项 | 冻结值 |
|----|--------|
| MPSoC | `XAZU4EV-1SFVC784Q`（一板预留 `XAZU5EV-SFVC784`） |
| JESD | **4 个 PL GTH 全双工：收发各 4 lane**（~~2 TX + 2 RX~~，10-10 更正） |
| 内存 | **1 × D9WRW**（`MT53D512M32D2DS-053 AUT:D`），LPDDR4 **×32 单 rank，共 2 GB**（2026-09-21 改定，原 2 × D9WQZ 作废） |
| PCB | **10 层**（压缩方案；12 层更稳，8 层不做单板集成） |

对照文档：

- 数字岛参考：[`te0820-xazu4ev-lpddr4-reference.md`](te0820-xazu4ev-lpddr4-reference.md)
- 内存位宽约束：[`mpsoc-memory-selection-2026-09-16.md`](mpsoc-memory-selection-2026-09-16.md)、[`xazu3eg-vs-xazu4ev-sfvc784.md`](xazu3eg-vs-xazu4ev-sfvc784.md)
- 时钟：[`adrv9009-clock-chip-selection.md`](adrv9009-clock-chip-selection.md)、[`clock-tree-2026-10-10.html`](clock-tree-2026-10-10.html)
- 库存周边：[`current-bom-min-system-map.md`](current-bom-min-system-map.md)
- 框架分页：[`minimum-system-hardware-framework.md`](minimum-system-hardware-framework.md)

---

## 1. 总判

| 维度 | 判定 | 说明 |
|------|------|------|
| 封装 / GTH | **通过** | SFVC784 引出 4 路全双工 GTH（≤12.5 Gb/s），收发各 4 lane 全接 9009 |
| 2T2R 200 MHz 双工 | **通过（官方 profile 原样）** | RX L=2 + ORx L=2 + TX L=4 正好用满 4 RX + 4 TX lane。~~需 TX 重打包~~（10-10 更正） |
| 并发 ORx | **通过（固件可选）** | RX 2 + ORx 2 = 4 条 serializer，在 9009 上限内。~~不通过（本版不做）~~（10-10 更正） |
| LPDDR4 ×32 单片 | **通过** | DS891 / UG1075 / AR#68591：LPDDR4 仅 32 位；单 rank 2 GB 合法，且总线负载最轻 |
| Linux SDR 内存 | **勉强可用** | 2 GB 可跑 PetaLinux + 短缓冲；长采集偏紧，升级路径见 §5 |
| 10 层 SI | **条件通过** | SERDES 轻松；瓶颈在 LPDDR4 扇出与电源平面；须按 §6 叠层与分割规则 |
| 时钟 / 电源 / 周边 | **通过** | OCXO + AD9545 + AD9528；电源见 §7 |

**一句话**：本方案是「**同封装量产数字岛 + 4 lane 全双工满带宽射频 + 10 层压缩叠层**」的产品最小系统，不是 8-lane SFVD784 满配板，也不是 TE0820 SoM 堆叠。

---

## 2. 系统框图（10-10 更新为现行设计）

```mermaid
flowchart LR
  VIN[USB-C PD x2 9-15 V / Nano-Fit -> eFuse]
  MP[XAZU4EV SFVC784]
  DDR[1x D9WRW LPDDR4 x32]
  QSPI[QSPI x2]
  GTR[PS-GTR: M.2 PCIe x2 / USB3 / B2B]
  OCXO[OCXO 38.88 MHz]
  C9545[AD9545]
  C9528[AD9528]
  VCXO[122.88 MHz VCXO]
  T9[ADRV9009]
  RF[GPPO TX/RX x4，ORx x2 首板实贴]

  VIN --> MP
  VIN --> C9528
  VIN --> T9
  MP --- DDR
  MP --- QSPI
  MP --- GTR
  OCXO --> C9545
  C9545 -->|30.72 MHz REFA| C9528
  VCXO --> C9528
  C9528 -->|DEV_CLK SYSREF| T9
  C9528 -->|MGTREFCLK FSYSREF| MP
  MP -->|SPI RESET_B GPIO| T9
  MP -->|SPI| C9528
  MP -->|GTH 4 TX + 4 RX| T9
  T9 --- RF
```

板上无以太网 PHY：GEM3 经 EMIO 出 RGMII 到扩展 B2B J1301。单板两区：数字（MPSoC / LPDDR4 / 电源 / 连接器）与射频（9009 / AD9528 / 射频座）。地平面在数字–射频交界处连续，禁止用地磁珠切成孤岛。

---

## 3. MPSoC / 封装可行性

| 项 | 数据 | 来源 |
|----|------|------|
| 器件 | XAZU4EV，SFVC784，0.8 mm，23×23 mm | DS891 / UG1075 |
| PL GTH | **4**（封装引出；芯片最多 16） | UG1075 Table 1-2 |
| GTH 上限 | 本封装 **12.5 Gb/s** | DS891 |
| PS-GTR | 4（USB3/SATA/PCIe/DP/SGMII） | UG1085；**禁止接 JESD** |
| PL 规模 | ~192K 逻辑单元 / 88K LUT / 728 DSP | DS891 |
| VCU | 有；`VCCINT_VCU` 须独立成轨、不能与其它轨合并，**不用 VCU 时可接地**（UG583 p10）。本板选择独立供 0.90 V | UG583 |
| 兼容升级 | 同焊盘可换 XAZU5EV-SFVC784（GTH 仍 4） | DS891 Table 6 |

与旧方案 `XAZU3TEG-SFVD784`（8 GTH）不兼容：C784 与 D784 焊盘不同，**无迁移退路**。选 SFVC784 即永久接受 4 个 GTH 通道。

数字岛可对照 TE0820-05（同 SFVC784 + ZU4EV 量产），但内存须按 LPDDR4 重画，见 [`te0820-xazu4ev-lpddr4-reference.md`](te0820-xazu4ev-lpddr4-reference.md)。

---

## 4. JESD / 4 GTH（收发各 4 lane）可行性

### 4.1 官方 profile 原样使用（10-10 重写）

no-OS 自带 `tx_bw200_ir245p76_rx_bw200_or245p76_orx_bw200_or245p76_dc245p76`（速率 `M × Np × 1.25 × f_IQ / L`，`Np=16`）：

| 通路 | 官方 profile（`talise_config.c`） | 线速 | 本板 GTH |
|------|-----------------------------------|------|----------|
| RX | M=4，L=2，F=4，serializer `0x03` | **9.8304 Gb/s** × 2 | FPGA RX0/1 ← SERDOUTA/B |
| ORx | M=2，L=2，F=2，serializer `0x0C` | **4.9152 Gb/s** × 2 | FPGA RX2/3 ← SERDOUTC/D |
| TX | M=4，L=4，F=2，deserializer `0x0F` | **4.9152 Gb/s** × 4 | FPGA TX0–3 → SERDINA–D |

三条链路 K=32，LMFC 7.68 MHz；最高线速 9.8304 Gb/s &lt; 9009 的 12.288 Gb/s、&lt; SFVC784 的 12.5 Gb/s。

**能力**：2T2R、RX/TX 各约 200 MHz 全双工，**ORx 可与 RX 并发**；不需要改 lane 数或帧参数。
**仍不具备**：TX/ORx 400 MHz 档（需更多 lane，属 8 GTH 产品线）。

~~TX 从 L=4 重打包为 L=2 @ 9.83 Gb/s；ORx 无独立 lane，TDD 与 RX 链路共享~~（09-19 结论，误把 4 个全双工 GTH 当成 2 收 2 发，10-10 作废）。

### 4.2 Serializer 上限

UG-1295：Framer A+B 合计 ≤ **4 条 serializer**。RX（L=2）+ ORx（L=2）= 4，正好用满；TX 用 4 条 deserializer。本板 4 个全双工 GTH 与 9009 的 4 serializer + 4 deserializer 一一对齐，没有额外损失。

### 4.3 ~~放弃并发 ORx 的具体损失~~（10-10 删除）

原表基于"ORx 无 lane"的错误前提，已删除。现行：ORx 有独立的 2 条 lane，FDD 外部 DPD、ORx 并行观测都可由固件 profile 打开；硬件 ORx 链路首板全装，差分侧 100 pF AC 耦合、并联 0 Ω DNP。

### 4.4 固件工作量（最大风险之一）

ADI HDL / device tree / no-OS 默认按 ZU11EG 等 8 transceiver 平台。本板须对齐：

- Talise framer/deframer：按选定 profile 的 `serializerLanesEnabled` / `deserializerLanesEnabled`（官方 profile 可原样用）
- `util_adxcvr` 例化数、JESD204 IP lane 数与线速：验证用 HDL `firmware/hdl/pl/build_pl.tcl` 目前按 **4 lane @ 9.8304 Gb/s** 设置，**须与选定 profile 对齐**（官方 profile 下 TX / ORx 为 4.9152 Gb/s）
- 可能的 stream file

**板级建链必须实测**；JESD204B 参数合法 ≠ 链路一次成功。

### 4.5 时钟（与 4 lane 配套）

官方 200 MHz profile：`deviceClock_kHz = 245760`。参考链 OCXO 38.88 MHz → AD9545（30.72 MHz）→ AD9528 + **122.88 MHz VCXO**，四路 LVDS（详见 [`clock-tree-2026-10-10.html`](clock-tree-2026-10-10.html)）：

| 输出 | 负载 |
|------|------|
| OUT0 DEV_CLK | 9009，**245.76 MHz** |
| OUT5 SYSREF | 9009 |
| OUT12 GTH0 | GTH Quad 224 `MGTREFCLK0`，245.76 MHz |
| OUT6 FSYSREF | PL bank 65，JESD204 IP |

单 Quad，参考钟单路，比 8-lane 简单。

---

## 5. 单片 LPDDR4 ×32 可行性

> 标题原为「双片」，2026-09-21 起为单片 D9WRW。

### 5.1 为何不是 ×64

- DS891：LPDDR4 **仅 32 位**总线；DDR4/DDR3/LPDDR3 才有 64 位。
- AR#68591：GUI 无 LPDDR4 ×64；硬件不支持。
- UG1075 Table 2-3：仅 32-bit 1rank / 1rank+ECC / 2rank / 2rank+ECC。
- PL MIG：**无** LPDDR4 软核，不能把第二颗挂到 PL「凑 64 位」。

### 5.2 冻结配置

| 项 | 值 |
|----|-----|
| 丝印 / 订货 | **D9WRW / `MT53D512M32D2DS-053 AUT:D`**（2026-09-21 改定） |
| 单颗 | 512M×32 = **16 Gb = 2 GB**（双 die 双通道，各 512M16） |
| 拓扑 | **单 rank 点对点**：CS0_A/CS0_B、CKE0_A/CKE0_B；DQ[31:0] 直连一颗 BGA |
| 电源 | 1.1 V VDD2/VDDQ（`:D` 取 LPDDR4 1.10 V 模式，**不用 LPDDR4X 0.6 V**），1.8 V VDD1；**无 VTT** |
| 校准 | **ZQ0（A5）240 Ω 到 VDDQ**（Micron Fig. 3 双 die 单 rank 只有 ZQ0；ZQ1 只在四 die 双 rank 料上，A8 为 NC；10-09 更正）；FPGA 侧 ZQ 240 Ω 到 GND |
| 封装 | 200-ball WFBGA 10 × 14.5 × 0.8 mm（`DS`），与原 D9WQZ 同焊盘 |
| 速率 / 温度 | XA −1；DS925 Table 30 规定 SFVC784 单 rank 上限 2400 Mb/s。**首板固件 LPDDR4-2133**（`ps8_config.tcl`），**PCB 按 2400 约束设计**；AUT:D −40 ~ +125 °C |

### 5.3 Linux SDR 容量评估

| 用途 | 粗算 |
|------|------|
| PetaLinux + 用户态 DSP | 约 0.7–1.5 GB |
| 2RX @245.76 MSPS、16-bit I/Q | ≈ **2 GB/s**；100 ms ≈ 200 MB |
| 2 GB 总容量 | OS 占半后，环形缓冲约数百毫秒满速 |

**判定**：跑 Linux SDR **可以开机与短捕获**；长录、大缓冲偏紧。升级路径（不改本版冻结）：

1. 换 **1 × `MT53E1G32D2FW-046 AUT:B`（Rev B / Z42M）** → 单封装 **4 GB**（LPDDR4 上限，AR#000036246）；该件是**双 rank**（CS0/CS1），焊盘为 200-ball TFBGA 1.1 mm（`FW`），与本版 `DS` 封装不同，须重核球图与走线。
2. 或改 **DDR4 ×64**（4×x16）换带宽与容量——电源与布线全改，属下一版。

本版 **采用 1 × D9WRW**（2026-09-21 定案）。改用单封装单 rank 的理由见 [`lpddr4-routing-rules-ug583.md`](lpddr4-routing-rules-ug583.md) §8：双封装双 rank 的 CA/CK 分支不在 UG583 无 ECC 表的覆盖内，无法按现成规则自证。

### 5.4 带宽粗算

32 位 LPDDR4 首板 **2133 MT/s × 4 B ≈ 8.5 GB/s** 峰值（升 2400 后 ≈ 9.6 GB/s）。2T2R 200 MHz streaming 收发合计约 **~4 GB/s** IQ（开 ORx 再加约 1 GB/s），再加 Linux/DMA，余量不宽裕；须控制缓冲策略与 HP 口争用，发板后做内存压力测试。

---

## 6. 10 层 PCB / 信号完整性可行性

### 6.1 总判

| 接口 | 10 层难度 | 结论 |
|------|-----------|------|
| 8 对 JESD（RX 9.8304 / TX、ORx 4.9152 Gb/s） | 低 | 短距、单 Quad；标准 FR-4 足够 |
| AD9528 四对 LVDS | 低 | 与 SERDES 同层夹地 |
| LPDDR4 ×32 单 rank | **中** | 字节组同层 + 等长 + 完整参考；点对点，无分支桩 |
| 多电源轨 + RF | **高** | 2 个电源层须精心分岛 |
| 0.8 mm SFVC784 扇出 | **高** | 建议 via-in-pad / 一阶盲孔 |

**结论：10 层可行（条件通过）**；属压缩方案。8 层单板集成不可行；12 层更稳。

### 6.2 冻结叠层

| 层 | 用途 |
|----|------|
| L1 | 表层：BGA 扇出、去耦、RF、连接器 |
| L2 | **完整 GND**（RF/SERDES 主参考，禁止分割） |
| L3 | **JESD 8 对 + AD9528 LVDS + USB3 / PCIe**（夹在 L2/L4） |
| L4 | **完整 GND** |
| L5 | LPDDR4 字节组 0/1 |
| L6 | PWR-A（核电、`VCCINT_VCU`、DDR 1.1 V、大电流） |
| L7 | PWR-B（IO、模拟、MGT、9009 分轨） |
| L8 | LPDDR4 字节组 2/3 + CA |
| L9 | GND 或低速回流 |
| L10 | 底层：低速、去耦、部分扇出 |

阻抗目标与线宽按现行叠层 **`JLCH101611Y1-2116`** 的 netclass（[`stackup-impedance-10l-2026-09-22.md`](stackup-impedance-10l-2026-09-22.md) §6）：JESD / LVDS 100 Ω 差分（L3 3.7/10/3.7 mil）；USB3 90 Ω；PCIe 85 Ω；**LPDDR4 单端 39 Ω / 差分 76 Ω**（L5 6.3 mil、5.4/6/5.4；L8 7.0 mil、6.0/6/6.0）；RF 50 Ω 单端（L1 7.0 mil）。~~LPDDR4 走 100 Ω 差分；线宽由板厂回填~~（10-10 更正）。介质与工艺见 [`jlcpcb-fab-reply-2026-09-23.md`](jlcpcb-fab-reply-2026-09-23.md)。SERDES 通道插损按 4 英寸量级，GTH CTLE 可覆盖。一阶盲孔 + 盘中孔与 R5 一致。

### 6.3 必须遵守的 SI/PI 规则

1. L2/L4 在 SoC–DRAM–GTH 区**禁止分割**。
2. PWR 分割缝**不得**横穿 L5/L8 上 DDR 走线投影。
3. 同一字节组 DQ/DQS/DM **同层**（UG583）；扇出区除外。
4. SERDES 优先只走 L3；换层 50 mil 内补地过孔；AC 电容靠接收端。
5. 单 rank **点对点**（UG583 Table 45 拓扑），**禁止**抄 DDR4 fly-by / VTT，也不要为“将来加第二颗”预留分支桩。
6. 发板前：**LPDDR4 眼图 + PDN**；有条件再跑 9.8304 Gb/s 通道仿真。

### 6.4 相对 12 层的代价

少一地、少一干净低速层；DDR 第二组一侧可能参考电源平面；低速挤表层/底层。用仿真与严格分割纪律换两层成本。

---

## 7. 电源 / 时钟 / 外设（摘要，10-10 换成现行器件）

现行器件以原理图（`frame_data.py`）与 [`power-budget-2026-09-25.md`](power-budget-2026-09-25.md) 为准。~~12 V DC 座、LP87525 / LTM、ADP5056、MAX8902B、LP3981、TPS3106、库存 33.333 MHz、RGMII PHY、SMA~~（09-19 旧表，作废）。

| 子系统 | 现行 |
|--------|------|
| 输入 | USB-C PD：`TPS25730D` ×2，协商 **9–15 V**；Nano-Fit 测试口；eFuse `TPS259474L` → SYS |
| 监管 | `STM32G071` 监管 MCU（PD 判功率、放开 `EN_SYS_N`、按键开机、风扇、`PS_MODE` 覆盖） |
| 数字中间轨 | `TPS65400-Q1`：5V_DIG / 1.1 V / 1.8V_DIG / 3.3V_DIG |
| 核电 | `MPM3860`（VCCINT 0.85 V）+ `TPS82085` ×7（PSINTLP / PSINTFP+DDR / INT_IO+BRAM / **VCCINT_VCU 0.90 V** / MGTAVCC / MGTAVTT / PS_MGTRAVCC）；`TPS72012` → VCC_PSPLL |
| 射频 / 时钟 | `TPS62916` → 1P3_RF（9009 七条 1.3 V 子域经铁氧体）；`TPS62913` ×3（2V1_PRE / 3V6_PRE / 3V3_SSD）；`NCV59744` ×6（1.8V_TX / 1.8V_BB+IF / 1.8V_AD9545 / 3P3V_CLK1 / 3P3V_VCXO / 3P3V_OCXO） |
| POR | `TPS3808G01` → PS_POR_B |
| 时钟 | `ROM1490X` OCXO → `AD9545` → `AD9528` + `CVHD-950X` VCXO；`9FGV0241` → GTR / M.2 100 MHz；PS_REF `VCC1-H3D-33M3333000`（1.8 V，33.3333 MHz） |
| 启动 / 调试 | **2 × `MT25QU01GBBB8E12-0AUT`（`RW320`）**，1.8 V，dual-parallel = 256 MB，**QSPI32**；`TC2050-IDC-NL`（PS JTAG + UART0） |
| 网口 | 板上无 PHY；GEM3 经 EMIO 出 RGMII 到扩展 B2B J1301 |
| PS-GTR | lane0/1 PCIe Gen2 ×2 → M.2；lane2 USB3（`HD3SS3212`）；lane3 → J1302 |
| RF | `TCM1-83X+` 巴伦 + **`GPPO-JHD12`** 板端座：TX/RX/ORx 六路首板全装 |

---

## 8. 风险登记

| ID | 风险 | 等级 | 缓解 |
|----|------|------|------|
| R1 | JESD 建链失败（RX 9.8304 Gb/s；HDL 线速与 profile 不一致） | 高 | HDL 与 profile 对齐；预留示波器/眼图测试点；对照 ZU11EG 时钟/SYSREF 思路；保留回退 100 MHz profile。~~TX L=2 重打包~~（已不需要） |
| R2 | LPDDR4 训练/降频 | 中 | 按 UG583 Table 45 点对点布线；首板 2133，PCB 按 2400；首板内存压力测试 |
| R3 | 2 GB 跑 Linux 长采集不足 | 中 | 缓冲策略；4 GB 只能换 `FW` 封装双 rank 料并改版（见 §5.3），本版不留兼容焊盘 |
| R4 | 10 层电源切缝破坏 DDR 参考 | 高 | 叠层冻结 + 分割评审 + PI 仿真 |
| R5 | 0.8 mm 扇出不开 | 高 | via-in-pad / HDI；参考 TE0820 朝向 |
| R6 | FDD + 外部 DPD 需求出现 | 低 | ORx 有独立 lane 且首板已装；外部 PA 反馈仍须增加定向耦合、衰减/限幅和固件时分调度 |
| R7 | XA 交期 / 库存 XCZU4EG 封装不符 | 中 | 外购核球图；勿用不明封装库存顶替 |

---

## 9. 验收标准（首板）

1. 空载电源时序与各轨电压符合 UG1085 / 9009 手册。  
2. JTAG 认到 XAZU4EV；UART 出字；LPDDR4 通过 memtest。  
3. AD9545 / AD9528 锁相；245.76 MHz DEV_CLK / SYSREF / MGTREFCLK 波形合格。  
4. Talise 初始化、CLKPLL 锁定。  
5. **JESD 建链**（RX L=2、ORx L=2、TX L=4），PRBS/ IQ 环回。  
6. 单音 TX、RX 频谱/EVM 达实验室门限（封面频段）。  
7. PetaLinux 启动后可用内存 ≥ 阈值（建议 ≥ 800 MB free 作为警戒）。

---

## 10. 最终结论

| 问题 | 答案 |
|------|------|
| 10 层 + 4 GTH（收发各 4 lane）+ 单片 LPDDR4 ×32 是否可行？ | **是，条件通过** |
| 能否 2T2R 200 MHz 全双工？ | **能**（官方 profile 原样，不需重打包；须板级验证） |
| 能否并发 ORx / FDD-DPD？ | **能**（RX + ORx 共 4 条 serializer，固件 profile 决定；~~不能~~ 10-10 更正） |
| Linux SDR 内存是否充裕？ | **2 GB 可用但不宽裕**；长采集需改版换 4 GB |
| 是否推荐立刻投板？ | 原理图 + 叠层/分割评审 + SI/PI 仿真通过后再投；**不要**在 HDL lane 线速与 Talise profile 对齐前假定固件开箱即用 |

本文冻结后，硬件与固件以 **XAZU4EV / 4 个全双工 GTH（收发各 4 lane）/ 1×D9WRW / 10 层** 为唯一基线；旧文档中「最小系统须 8 GTH / SFVD784」仅适用于**另一条**满配产品线，不再描述本板。
