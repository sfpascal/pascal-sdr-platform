# ADRV9009 双工满配 200 MHz：最小 MPSoC / 封装

满配按 ADI UG-1295 / HDL 默认 profile：8 条 JESD204B（TX L=4 @ 491.52 MSPS + RX L=2 @ 245.76 MSPS / 200 MHz + ORx L=2），lane 约 9.83 Gb/s。

Zynq US+ 封装 GTH 档位是 0 / 4 / **8** / 16 …，没有 6 路档。因此满配最小需求是 **8 个 PL GTH**。

## 最小选型

| 等级 | 最小器件 | 封装 | GTH | 订货示例 |
|------|----------|------|-----|----------|
| 工业/商用（最小硅片） | **XCZU3TCG** | **SFVD784** | 8 | `XCZU3TCG-1SFVD784I` |
| 车规 XA（本仓库路线） | **XAZU3TEG** | **SFVD784** | 8 | `XAZU3TEG-1SFVD784Q` |

XA 没有 ZU3TCG，故车规最小是带 GPU 的 ZU3TEG。同封装 Vivado 2025.2 已收录。

不要用 **SFVC784**：ZU3T 在 C784 只有 4 GTH；**XAZU4EV / XAZU5EV-SFVC784 也都是 4 GTH**，接不满 8 lane。车规 ZU5 只有这一种封装（Vivado：`xazu5ev` → 仅 `sfvc784`）。C784 与 D784 焊盘不兼容。

逻辑/DSP 上 ZU5EV（256K / 23.1 Mb / 1248 DSP）远超 ADI HDL 需求，瓶颈只在 SerDes 条数，不在 PL 规模。

## 备选（GTH 余量更大）

- `XCZU4CG-1SFVE784I`：8 GTH，784 球，PL 比 ZU3T 更大（可从 SFVD 迁到 SFVE）
- `XCZU4CG-1FBVB900I`：16 GTH，布线更松
- 车规且不要 ZU3T：`XAZU7EV-1FBVB900Q`（XA 的 ZU4/ZU5 只有 SFVC784 / 4 GTH）

`-1` 速度即可（9.83 Gb/s < SFVD784 的 12.5 Gb/s 上限）。

## PS-GTR 不能补 GTH

XAZU4EV-SFVC784 缺的 4 路 PL GTH **不能**用 4 路 PS-GTR 顶上：

- UG1192 / UG1085：PS-GTR 是 PS 外设 PHY，只挂 USB3 / SATA 3.1 / PCIe Gen1–2 / DisplayPort / SGMII，PL 里没有 `GTHE4` 可例化，JESD204 IP / `util_adxcvr` 接不上。
- DS925：PS-GTR 线速 **1.25–6.0 Gb/s**；ADRV9009 默认约 **9.83 Gb/s**（GTH 才列了 JESD204B 3.125–12.5 Gb/s）。
- 也不能 4 GTH + 4 PS-GTR 拼成一条 8 lane 链路（时钟域、8b/10b、Subclass-1 都对不齐）。

PS-GTR 仍留给 USB3 / 千兆以太网等，不要接到 ADRV9009 的 SERDOUT/SERDIN。
