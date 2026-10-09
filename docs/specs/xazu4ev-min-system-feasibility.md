# XAZU4EV 最小系统可行性分析（冻结方案）

日期：**2026-09-19**。结论：**可行**。本文件冻结三项架构决策，并给出信号完整性、带宽、固件与采购的完整论证。

| 项 | 冻结值 |
|----|--------|
| MPSoC | `XAZU4EV-1SFVC784Q`（一板预留 `XAZU5EV-SFVC784`） |
| JESD | **4 个 PL GTH：2 TX + 2 RX** |
| 内存 | **1 × D9WRW**（`MT53D512M32D2DS-053 AUT:D`），LPDDR4 **×32 单 rank，共 2 GB**（2026-09-21 改定，原 2 × D9WQZ 作废） |
| PCB | **10 层**（压缩方案；12 层更稳，8 层不做单板集成） |

对照文档：

- 数字岛参考：[`te0820-xazu4ev-lpddr4-reference.md`](te0820-xazu4ev-lpddr4-reference.md)
- 内存位宽约束：[`mpsoc-memory-selection-2026-09-16.md`](mpsoc-memory-selection-2026-09-16.md)、[`xazu3eg-vs-xazu4ev-sfvc784.md`](xazu3eg-vs-xazu4ev-sfvc784.md)
- 时钟：[`adrv9009-clock-chip-selection.md`](adrv9009-clock-chip-selection.md)
- 库存周边：[`current-bom-min-system-map.md`](current-bom-min-system-map.md)
- 框架分页：[`minimum-system-hardware-framework.md`](minimum-system-hardware-framework.md)（主控/GTH 以本文为准）

---

## 1. 总判

| 维度 | 判定 | 说明 |
|------|------|------|
| 封装 / GTH | **通过** | SFVC784 引出 4 路 GTH（≤12.5 Gb/s），正好铺满 2TX+2RX |
| 2T2R 200 MHz 双工 | **通过（需重打包）** | 官方 profile 默认 8 lane；TX 从 L=4 改为 L=2 后 4 lane 够用 |
| 并发 ORx | **不通过（本版不做）** | 4 serializer 上限下，2RX 已占满观测侧；ORx 走 TDD 链路共享 |
| LPDDR4 ×32 单片 | **通过** | DS891 / UG1075 / AR#68591：LPDDR4 仅 32 位；单 rank 2 GB 合法，且总线负载最轻 |
| Linux SDR 内存 | **勉强可用** | 2 GB 可跑 PetaLinux + 短缓冲；长采集偏紧，升级路径见 §5 |
| 10 层 SI | **条件通过** | SERDES 轻松；瓶颈在 LPDDR4 扇出与电源平面；须按 §6 叠层与分割规则 |
| 时钟 / 电源 / 周边 | **通过** | AD9528 + 库存电源链；与 4/8 lane 无关的部分沿用框架 |

**一句话**：本方案是「**同封装量产数字岛 + 减 lane 满带宽射频 + 10 层压缩叠层**」的产品最小系统，不是 8-lane SFVD784 满配板，也不是 TE0820 SoM 堆叠。

---

## 2. 系统框图（冻结）

```mermaid
flowchart LR
  VIN[12 V]
  MP[XAZU4EV SFVC784]
  DDR[1x D9WRW LPDDR4 x32]
  QSPI[QSPI]
  ETH[RGMII PHY]
  C9528[AD9528]
  VCXO[122.88 MHz VCXO]
  T9[ADRV9009]
  SMA[TX/RX SMA x4]

  VIN --> MP
  VIN --> C9528
  VIN --> T9
  MP --- DDR
  MP --- QSPI
  MP --- ETH
  VCXO --> C9528
  C9528 -->|DEV_CLK SYSREF| T9
  C9528 -->|MGTREFCLK SYSREF| MP
  MP -->|SPI RESETB GPIO| T9
  MP -->|SPI| C9528
  MP -->|4x GTH 2TX+2RX| T9
  T9 --- SMA
```

