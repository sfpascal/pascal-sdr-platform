# 2026-09-17 最小系统硬件框架

- 日期：2026-09-17
- 目标：给出可独立上电并打通 ADRV9009 JESD 的最小硬件设计框架。

## 决策

最小产品板：单板两区；`XAZU3TEG-1SFVD784Q` + 2×D9WQZ LPDDR4 + ADRV9009 + AD9528/VCXO；8 路 PL GTH；12 V 供电；QSPI/JTAG/UART/RGMII。不做 PA/LNA、第二片 9009、USB3。XAZU4EV-SFVC784 仅作 4 GTH 实验室减配。

## 改动文件

- 新增 `docs/specs/minimum-system-hardware-framework.md`
- `docs/specs/README.md`、`hardware/README.md`、`hardware/kicad/README.md`

## 下一步

建 `hardware/kicad/pascal-sdr-min` 工程与封装库；封面写死第一版 RF 匹配频段。
