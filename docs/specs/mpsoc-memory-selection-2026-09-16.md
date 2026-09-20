# XA MPSoC + 内存选型（2026-09-16）

评估对象：ADRV9009 + SFVC784 四组候选。结论：**FPGA 选方案 4 的 XAZU4EV；内存改用方案 3 的成对 D9WQZ。**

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
- DRAM：2 × `MT53E256M32D2DS-053 AUT`（丝印 D9WQZ），**PS LPDDR4 ×32、双 rank、共 2 GB**（2026-09-18 定，见下）
- 同容量更省的替代：1 × D9WRW（2 GB ×32，单 rank）——器件数减半、无双 rank 负载，未采用
- 要带宽翻倍只能换协议：4 × IS46QR16256B 组 DDR4 ×64（2 GB，−1 档 2400 MT/s）

两颗 D9WQZ 共用 32 位总线、靠 CS0/CS1 分 rank，属 UG1075 Table 2-3 的"32-bit 2Rank"配置。双 rank 会加重总线负载，高速下可能还要再降频。

XA 仅有 -1/-1LV/-1Q。DDR4 按 2400 MT/s、LPDDR4 按 DS925 的上限降频（远低于 D9WQZ 器件本身 3733 MT/s 的能力）。ZU4EV 的 VCU 本产品不用，`VCCINT_VCU` 仍须按数据手册连接。