单板两区：数字（MPSoC / LPDDR4 / 电源 / 连接器）与射频（9009 / AD9528 / SMA）。地平面在数字–射频交界处连续，禁止用地磁珠切成孤岛。

---

## 3. MPSoC / 封装可行性

| 项 | 数据 | 来源 |
|----|------|------|
| 器件 | XAZU4EV，SFVC784，0.8 mm，23×23 mm | DS891 / UG1075 |
| PL GTH | **4**（封装引出；芯片最多 16） | UG1075 Table 1-2 |
| GTH 上限 | 本封装 **12.5 Gb/s** | DS891 |
| PS-GTR | 4（USB3/SATA/PCIe/DP/SGMII） | UG1085；**禁止接 JESD** |
| PL 规模 | ~192K 逻辑单元 / 88K LUT / 728 DSP | DS891 |
| VCU | 有；`VCCINT_VCU` **必须独立供电**（即使不用 VCU） | UG1075 / UG583 |
| 兼容升级 | 同焊盘可换 XAZU5EV-SFVC784（GTH 仍 4） | DS891 Table 6 |

与旧方案 `XAZU3TEG-SFVD784`（8 GTH）不兼容：C784 与 D784 焊盘不同，**无迁移退路**。选 SFVC784 即永久接受 4 lane。

数字岛可对照 TE0820-05（同 SFVC784 + ZU4EV 量产），但内存须按 LPDDR4 重画，见 [`te0820-xazu4ev-lpddr4-reference.md`](te0820-xazu4ev-lpddr4-reference.md)。

---

## 4. JESD / 4 GTH（2TX + 2RX）可行性

### 4.1 官方 profile 与重打包

no-OS 自带 `tx_bw200_ir245p76_rx_bw200_or245p76_…`（速率 `M × Np × 1.25 × f_IQ / L`，`Np=16`）：

| 通路 | 官方默认 | 本板冻结 |
|------|----------|----------|
| TX | M=4，L=4，245.76 MSPS → **4.92 Gb/s/lane** | **M=4，L=2 → 9.83 Gb/s/lane** |
| RX | M=4，L=2，245.76 MSPS → **9.83 Gb/s/lane** | **不变，L=2** |
| ORx | M=2，L=2 → 占用第 3–4 条 serializer | **无独立 lane**；TDD 与 RX **链路共享** |

lane 速率 9.83 Gb/s &lt; 9009 的 12.288 Gb/s、&lt; SFVC784 的 12.5 Gb/s。帧参数 `F=2M/L`：TX 改 L=2 后 `F=4`，`K=32`，`F×K=128` 合法。

**能力**：2T2R、**RX/TX 各约 200 MHz 全双工**（与官方 200 MHz profile 同采样率）。  
**放弃**：ORx 与 RX **并发**；TX/ORx 400 MHz 档（需 8 lane）。

### 4.2 Serializer 硬上限

UG-1295：Framer A+B 合计 ≤ **4 条 serializer**。即使 FPGA 有 8 个 GTH，9009 侧也无法同时跑「满宽 RX + 独立 ORx」而不砍 TX 或带宽。本板 4 GTH 与芯片 serializer 上限对齐，不是额外损失。

### 4.3 放弃并发 ORx 的具体损失

| 损失 | 程度 | 说明 |
|------|------|------|
| FDD 下外部 DPD / VSWR | **硬损失** | 链路共享是 TDD 特性；FDD 时 RX 占满链路，腾不出 ORx |
| TDD DPD | **可补救** | UG-1295 Link Sharing：同 framer、速率 1×/2×/4× 关系下 on-the-fly 改 M/S；需专用 stream file |
| ORx 当第三接收机并行扫描 | **硬损失** | 不能与主 RX 并行 |
| TX QEC / 外部 LO 泄漏跟踪 | **无损失** | 片内 ARM 用观测通路，不依赖 ORx→FPGA 的 JESD；PCB 仍须留耦合与 `ORX_TX_SEL` GPIO |
| 调试「边收边看自发」 | **变麻烦** | 须切模式 |

