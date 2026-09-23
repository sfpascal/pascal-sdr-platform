# 2026-09-20 u-blox GNSS 高精度模组选型

- 日期：2026-09-20
- 标题：u-blox 高精度授时/定位模组选型
- 目标：在「cm 级 RTK + 1 PPS 驯服 AD9545」双需求下给出型号。

## 决策

- **首选：ZED-F9P（建议 ZED-F9P-15B）** — RTK Fixed + ~30 ns PPS，一张模组两用。
- **升级：ZED-X20P**；**尺寸备选：NEO-F9P**。
- **不用单独 ZED-F9T / NEO-F10T** — 授时好但不是 RTK rover。
- 非 u-blox（Septentrio 等）仅供货卡死时再考虑。

## 文件

- `docs/specs/handheld-terminal-min-system.md` §4.16 / §11 / §13

## 下一步

确认 15B ordering code、TIMEPULSE2、L1+L5 测量型天线。
