# 2026-09-21 — ADRV9009-ZU11EG RF-SOM Gerber 查找

**目标：** 寻找并拉取 ADRV9009-ZU11EG RF-SOM 的板级生产资料 Gerber。

## 决策与约束

- **RF-SOM（图号 048949）Gerber / ODB++ / IPC-2581 公开侧不存在。** Wiki 媒体库对 `09_048949*`、各类 `*gerber*048949*`、SOM Allegro archive 全部 404；硬件页与历史修订从未挂过 fab 包。
- 同生态唯一可下的制造光绘是 **载板 ADRV2CRR-FMC（048950）**：已从 `20_048950c_archive.zip` 抽出 RS-274X `.art` + drill + IPC-356 至 `carrier/pcb/fab/`（P/N 09-048950 Rev C，Allegro 17.2 出图）。**不可当作 SOM Gerber。**
- SOM 若要可制造资料：走 ADI FAE/销售；本仓库无法匿名补齐。

## 变更文件

- 新增抽出：`hardware/imports/adrv9009-zu11eg/carrier/pcb/fab/`（39 个光绘/钻孔等文件）
- 新增抽出：`carrier/pcb/09-048950-01-c.pdf`、`01-048950-01-c.pdf`
- 更新：`hardware/imports/adrv9009-zu11eg/README.md`（明确 SOM Gerber 不可得 / 载板 fab 边界）

## 开放问题 / 下一步

1. 向 ADI 申请 SOM Rev G/F artwork（09-048949）或完整 Allegro archive。
2. 产品板 Gerber 仍以本仓 KiCad 放出为准；载板 fab 仅作叠层/阻抗/钻孔风格对照，勿投产复制。
