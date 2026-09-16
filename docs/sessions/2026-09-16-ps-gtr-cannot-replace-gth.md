# 2026-09-16 PS-GTR 能否替代缺失的 PL GTH

- 日期：2026-09-16
- 目标：确认 XAZU4EV 上 4 路 PS-GTR 能否补上 ADRV9009 满配缺的 GTH。

## 决策

**不能。** 协议锁定在 PS 外设、上限 6 Gb/s、PL JESD IP 无法连接。满配仍须 8 个 PL GTH 的封装（如 XAZU3TEG-SFVD784）。

## 改动文件

- `docs/specs/adrv9009-full-duplex-200mhz-mpsoc.md`
