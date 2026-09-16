# 2026-09-16 MPSoC 与内存选型

- 日期：2026-09-16
- 目标：在四组 XA MPSoC + 颗粒组合中给出 ADRV9009 SDR 推荐。

## 决策

1. **FPGA 只选 XAZU4EV-SFVC784**（4 个 PL GTH）。XAZU2EG / XAZU3EG 在该封装 GTH=0，不能接 ADRV9009 JESD204B。
2. **内存不用方案 4 的 D9XFS+D9WRW**（x16 与 x32 混料）。改用两颗相同 D9WQZ（LPDDR4，约 4 GB x64）。
3. 4 GTH 只能做约 2 TX + 2 RX 定制 profile，不能原样搬 ZCU102 的 8 lane 参考。

## 改动文件

- `docs/specs/mpsoc-memory-selection-2026-09-16.md`
- Cursor canvas：`mpsoc-memory-selection.canvas.tsx`

## 下一步

- 确认订货号温度档（Q vs I）与 LPDDR4 是否走 x64
- 用 TES/Filter Wizard 出 2+2 lane 的 ADRV9009 profile
- 原理图冻结 GTH Bank 224 与 REFCLK
