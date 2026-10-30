# OUT 板框 / 风道 / 叠层纸面状态（2026-10-24；修订 2026-10-30）

> 不关闭 OUT；不 placement freeze。

## 已记（纸面）

| 项 | 值 / 出处 |
|---|---|
| 板框 | **82 × 96 mm**；10 层 1.55 mm `JLCH101611Y1-2116` |
| 固定件/GPPO/人机锚点 | [board-outline-floorplan-2026-10-10.md](board-outline-floorplan-2026-10-10.md) |
| 风扇口袋/座 | connectors 风扇节；F13 热控已冻 |
| PCB 门禁 | 低速 CONDITIONAL GO；关键/RF/入口铜 NO-GO |
| 板厂叠层/阻抗回签 | **CLOSE**（2026-10-30 嘉立创文字答复；依据=**企微**；Fei 明示 CLOSE；见 [f25-si-jlcpcb-signoff-2026-10-30.md](f25-si-jlcpcb-signoff-2026-10-30.md)）。锁参：**1OZ**；线宽线距 **≥3.5/3.5 mil**；39 Ω 按厂规 **±5 Ω**。 |

## 仍 OPEN

| 项 | 需要 |
|---|---|
| 壳体 STEP 干涉 = 0 | 结构输入 |
| 风道与铭牌进风方向签字 | 结构 |
| （可选）企微截图/PDF 备份 | Fei（非强制） |
| Placement freeze | 信号铜仍约 0 + 多 finding |

## 禁止

- 无回签叠层就冻高速/RF 铜（叠层回签纸面已 CLOSE；**高速/RF 铜仍 NO-GO**，因 F25-SI S2–S6 等）。  
- S1 CLOSE **不**等于高速/RF 铜 GO。

## 修订

| 日期 | 内容 |
|---|---|
| 2026-10-24 | 初版；回签 OPEN |
| 2026-10-30 | 回签 → COND（企微文字）；PDF 备份暂缓；链 signoff |
| 2026-10-30 | 依据=企微；PDF 按 Fei 暂缓 |
| 2026-10-30 | Fei 明示 S1 CLOSE → 叠层/阻抗回签纸面 **CLOSE**；壳体 STEP/风道仍 OPEN；铜仍 NO-GO |
