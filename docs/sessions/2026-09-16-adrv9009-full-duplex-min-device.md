# 2026-09-16 ADRV9009 满配 200 MHz 最小器件

- 日期：2026-09-16
- 目标：给出双工满配 200 MHz 所需的最小 MPSoC 器件与封装。

## 决策

1. 满配 = ADI 默认 8 lane JESD（4 TX + 2 RX + 2 ORx），不是 4 GTH 的 2+2 降配。
2. 商用/工业最小：`XCZU3TCG-1SFVD784I`（8 GTH）。
3. 车规 XA 最小：`XAZU3TEG-1SFVD784Q`（无 XA ZU3TCG）。
4. 现有四组 SFVC784 候选均不够；须改封装到 SFVD784。

## 改动文件

- `docs/specs/adrv9009-full-duplex-200mhz-mpsoc.md`

## 下一步

- 若锁定 XA，原理图按 SFVD784 重布 GTH Bank 224/225
- 与 ADRV9009 的 8 对差分 lane 一一对应
