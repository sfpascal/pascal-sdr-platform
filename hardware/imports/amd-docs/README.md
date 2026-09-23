# AMD 公开文档（本地镜像）

AMD/Xilinx **免登录**可取的板级文档。`design-license` 类文件（Allegro `.brd`、Gerber、原理图源）需 AMD 账号且受出口合规审查，见下。

**PDF 入库（走 LFS）**，其它文件不入 git（同级 `.gitignore`），需要时按下表重下。

| 文件 | 内容 | 来源 |
|------|------|------|
| `ug1267-zcu104-eval-bd.pdf` | ZCU104（XCZU7EV）板级用户手册：器件位置、DDR4 配置、接口与板级说明 | `amd-semiconductor.com` 镜像 |
| `ug1182-zcu102-eval-bd.pdf` | ZCU102（XCZU9EG）板级用户手册 | `bostk.com` 镜像 |

**UG583 不在本目录**：最新版由用户下载，存放在 [`docs/datasheet/MPSOC/ug583-ultrascale-pcb-design.pdf`](../../../docs/datasheet/MPSOC/ug583-ultrascale-pcb-design.pdf)（**v1.29，2025-12-23，381 页**）。此前临时抓的 v1.13 镜像已删除。关键章节：

| 章节 | 页 |
|------|----|
| Transceiver PCB Routing Guidelines（GTH/GTY） | 11 |
| Reference Stackup | 23 |
| General Memory Routing Guidelines | 26 |
| Adjusting for Different Stack-Ups | 39 |
| **PCB Guidelines for LPDDR4 Memories without ECC (PS)** | 69 |
| PCB Guidelines for LPDDR4 Memories with ECC (PS) | 78 |
| **PCB Routing Guidelines for LPDDR4 in High-Density Interconnect Boards** | 92 |
| PS 接口（eMMC/SD/USB/PCIe/DisplayPort 等） | 205+ |

## 未取到 / 受限

| 目标 | 状态 |
|------|------|
| ZCU104 Allegro 板图 + Gerber（XTP485 / RDF0439+RDF0440） | 账号 **export compliance verification 失败**，AMD 拒绝下载 |
| ZCU102 原理图源 + BOM + XDC（XTP454） | 同上 |
| ZCU106（XTP469）、Kria KV260/KR260 载板 layout 源 | 同上 |
| UG583 最新版 | ✅ 已由用户取得 v1.29，见上；无需再走匿名镜像 |

出口合规申诉入口：<https://account.amd.com/en/forms/export-compliance-review.html>

## 本项目的替代参考

LPDDR4 / GTH / 叠层的量化对照改用已在本地的：

- `../mpsoc-open-hardware/ohwr-diot-sb-zu-v2.0/`：ZU+ 的 **PS + PL 双 DDR4** Altium 原理图与 PCB
- `../mpsoc-open-hardware/apollo-lhc-apollosm-hw/`：ZU+ 载板 **KiCad + 61 张 Gerber**
- `../adrv9009-zu11eg/carrier/pcb/`：ADI 载板 **Allegro `.brd` + 14 层光绘**（KiCad 10 可直接导入 `.brd`）
