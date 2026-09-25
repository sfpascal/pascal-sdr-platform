# 器件 datasheet

按 **器件型号** 分子目录。通用应用笔记留在本层。版权属原厂，仅作设计对照。

手册随仓入库，`*.pdf` / `*.zip` 走 Git LFS（与 ADRV9009、AD9528 等已有目录一致）。本页同时记录版本与来源，便于换版核对。

| 路径 | 内容 |
|------|------|
| [ADRV9009/](ADRV9009/) | ADRV9009 数据手册、UG-1295、API/Profile 包、调试说明 |
| [AD9528/](AD9528/) | JESD204B/C 时钟发生器（本平台推荐，给 9009 供 DEV_CLK/SYSREF） |
| [AD9250/](AD9250/) | 双通道 14-bit ADC（不是时钟芯片，仅作对照） |
| [MPSOC/](MPSOC/) | Zynq UltraScale+ 平台级手册，见下表 |
| [RV-3028-C7/](RV-3028-C7/) | 外置 I²C RTC；本板 `TA-QC` |
| [ML414H/](ML414H/) | RTC 备份电芯（可回流 LMR） |
| [STM6601/](STM6601/) | 开关机控制器 |
| [TPS25947/](TPS25947/) | SYS 高侧 eFuse |
| [TPS70933/](TPS70933/) | STM6601 常电 3.3 V LDO |
| [9FGV0241/](9FGV0241/) | PS-GTR 100 MHz 双路参考钟 |
| [TPS65400-Q1/](TPS65400-Q1/) | 数字域入口 PMIC |
| [TCM1-83X/](TCM1-83X/) | 全频谱射频巴伦（本板锁） |
| [TCM1-63AX/](TCM1-63AX/) | 同封装 6 GHz 备选 |
| [TVS2200/](TVS2200/) | Type-C VBUS Flat-Clamp |
| [TPD2S300/](TPD2S300/) | Type-C CC 短路 + ESD |
| [TPD2E2U06/](TPD2E2U06/) | USB2 D± ESD |
| [TPD4E02B04/](TPD4E02B04/) | USB3 SS ESD（C1） |
| [USB-TYPE-C/](USB-TYPE-C/) | Type-C 座 `UT12113-1240H-7H` 客户图 |
| [ROM1490X/](ROM1490X/) | AD9545 系统时钟 OCXO（Issue D） |
| [JL-SSMP-JHD02B/](JL-SSMP-JHD02B/) | 板端射频座（本板锁） |
| [JL-SMP-JHD01B-L/](JL-SMP-JHD01B-L/) | 对照用 SMP，本板不装 |
| [D9WRW/](D9WRW/) | Micron 200b 汽车级 LPDDR4/4X（`MT53D512M32D2DS-053`）完整手册，IDD 表 p.28。根目录旧的 3 页 `MT53D…-datasheet.pdf` 是分销商摘要，勿作依据（其「Obsolete」标注不采信，用户 2026-09-25 确认 `AUT:D` 在产） |
| [AD9545/](AD9545/) | 数字 PLL / 授时（OCXO → AD9528 REFA）；核电 **1.8 V** |
| [LP87524-Q1/](LP87524-Q1/) | MPSoC 核电四路单相 buck |
| [TPS82085/](TPS82085/) | 3 A MicroSiP 点负载 |
| [TPS62913/](TPS62913/) | 低噪 buck（射频/时钟预轨、SSD 3.3 V） |
| [TPS62916-Q1/](TPS62916-Q1/) | 6 A 低噪 buck（9009 1.3 V） |
| [NCV59748/](NCV59748/) | 双轨 1.5 A LDO（VIN + VBIAS） |
| [TPS25730/](TPS25730/) | USB-C PD sink 控制器 |
| [ADS7953-Q1/](ADS7953-Q1/) | 16 路监测 ADC |
| [USB3320/](USB3320/) | ULPI USB2 PHY |
| [HD3SS3212/](HD3SS3212/) | USB3 SS 翻转 mux |
| [ZED-F9P/](ZED-F9P/) | GNSS RTK 模块 |
| [MT25QU01G/](MT25QU01G/) | 1.8 V 1 Gb QSPI NOR（丝印 `RW320`） |
| [ISM330DHCX/](ISM330DHCX/) · [SHT40/](SHT40/) · [TMP1075/](TMP1075/) | IMU、温湿度、板温传感器 |
| [amoled/](amoled/) | 1.91" AMOLED：`HD191001C33` 面板 / FPC、`QT18-1D91B-20P` 模组规格（p.10 应用电路）、RM67162、QT17 转接板 Gerber |
| [SGM3833/](SGM3833/) | AMOLED ELVDD / ELVSS 电源（SWIRE）。A/B 两版均 **NRND**，本屏需 B 版（ELVSS −4.9 V） |
| [SKRTLAE010/](SKRTLAE010/) | ALPS SKRT 侧按轻触开关，4.5 × 3.4 × 3.3 mm（本板 3 颗按键） |

时钟选型见 [`docs/specs/ad9528-vs-ad9250.md`](../specs/ad9528-vs-ad9250.md)。**后续下载的芯片手册一律放 `docs/datasheet/<器件名称>/`，不要摊在这一层。**

## MPSOC/

| 文件 | 版本 | 用途 | 来源 |
|------|------|------|------|
| `ug583-ultrascale-pcb-design.pdf` | **v1.29，2025-12-23，381 页** | UltraScale+ PCB 设计指南；本仓 LPDDR4 走线规则的唯一依据 | <https://docs.amd.com/r/en-US/ug583-ultrascale-pcb-design/> |
| `ds925-zynq-ultrascale-plus.pdf` | v1.17（2020-03，镜像；AMD 直链下载被拒） | DC/AC 特性：Table 2 供电电压、Table 9/10 静态与上电电流、Table 30 DDR 速率、Table 97 GTH 线速与数据路径宽度。本仓引用的 GTH/供电数值已按在线 v1.23/v1.30 复核 | <https://docs.amd.com/r/en-US/ds925-zynq-ultrascale-plus> |

UG583 常用章节页码：

| 章节 | 页 |
|------|----|
| Transceiver PCB Routing Guidelines（GTH/GTY） | 11 |
| Reference Stackup | 23 |
| General Memory Routing Guidelines | 26 |
| Adjusting for Different Stack-Ups | 39 |
| PCB Guidelines for LPDDR4 Memories without ECC (PS) | 69 |
| PCB Guidelines for LPDDR4 Memories with ECC (PS) | 78 |
| PCB Routing Guidelines for LPDDR4 in High-Density Interconnect Boards | 92 |
| PS 接口（eMMC / SD / USB / PCIe / DisplayPort 等） | 205+ |

摘录与本板对照见 [`docs/specs/lpddr4-routing-rules-ug583.md`](../specs/lpddr4-routing-rules-ug583.md)。

相关：AMD 板级手册镜像在 [`hardware/imports/amd-docs/`](../../hardware/imports/amd-docs/)；ZCU10x 的 Allegro/Gerber 因账号出口合规校验失败无法下载。
