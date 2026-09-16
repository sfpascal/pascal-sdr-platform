# 2026-09-16 评估 XAZU5EV-SFVC784 满配能力

- 日期：2026-09-16
- 目标：判断 XAZU5EV-SFVC784AAZ 能否支持 ADRV9009 双工满配 200 MHz。

## 决策

**不能。** UG1075：该组合 PL GTH = 4；满配需要 8 lane。AAZ 为丝印/批次，不增加 GTH。XA ZU5 无更大封装。

## 改动文件

- `docs/specs/adrv9009-full-duplex-200mhz-mpsoc.md`（补 ZU5EV 说明）