硬件仍打 ORx SMA 焊盘（可 DNP），便于下一版或固件切到 100 MHz + ORx 并发排法（固件改，硬件 SERDES 仍 4 对）。

### 4.4 固件工作量（最大风险之一）

ADI HDL / device tree / no-OS 默认 8 transceiver。本板必须改：

- Talise framer/deframer：`serializerLanesEnabled` / `deserializerLanesEnabled`
- `util_adxcvr` 例化数、JESD204 IP lane 数
- 可能的 stream file（尤其将来要 link sharing）

**板级建链必须实测**；JESD204B 参数合法 ≠ 链路一次成功。

### 4.5 时钟（与 4 lane 配套）

官方 200 MHz profile：`deviceClock_kHz = 245760`。AD9528 + **122.88 MHz VCXO**，至少四路 LVDS：

| 输出 | 负载 |
|------|------|
| DEV_CLK | 9009，**245.76 MHz** |
| SYSREF | 9009 |
| MGTREFCLK | GTH Quad 224 |
| PL SYSREF | JESD204 IP |

单 Quad，参考钟单路，比 8-lane 简单。

---

## 5. 双片 LPDDR4 ×32 可行性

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
| 速率 / 温度 | XA −1；按 DS925 上限降频（远低于颗粒 3733 MT/s）；AUT:D −40 ~ +125 °C |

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

32 位 LPDDR4 按 −1 档上限约 **~8–10 GB/s 量级**（以 DS925 为准写死）。2T2R 200 MHz streaming 收发合计约 **~4 GB/s** IQ，再加 Linux/DMA，余量不宽裕；须控制缓冲策略与 HP 口争用，发板后做内存压力测试。

---

## 6. 10 层 PCB / 信号完整性可行性

### 6.1 总判

| 接口 | 10 层难度 | 结论 |
|------|-----------|------|
| 4× JESD @9.83 Gb/s | 低 | 短距、单 Quad；标准 FR-4 足够 |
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
| L3 | **JESD 4 对 + AD9528 LVDS**（夹在 L2/L4） |
| L4 | **完整 GND** |
| L5 | LPDDR4 字节组 0/1 |
| L6 | PWR-A（核电、`VCCINT_VCU`、DDR 1.1 V、大电流） |
| L7 | PWR-B（IO、模拟、MGT、9009 分轨） |
| L8 | LPDDR4 字节组 2/3 + CA |
| L9 | GND 或低速回流 |
| L10 | 底层：低速、去耦、部分扇出 |

阻抗目标：100 Ω 差分（JESD / LVDS / LPDDR4），50 Ω 单端 RF。打样介质钉嘉立创生益 **S1000-2M（TG170）**、1.6 mm、内外 1 oz，见 [`jlcpcb-hdi-prototype-process.md`](jlcpcb-hdi-prototype-process.md)；与「370HR 级高 Tg FR-4」同类，线宽按该叠厚由板厂回填。SERDES 通道插损按 4 英寸量级，GTH CTLE 可覆盖。一阶盲孔 + 盘中孔与 R5 一致。

### 6.3 必须遵守的 SI/PI 规则

1. L2/L4 在 SoC–DRAM–GTH 区**禁止分割**。
2. PWR 分割缝**不得**横穿 L5/L8 上 DDR 走线投影。
3. 同一字节组 DQ/DQS/DM **同层**（UG583）；扇出区除外。
4. SERDES 优先只走 L3；换层 50 mil 内补地过孔；AC 电容靠接收端。
5. 单 rank **点对点**（UG583 Table 45 拓扑），**禁止**抄 DDR4 fly-by / VTT，也不要为“将来加第二颗”预留分支桩。
6. 发板前：**LPDDR4 眼图 + PDN**；有条件再跑 9.83 Gb/s 通道仿真。

### 6.4 相对 12 层的代价

少一地、少一干净低速层；DDR 第二组一侧可能参考电源平面；低速挤表层/底层。用仿真与严格分割纪律换两层成本。

