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

| 丝印 | 器件 | 说明 |
|------|------|------|
| IS46QR16256B | 车规 DDR4 256M×16，4 Gb，DDR4-2400 | 2 颗才够 32-bit 1 GB |
| D9WSF | MT53E128M32D2DS-053 AUT | LPDDR4 1 GB ×32；两颗约 2 GB x64 |
| D9WQZ | MT53E256M32D2DS-053 AUT | LPDDR4 2 GB ×32；两颗约 4 GB x64 |
| D9XFS | MT53D512M16D1DS-046 AAT | LPDDR4 1 GB **×16** |
| D9WRW | MT53D512M32D2DS-053 AUT | LPDDR4 4 GB **×32** |

方案 4 两颗美光位宽不同，不能混插。

## 推荐 BOM

- MPSoC：`XAZU4EV-1SFVC784Q`（或对应 -1I，以车规等级为准）
- DRAM：2 × `MT53E256M32D2DS-053 AUT`（丝印 D9WQZ），PS LPDDR4 x64，约 4 GB
- 备选内存：2 × D9WSF（2 GB）若成本优先；或 2 × IS46QR16256B DDR4 x32 1 GB（容量紧）

XA 仅有 -1/-1LV/-1Q。DDR4 按 2400 MT/s、LPDDR4 按器件 -1 上限降频使用。ZU4EV 的 VCU 本产品不用，`VCCINT_VCU` 仍须按数据手册连接。
