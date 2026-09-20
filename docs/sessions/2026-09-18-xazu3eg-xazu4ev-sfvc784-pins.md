# 2026-09-18 XAZU3EG/XAZU4EV SFVC784 引脚与 LPDDR4

- 日期：2026-09-18
- 标题：XAZU3EG 与 XAZU4EV（SFVC784AAZ）引脚差、能否 LPDDR4 ×64
- 目标：用 UG1075 / DS891 与 Vivado BSDL 对照焊盘，回答内存位宽。

## 决策与约束

- 同一 SFVC784 焊盘兼容。PS DDR 球位（含 DQ0–71）相同。
- **LPDDR4 仍只能 ×32**，与选 3EG 还是 4EV 无关。
- 球位差：GTH Quad 224 + MGT 电源（ZU3 未键合）；5 个 `VCCINT_VCU`/`RSVDGND`；HD `VCCO` 同球不同 bank 号。
- ADRV9009 JESD 只能走 ZU4EV 的 4 路 GTH；ZU3EG 此封装 GTH=0。

## 改动文件

- `docs/specs/xazu3eg-vs-xazu4ev-sfvc784.md`
- `docs/specs/README.md`
- 本会话存档

## 未决 / 下一步

- 兼容板需 0 Ω 切换 VCU 电源 vs GND
- 原理图按 ZU4EV 出 GTH；ZU3EG 只能当无射频数字验证料
