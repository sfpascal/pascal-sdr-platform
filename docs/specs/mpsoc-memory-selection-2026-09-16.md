# XA MPSoC + 内存选型（2026-09-16）

评估对象：ADRV9009 + SFVC784 四组候选。结论：**FPGA 选方案 4 的 XAZU4EV；内存选 1 × D9WRW（2026-09-21 改定，此前为成对 D9WQZ）。**

## 硬约束

UG1075 Table 1-2（SFVC784）：

| 器件 | PS-GTR | PL GTH | PL GTY |
|------|--------|--------|--------|
| XAZU2EG | 4 | **0** | 0 |
| XAZU3EG | 4 | **0** | 0 |
| XAZU4EV | 4 | **4**（≤12.5 Gb/s） | 0 |

ADRV9009 数字口只有 JESD204B。PS-GTR 不能当 JESD PHY。因此方案 1–3 在本封装下无法接 ADRV9009。

ADI 默认 HDL：TX L=4、RX L=2、ORx L=2（按 8 transceiver 例化）。4 GTH 需改为 **2 TX + 2 RX**，ORx 时分到 RX；满带宽 200 MHz 双工做不到。

## 内存解码

丝印按 Micron FBGA 标记库核对（2026-09-18 复核，原表容量记高了一倍）：

| 丝印 | 器件 | 组织 | 容量 |
|------|------|------|------|
| IS46QR16256B | 车规 DDR4 | 256M×16，4 Gb | 512 MB；4 颗才够 64-bit 2 GB |
| D9WSF | MT53E128M32D2DS-053 AUT | 128M×32，4 Gb | **512 MB** ×32 |
| D9WQZ | MT53E256M32D2DS-053 AUT | 256M×32，8 Gb | **1 GB** ×32 |
| D9XFS | MT53D512M16D1DS-046 AAT | 512M×16，8 Gb | 1 GB **×16** |
| D9WRW | MT53D512M32D2DS-053 AUT | 512M×32，16 Gb | **2 GB** ×32 |

方案 4 两颗美光位宽不同，不能混插。

## LPDDR4 只能走 32 位

DS891：PS DDR 控制器对 DDR4 / DDR3 / DDR3L / LPDDR3 支持 32 位和 64 位，**对 LPDDR4 只支持 32 位**。UG1075 Table 2-3 的 LPDDR4 受支持配置也只有 32 位 1rank、32 位 1rank+ECC、32 位 2rank、32 位 2rank+ECC 四种，没有 64 位。

因此"两颗 LPDDR4 拼 ×64"在本平台不成立，与器件和封装无关。要 64 位只能用 DDR4 / DDR3L / LPDDR3。

## 推荐 BOM

- MPSoC：`XAZU4EV-1SFVC784Q`（或对应 -1I，以车规等级为准）
- DRAM：**1 × `MT53D512M32D2DS-053 AUT:D`（丝印 D9WRW），PS LPDDR4 ×32、单 rank、共 2 GB**（2026-09-21 定案）
  - 统一 LPDDR4/LPDDR4X 器件，`:D` 在 **1.10 V VDDQ 即标准 LPDDR4**，不用 4X 的 0.6 V；VDD1 1.8 V / VDD2 1.1 V
  - 512M32 = 2 通道 × 16，`D2` = 512M16 × 2 die，**单 rank**；3733 Mb/s；AUT:D −40 ~ +125 °C
  - 封装 200-ball WFBGA 10 × 14.5 × 0.8 mm（`DS`），与原 D9WQZ 同焊盘
  - **ZQ0 一颗 240 Ω 到 VDDQ**（Micron Fig. 3 双 die 单 rank 只有 ZQ0；A8 为 NC；10-09 更正）
- 作废方案（2026-09-18 ~ 09-21 曾冻结）：2 × `MT53E256M32D2DS-053 AUT`（D9WQZ），×32 双 rank 共 2 GB
- 要带宽翻倍只能换协议：4 × IS46QR16256B 组 DDR4 ×64（2 GB，−1 档 2400 MT/s）

**为什么从 2 × D9WQZ 改成 1 × D9WRW（2026-09-21）**：两颗 D9WQZ 共用 32 位总线、靠 CS0/CS1 分 rank，属 UG1075 Table 2-3 的 `32-bit 2Rank`，配置本身合法，但走线上是**两颗封装的多点分支**——UG583 无 ECC 的两张表（Table 45 SDP、Table 46 DDP）都只假定一颗 BGA 负载，我们这种形态没有现成规则可套，只能借 with-ECC 拓扑的片间段/stub/40 Ω 端接并自行仿真。改用单封装单 rank 后直接落回 Table 45 点对点，负载更轻、器件少一颗、且不用新画封装。详见 [`lpddr4-routing-rules-ug583.md`](lpddr4-routing-rules-ug583.md) §8。

> **2026-09-21 走线侧复核**（详见 [`lpddr4-routing-rules-ug583.md`](lpddr4-routing-rules-ug583.md) §8）：Micron 汽车级手册确认 `256M32D2` 是「双 die / 双通道 / **单 rank**」，故 2 颗 = 2 rank / 2 GB 的判断成立。但 UG583 无 ECC 的两张表（Table 45 SDP、Table 46 DDP）**都假定只有一颗 BGA 负载**，本板把 CA/CK/CS/CKE 拉到两颗封装属多点分支，没有现成走线表可套，只能借用 with-ECC 拓扑的片间段（≤1.5 in）、stub（≤0.5 in）与 40 Ω 端接，且 DQ 分支仍需仿真自证。从可证性看，替代方案「1 × D9WRW 单封装 2 GB」明显更稳，建议在叠层/选型评审上重新对比（需先确认 `MT53D` 前缀是 LPDDR4 还是 LPDDR4X）。

XA 仅有 -1/-1LV/-1Q。DDR4 按 2400 MT/s、LPDDR4 按 DS925 的上限降频（远低于 D9WRW 器件本身 3733 MT/s 的能力）。ZU4EV 的 VCU 本产品不用，`VCCINT_VCU` 仍须按数据手册连接。
