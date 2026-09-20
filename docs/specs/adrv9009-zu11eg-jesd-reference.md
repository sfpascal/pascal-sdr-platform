# MPSoC ↔ ADRV9009：ADRV9009-ZU11EG 对照

日期：2026-09-19。导入文件：[`hardware/imports/adrv9009-zu11eg/`](../../hardware/imports/adrv9009-zu11eg/README.md)。

用途：画 KiCad 第 07/08/09 页（GTH、AD9528、9009 数字）时对照 ADI 已量产的 **JESD204B 电路**，不是把 RF-SOM 当成产品 PCB。

## 1. 两套板差在哪

| | ADRV9009-ZU11EG | 本项目 |
|--|-----------------|--------|
| FPGA | `XCZU11EG-2FFVF1517I` | 产品 `XAZU3TEG-1SFVD784Q`（8 GTH）；实验室 `XAZU4EV-1SFVC784Q`（4 GTH） |
| 封装 | FFVF1517，0.8 mm，1517 球 | SFVD784 / SFVC784，**球位完全不同** |
| 9009 | **两片** | **一片** |
| 时钟 | HMC7044B | **AD9528** + 122.88 MHz VCXO |
| 默认 JESD | 双片合计 TX L=8 / RX L=4 / ORx L=4 @ ~9.83 Gb/s | 单片 TX L=4 / RX L=2 / ORx L=2（满配 8 lane） |
| 形态 | SOM + ADRV2CRR-FMC 载板 | 12 V 单板 |

HDL 工程器件串是 `xczu11eg-ffvf1517-2-i`（`system_project.tcl`）。`adrv9009zu11eg_constr.xdc` 里的 `PACKAGE_PIN` **禁止**写进 SFVD/SFVC 约束。

## 2. 单片 lane 怎么从双片设计折出来

ZU11EG 默认 `make` 参数（两片合计）：

```
RX_JESD_M=8  RX_JESD_L=4
TX_JESD_M=8  TX_JESD_L=8
RX_OS_JESD_M=4 RX_OS_JESD_L=4
```

每片 9009 仍是 UG-1295 满配：**TX 4 lane + RX 2 + ORx 2**。本板只做芯片 A 那一组。

实验室 SFVC784（4 GTH）做不到 8 lane：2 TX + 2 RX，ORx 时分或本版不做。满配走 SFVD784，见 [`adrv9009-full-duplex-200mhz-mpsoc.md`](adrv9009-full-duplex-200mhz-mpsoc.md)。

`adrv9009zu11eg_bd.tcl` 把 16 个收端物理 lane 分成两组：

- RX：`{0,1,4,5,8,9,12,13}`（双片 RX L=4 时用其中 4 对差分到 FPGA 的 **收**）
- ORx：`{2,3,6,7,10,11,14,15}`

单片产品板不要保留这套 16 lane 编号，按自己选的 GTH Quad 重新表。

XDC 里芯片 A 的电气类型（只抄类型，不抄球位）：

| 信号 | 标准 | 备注 |
|------|------|------|
| `rx_data_a_*` / `tx_data_a_*` | GTH 差分 | 100 Ω，AC 耦合靠近接收端 |
| `ref_clk_a_p/n` | MGTREFCLK | 专用时钟球，不要进普通 HP |
| `core_clk_a_p/n` | LVDS，`DIFF_TERM_ADV TERM_100` | JESD device clock |
| `sysref_a_p/n` | LVDS，100 Ω | Subclass-1 |
| `rx_sync_a_*` / `tx_sync_a_*` | LVDS | SYNCB |
| `adrv9009_*_enable_a`、GPIO、RESETB | LVCMOS18 | 与 VCCO=1.8 V 同域 |
| SPI `spi_clk` / `spi_sdio` / `spi_miso` / `spi_csn_adrv9009_a` | LVCMOS18 | 与 AD9528 **分片选** |

## 3. 时钟：HMC7044 输出 → AD9528

Linux `zynqmp-adrv9009-zu11eg-reva.dtsi`（122.88 MHz VCXO，VCO 约 2.949 GHz）板上 HMC7044 通道：

| 通道 | 名称 | 频率 | 本板 AD9528 对应 |
|------|------|------|------------------|
| OUT0 | `DEV_REFCLK_A` | 245.76 MHz | 9009 DEV_CLK |
| OUT1 | `DEV_SYSREF_A` | 768 kHz | 9009 SYSREF |
| OUT4 | `JESD_REFCLK_TX_OBS_AB` | 245.76 MHz | GTH `MGTREFCLK`（可与 DEV_CLK 同频或整数分频） |
| OUT5 | `JESD_REFCLK_RX_AB` | 245.76 MHz | 单片可与 OUT4 合并成一对 MGTREFCLK |
| OUT6 | `CORE_CLK_TX_OBS_AB` | 122.88 MHz | PL JESD device clock（HDL 里 `core_clk_*`） |
| OUT7 | `CORE_CLK_RX_AB` | 245.76 MHz | 单片可与 TX core clk 统筹，不必两对 |
| OUT8 | `FPGA_SYSREF_TX_OBS_AB` | 768 kHz | FPGA SYSREF |
| OUT9 | `FPGA_SYSREF_RX_AB` | 768 kHz | 单片与 OUT8 合并 |

OUT2/3 是第二片 9009，本板删除。多 SOM 同步树、HMC7044 级联见 `som/adrv9009_rfsom_sync_clock_map.xlsx`，本板不做。

AD9528 输出表仍以 [`minimum-system-hardware-framework.md`](minimum-system-hardware-framework.md) 第 4 节为准；这里只说明 ZU11EG 上这几类钟各自干什么。

## 4. 画板时打开哪几个文件

顺序：

1. `som/02-048949-01-f.pdf` — SERDES 耦合、SYSREF/SYNC、SPI、RESET、电源去耦
2. `hdl/common/adrv9009zu11eg_constr.xdc` + `som_connector_2.txt` — 信号清单（改球位）
3. `hdl/common/adrv9009zu11eg_bd.tcl` — 默认 L/M
4. `carrier/02-048950-01-c2_1_revC.1.pdf` — 载板侧只看 FMC 上的 GTH/SYNC 如何扇出，不抄 SEARAY
5. `som/power_map.pdf` — 9009 模拟/数字轨种类；本板电源器件仍用库存树

数字岛（LPDDR4、SFVC784 扇出、VCCINT_VCU）继续用 [`te0820-xazu4ev-lpddr4-reference.md`](te0820-xazu4ev-lpddr4-reference.md)，与本文件分工：TE0820 = PS/内存，ZU11EG = 9009 高速数字。

## 5. Rev G

Wiki 历史：2025-04-03 挂上 Rev G 原理图/BOM；**2025-10-02 撤掉链接**。媒体文件 `02-048949-01-g.pdf` / `05-048949-01-g.xls` 现 404。公开能拿到的最新 SOM 原理图是 Rev F。若 ADI 重新挂出 Rev G，按同样 `_media/.../adrv9009_zu11eg/` 路径补下载即可。
