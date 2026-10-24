# OUT 板框 / 风道 / 叠层纸面状态（2026-10-24）

> 不关闭 OUT；不 placement freeze。

## 已记（纸面）

| 项 | 值 / 出处 |
|---|---|
| 板框 | **82 × 96 mm**；10 层 1.55 mm `JLCH101611Y1-2116` |
| 固定件/GPPO/人机锚点 | [board-outline-floorplan-2026-10-10.md](board-outline-floorplan-2026-10-10.md) |
| 风扇口袋/座 | connectors 风扇节；F13 热控已冻 |
| PCB 门禁 | 低速 CONDITIONAL GO；关键/RF/入口铜 NO-GO |

## 仍 OPEN

| 项 | 需要 |
|---|---|
| 壳体 STEP 干涉 = 0 | 结构输入 |
| 风道与铭牌进风方向签字 | 结构 |
| 板厂阻抗/叠层 **回签** | 发厂；挡 F25-SI |
| Placement freeze | 信号铜仍约 0 + 多 finding |

## 禁止

- 无回签叠层就冻高速/RF 铜。
