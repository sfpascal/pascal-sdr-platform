# ADRV9009-ZU11EG RF-SOM（导入源）

ADI 公开资料，**只作 MPSoC ↔ ADRV9009 高速数字接口对照**，不是产品板，也不当 KiCad 工程。对照设计见 [`docs/specs/adrv9009-zu11eg-jesd-reference.md`](../../../docs/specs/adrv9009-zu11eg-jesd-reference.md)。

版权属 Analog Devices, Inc.。本目录只放官方 Wiki / GitHub 下载件与本仓库自己的说明，不改画他们的原理图。

入口：

- Wiki：[ADRV9009-ZU11EG](https://wiki.analog.com/resources/eval/user-guides/adrv9009-zu11eg)
- 硬件：[Hardware Overview](https://wiki.analog.com/resources/eval/user-guides/adrv9009-zu11eg/hardware)
- 载板：[ADRV2CRR-FMC](https://wiki.analog.com/resources/eval/user-guides/adrv9009-zu11eg/adrv2crr-fmc_carrier_board)
- HDL：<https://github.com/analogdevicesinc/hdl/tree/main/projects/adrv9009zu11eg>
- 双 9009 RF 子卡（Allegro 板级包，见旁目录）：[`../ad-fmcomms8-ebz/`](../ad-fmcomms8-ebz/)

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

## 下载状态（2026-09-21）

### SOM 原理图 / BOM

Wiki 现页只写 “Rev G is the latest”，**原理图链接已于 2025-10-02 从公开页撤掉**（媒体库 `02-048949-01-g.pdf` → **404**）。历史页（2025-04）曾挂：

- `02-048949-01-g.pdf` — Rev G 原理图（已删）
- `05-048949-01-g.xlsx` — Rev G BOM（**仍在线，已拉**）

仍在线的最新 SOM 原理图是 **Rev F**。

| 文件 | 字节 | 用途 |
|------|------|------|
| `som/02-048949-01-f.pdf` | 6 335 407 | **SOM Rev F 原理图**（JESD/时钟/SPI 主参考） |
| `som/05-048949-01-f.xls` | 114 176 | SOM Rev F BOM |
| `som/05-048949-01-g.xlsx` | 41 265 | SOM Rev G BOM（无配套原理图 PDF） |
| `som/02-048949-01-c.pdf` | 6 382 883 | SOM Rev C 原理图 |
| `som/05-048949-01-c.zip` | 12 962 | SOM Rev C BOM |
| `som/rf-som_02_048949b_top.pdf` | 6 343 811 | SOM Rev B 原理图 |
| `som/rfsom_048949-01-b.xlsx` | 47 505 | SOM Rev B BOM |
| `som/rf-som_02_048949a_top.pdf` | 6 237 113 | SOM Rev A 原理图 |
| `som/revb_to_revc_errata.xlsx` | 26 088 | Rev B→C 勘误 |
| `som/reva_to_revb_errata.xlsx` | 23 609 | Rev A→B 勘误 |
| `som/adrv9009_zu11eg_connector_pinout_1.xlsx` | 73 535 | P1/P2 + 载板针脚 |
| `som/power_map.pdf` | 538 455 | 电源树 |
| `som/adrv9009_rfsom_sync_clock_map.xlsx` | 31 692 | 多 SOM 同步时钟 |
| `som/adrv9009_dimensions.pdf` | 79 804 | 外形/安装孔 |
| `som/adrv9009-zu11eg_emc_conformance.pdf` | 4 093 090 | EMC 报告 |

### SOM 机械

| 文件 | 字节 | 用途 |
|------|------|------|
| `som/mech/08_048949b_DXF.zip` | 2 936 632 | Rev B DXF |
| `som/mech/08_048949b_stp.zip` | 4 216 992 | Rev B STP |
| `som/mech/08_048949c.zip` | 6 381 445 | Rev C STP |

### SOM 板级 PCB / Gerber 生产资料

**公开侧未提供（2026-09-21 再确认）。**

| 探测项 | 结果 |
|--------|------|
| `09_048949{a,b,c,f,g}.zip`（ADI 惯例 artwork/Gerber 图号） | 全部 **404** |
| `*gerber*048949*` / `adrv9009*_gerber*.zip` | 全部 **404** |
| `08_048949*_BRD.zip` / `20_048949*_archive.zip` | 全部 **404** |
| Wiki 硬件页 / 历史修订 | 从未挂过 SOM Gerber、ODB++、IPC-2581 |
| GitHub `hdl/.../adrv9009zu11eg` | 仅 HDL；无 Gerber / `.brd` |
| GitHub 仓库名/描述检索（`adrv9009*gerber*allegro*pcb*`、`048949`、`ADRV2CRR`） | **无命中**制造包；ADI 仅有 `adrv9009-zu11eg-fan-control-daemon` |
| Gitee / AtomGit(GitCode) | 仓库检索 **0** 条（Gitee 需验证码；公开网页检索无镜像） |
| GitLab 公开搜索 | 无相关工程 |

SOM 公开包只有原理图 PDF、BOM、机械 STP/DXF。若需 **RF-SOM（图号 048949）** 可制造 Gerber，只能向 ADI FAE / 销售申请；**官网与 GitHub/Gitee 镜像均不可匿名拉取。**

### 载板 ADRV2CRR-FMC（含板级详细设计 + Gerber）

| 文件 | 字节 | 用途 |
|------|------|------|
| `carrier/02-048950-01-c2_1_revC.1.pdf` | 2 522 895 | **载板 Rev C.1 原理图** |
| `carrier/rev_c.1_bom.zip` | 10 941 | 载板 C.1 BOM |
| `carrier/revc_to_revc.1_errata.xlsx` | 28 467 | C→C.1 勘误 |
| `carrier/02-048950-01-c.pdf` | 2 510 681 | 载板 Rev C 原理图 |
| `carrier/carrier_board_02_048950b_top.pdf` | 2 511 041 | 载板 Rev B 原理图 |
| `carrier/05-048950-b_BOM.zip` | 10 633 | 载板 Rev B BOM |
| `carrier/pcb/08_048950c_BRD.zip` | 5 816 402 | **Allegro `.brd`（Rev B/C）** |
| `carrier/pcb/20_048950c_archive.zip` | 24 622 744 | **Cadence 完整设计归档**：`08_048950c.brd` + `artwork.brd` + 原理图 `page*.csa` + 库（2184 项） |
| `carrier/pcb/fab/` | （从 archive 抽出） | **载板 Rev C 光绘包 P/N 09-048950**：RS-274X `.art`（L1–L14）+ `ncdrill-*.drl` + `08_048950c-ipc356.ipc` + 阻焊/钢网/丝印；**不是 RF-SOM** |
| `carrier/pcb/09-048950-01-c.pdf` | 522 478 | 载板 artwork/制造图 PDF |

### HDL / 约束

| 文件 | 字节 | 用途 |
|------|------|------|
| `hdl/common/adrv9009zu11eg_constr.xdc` | 17 184 | **GTH / SYSREF / SPI 球位**（仅 FFVF1517） |
| `hdl/common/adrv9009zu11eg_bd.tcl` | 41 592 | JESD L/M 与 lane 分组 |
| `hdl/dts/zynqmp-adrv9009-zu11eg-reva.dtsi` | 45 259 | HMC7044 输出频率与 9009 绑定 |

### 相关但未进本目录

| 资料 | 状态 |
|------|------|
| AD-FMCOMMS8-EBZ `ad-fmcomms8-ebz-designsupport.zip`（含 Allegro） | analog.com 直链本次连接挂起；Wiki 仅有原理图 PDF + STP。见 [`../ad-fmcomms8-ebz/`](../ad-fmcomms8-ebz/) |
| ADRV9009-W/PCBZ 芯片级设计包 | 需 [ADI Design Resources](https://www.analog.com/en/design-center/landing-pages/001/integrated-rf-agile-transceiver-design-resources.html) / myAnalog，非匿名 Wiki |

## 公开资料边界

| 可参考 | 不要抄进本板 |
|--------|----------------|
| 9009 SERDES AC 耦合、100 Ω、SYNC/SYSREF LVDS | `XCZU11EG-FFVF1517` 球位（XDC 里的 `N12`/`D2`/`AU6` 等） |
| SPI 1.8 V、RESETB、TX/RX enable | 两片 9009、24 GTH、SEARAY P1/P2 |
| DEV_CLK / SYSREF / MGTREFCLK / FPGA SYSREF 四类钟 | 把 HMC7044B 换成网络名不变的 AD9528 |
| Rev F 原理图里的去耦与 ESD | 12 V / 120 W SOM 电源、ADM1266、板上 PL DDR4 |
| HDL 默认 lane 分组思路（单片折半） | 把双片 TX L=8 当成单片产品 |
| 载板 Allegro 的叠层/连接器扇出思路 | 把 FMC/SEARAY 载板当成手持产品板框 |

数字岛（LPDDR4、SFVC784 扇出）仍对照 Trenz TE0820，见 [`../trenz-te0820-05-4di81ma/`](../trenz-te0820-05-4di81ma/)。
