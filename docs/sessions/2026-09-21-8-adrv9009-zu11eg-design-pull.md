# 2026-09-21 — ADRV9009-ZU11EG 原理图与板级设计拉取

**目标：** 寻找并拉取 ADRV9009-ZU11EG RF-SOM 原理图及 PCB 板级详细设计资料。

## 决策与约束

- **SOM 最新公开原理图仍为 Rev F**；Wiki 宣称 Rev G 最新，但 `02-048949-01-g.pdf` 已于 2025-10-02 从媒体库删除（404）。Rev G **BOM** `05-048949-01-g.xlsx` 仍在线并已拉下。
- **SOM Allegro / Gerber 从未在公开 Wiki 挂载**；按载板命名探测 `08_048949*_BRD.zip` / `20_048949*_archive.zip` 全部 404。可编辑 SOM 板图需 ADI FAE / myAnalog，非匿名下载。
- **载板 ADRV2CRR-FMC 有完整 Cadence 板级包**：`08_048950c_BRD.zip`（`.brd`）+ `20_048950c_archive.zip`（原理图 `.csa` + `.brd` + 库，~24.6 MB）——这是公开侧唯一的“板级详细设计”源文件。
- AD-FMCOMMS8 `designsupport.zip`（含 Allegro，对 9009 RF 布局更相关）analog.com 直链本次挂起；Wiki 仅拉到原理图 PDF + STP。

## 变更文件

- 新增：`hardware/imports/adrv9009-zu11eg/carrier/pcb/08_048950c_BRD.zip`
- 新增：`hardware/imports/adrv9009-zu11eg/carrier/pcb/20_048950c_archive.zip`
- 新增：`hardware/imports/adrv9009-zu11eg/som/mech/`（DXF/STP Rev B/C）
- 新增：`som/05-048949-01-g.xlsx`、`rf-som_02_048949a_top.pdf`、Rev A/B BOM/errata；载板 Rev B 原理图/BOM
- 更新：`hardware/imports/adrv9009-zu11eg/README.md`
- 新增：`hardware/imports/ad-fmcomms8-ebz/`（Wiki 原理图 PDF + STP + README）

## 开放问题 / 下一步

1. 浏览器/VPN 补下 `ad-fmcomms8-ebz-designsupport.zip`，或走 myAnalog 拉 ADRV9009-W/PCBZ 芯片设计包（单片 9009 RF 布局）。
2. 若必须对照 SOM 叠层/扇出：向 ADI 申请 Rev G 原理图 PDF + SOM Allegro（公开渠道已断）。
3. 产品板对照以 **Rev F SOM 原理图 + 载板 Allegro（接口/电源思路）+ Trenz（LPDDR4）** 为主，勿抄 ZU11EG 球位。
