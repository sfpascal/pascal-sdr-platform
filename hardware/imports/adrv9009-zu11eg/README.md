# ADRV9009-ZU11EG RF-SOM（导入源）

ADI 公开资料，**只作 MPSoC ↔ ADRV9009 高速数字接口对照**，不是产品板，也不当 KiCad 工程。对照设计见 [`docs/specs/adrv9009-zu11eg-jesd-reference.md`](../../../docs/specs/adrv9009-zu11eg-jesd-reference.md)。

版权属 Analog Devices, Inc.。本目录只放官方 Wiki / GitHub 下载件与本仓库自己的说明，不改画他们的原理图。

入口：

- Wiki：[ADRV9009-ZU11EG](https://wiki.analog.com/resources/eval/user-guides/adrv9009-zu11eg)
- 硬件：[Hardware Overview](https://wiki.analog.com/resources/eval/user-guides/adrv9009-zu11eg/hardware)
- 载板：[ADRV2CRR-FMC](https://wiki.analog.com/resources/eval/user-guides/adrv9009-zu11eg/adrv2crr-fmc_carrier_board)
- HDL：<https://github.com/analogdevicesinc/hdl/tree/main/projects/adrv9009zu11eg>

## 参考板是什么

| 项 | 值 |
|----|-----|
| 形态 | 双 SEARAY 400 针 RF-SOM + 载板，不是单板产品 |
| FPGA | `XCZU11EG-2FFVF1517I`（1517 球，**不是** SFVC784 / SFVD784） |
| 射频 | **两片** ADRV9009 |
| 时钟 | 板上 **HMC7044B**（本项目冻结 **AD9528**） |
| GTH | 24 路出 P1；默认 HDL 用满 8 TX + 4 RX + 4 ORx lane（双片合计） |
| 供电 | 12 V ±8%，120 W；ADM1177 热插拔 + ADM1266 时序 |

本项目是 **1 × ADRV9009 + AD9528 + XA MPSoC 单板**。不要把 ZU11EG 的封装球位、HMC7044 网络名、双片 lane 表原样抄进 KiCad。

## 下载状态（2026-09-19）

Wiki 现页只写 “Rev G is the latest”，**原理图链接已于 2025-10-02 从公开页撤掉**。媒体库里 Rev G PDF/BOM 返回 404。仍在线的最新 SOM 原理图是 **Rev F**。

| 文件 | 字节 | 用途 |
|------|------|------|
| `som/02-048949-01-f.pdf` | 6 335 407 | **SOM Rev F 原理图**（JESD/时钟/SPI 主参考） |
| `som/05-048949-01-f.xls` | 114 176 | SOM Rev F BOM |
| `som/02-048949-01-c.pdf` | 6 382 883 | SOM Rev C 原理图 |
| `som/05-048949-01-c.zip` | 12 962 | SOM Rev C BOM |
| `som/rf-som_02_048949b_top.pdf` | 6 343 811 | SOM Rev B 原理图 |
| `som/revb_to_revc_errata.xlsx` | 26 088 | Rev B→C 勘误 |
| `som/adrv9009_zu11eg_connector_pinout_1.xlsx` | 73 535 | P1/P2 + 载板针脚 |
| `som/power_map.pdf` | 538 455 | 电源树 |
| `som/adrv9009_rfsom_sync_clock_map.xlsx` | 31 692 | 多 SOM 同步时钟 |
| `som/adrv9009_dimensions.pdf` | 79 804 | 外形/安装孔 |
| `som/adrv9009-zu11eg_emc_conformance.pdf` | 4 093 090 | EMC 报告 |
| `carrier/02-048950-01-c2_1_revC.1.pdf` | 2 522 895 | **载板 Rev C.1 原理图** |
| `carrier/rev_c.1_bom.zip` | 10 941 | 载板 C.1 BOM |
| `carrier/revc_to_revc.1_errata.xlsx` | 28 467 | C→C.1 勘误 |
| `carrier/02-048950-01-c.pdf` | 2 510 681 | 载板 Rev C 原理图 |
| `hdl/common/adrv9009zu11eg_constr.xdc` | 17 184 | **GTH / SYSREF / SPI 球位**（仅 FFVF1517） |
| `hdl/common/adrv9009zu11eg_bd.tcl` | 41 592 | JESD L/M 与 lane 分组 |
| `hdl/dts/zynqmp-adrv9009-zu11eg-reva.dtsi` | 45 259 | HMC7044 输出频率与 9009 绑定 |

未下载：SOM Rev G（Wiki 媒体已删）；AD-FMCOMMS8 的 analog.com `ad-fmcomms8-ebz-designsupport.zip`（本次 analog.com 连接挂起）。需要时再从 [FMCOMMS8 Wiki](https://wiki.analog.com/resources/eval/user-guides/ad-fmcomms8-ebz) 的 analog.com 设计包补。

未放进仓库：机械 STP/DXF、载板 Allegro `20_048950c_archive.zip` / `08_048950c_BRD.zip`（体积大，画板不需要）。

## 公开资料边界

| 可参考 | 不要抄进本板 |
|--------|----------------|
| 9009 SERDES AC 耦合、100 Ω、SYNC/SYSREF LVDS | `XCZU11EG-FFVF1517` 球位（XDC 里的 `N12`/`D2`/`AU6` 等） |
| SPI 1.8 V、RESETB、TX/RX enable | 两片 9009、24 GTH、SEARAY P1/P2 |
| DEV_CLK / SYSREF / MGTREFCLK / FPGA SYSREF 四类钟 | 把 HMC7044B 换成网络名不变的 AD9528 |
| Rev F 原理图里的去耦与 ESD | 12 V / 120 W SOM 电源、ADM1266、板上 PL DDR4 |
| HDL 默认 lane 分组思路（单片折半） | 把双片 TX L=8 当成单片产品 |

数字岛（LPDDR4、SFVC784 扇出）仍对照 Trenz TE0820，见 [`../trenz-te0820-05-4di81ma/`](../trenz-te0820-05-4di81ma/)。