---

## 7. 电源 / 时钟 / 外设（摘要）

与 [`minimum-system-hardware-framework.md`](minimum-system-hardware-framework.md) 一致，本处只列冻结要点：

| 子系统 | 冻结 |
|--------|------|
| 输入 | 12 V，库存 DC 座 |
| 核电 | LP87525 或 LTM/TPSM 二选一 + **独立 `VCCINT_VCU`** |
| 多轨 | ADP5056 |
| 9009 模拟 | MAX8902B 1.3/1.8 V；LP3981 3.3 V |
| POR | TPS3106 |
| PS_REF | 库存 33.333 MHz |
| 启动 | **2 × `MT25QU01GBBB8E12-0AUT`（`RW320`）**，1.8 V，dual-parallel = 256 MB，**QSPI32**；JTAG（FTSH）；UART（可先 FT232 模块） |
| 网口 | RGMII PHY（外购）；PS-GTR 本版可不启用 |
| RF | TX/RX 各 2 SMA；ORx 打盘；匹配频段封面写死 |

---

## 8. 风险登记

| ID | 风险 | 等级 | 缓解 |
|----|------|------|------|
| R1 | TX L=2 重打包后 JESD 建链失败 | 高 | 预留示波器/眼图测试点；对照 ZU11EG 时钟/SYSREF 思路；保留回退 100 MHz profile |
| R2 | LPDDR4 训练/降频 | 中 | 按 UG583 Table 45 点对点布线；DS925 写死速率；首板内存压力测试 |
| R3 | 2 GB 跑 Linux 长采集不足 | 中 | 缓冲策略；BOM 预留 4 GB 单片焊盘兼容（若球图允许） |
| R4 | 10 层电源切缝破坏 DDR 参考 | 高 | 叠层冻结 + 分割评审 + PI 仿真 |
| R5 | 0.8 mm 扇出不开 | 高 | via-in-pad / HDI；参考 TE0820 朝向 |
| R6 | FDD + 外部 DPD 需求出现 | 中 | 本架构不满足；需 8 GTH 或降带宽换 ORx lane |
| R7 | XA 交期 / 库存 XCZU4EG 封装不符 | 中 | 外购核球图；勿用不明封装库存顶替 |

---

## 9. 验收标准（首板）

1. 空载电源时序与各轨电压符合 UG1085 / 9009 手册。  
2. JTAG 认到 XAZU4EV；UART 出字；LPDDR4 通过 memtest。  
3. AD9528 锁相；245.76 MHz DEV_CLK / SYSREF / MGTREFCLK 波形合格。  
4. Talise 初始化、CLKPLL 锁定。  
5. **4 lane JESD 建链**（2TX+2RX），PRBS/ IQ 环回。  
6. 单音 TX、RX 频谱/EVM 达实验室门限（封面频段）。  
7. PetaLinux 启动后可用内存 ≥ 阈值阈值（建议 ≥ 800 MB free 作为警戒）。

---

## 10. 最终结论

| 问题 | 答案 |
|------|------|
| 10 层 + 4 GTH(2TX2RX) + 双片 LPDDR4×32 是否可行？ | **是，条件通过** |
| 能否 2T2R 200 MHz 全双工？ | **能**（TX 重打包 L=2；须板级验证） |
| 能否并发 ORx / FDD-DPD？ | **不能**（本版明确放弃） |
| Linux SDR 内存是否充裕？ | **2 GB 可用但不宽裕**；长采集建议后续升 4 GB |
| 是否推荐立刻投板？ | 原理图 + 叠层/分割评审 + SI/PI 仿真通过后再投；**不要**在未改 Talise/HDL lane 表前假定固件开箱即用 |

本文冻结后，硬件与固件以 **XAZU4EV / 4 lane / 1×D9WRW / 10 层** 为唯一基线；旧文档中「最小系统须 8 GTH / SFVD784」仅适用于**另一条**满配产品线，不再描述本板。
