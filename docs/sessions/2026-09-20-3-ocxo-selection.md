# 2026-09-20 AD9545 小尺寸 OCXO 选型

- 日期：2026-09-20
- 标题：从库存候选中选定 AD9545 系统时钟 OCXO
- 目标：在小封装约束下，选出满足 AD9545 SYSCLK 频率窗口且 holdover 可用的 OCXO。

## 决策与约束

AD9545 direct path：**20–300 MHz**；建议 ≥50 MHz 相噪更好；**&lt;20 MHz 不采用**（须 auxiliary DPLL，本板不做）。

| 候选 | 结论 |
|------|------|
| OSC3D2B0C 38.88 MHz 9×14 | **列表内首选**（频率对，注意高度） |
| M5859LF 25 MHz ±50 ppb | 最矮兜底，holdover 弱一档 |
| P5578LF 25 MHz | 待核 datasheet |
| U6947LF 19.2 MHz | **否**（&lt;20 MHz） |
| ROM1490E @ 12.8 MHz | **频率否**；同族改订 **38.88/50 MHz 为首选** |

**推荐**：Rakon **ROM1490E（38.88 或 50 MHz）**，可升 ROM1490X；立刻可买则用 **OSC3D2B0C**。

## 文件变更

- `docs/specs/handheld-terminal-min-system.md`（§4.16.1 / §11 / §13）
- 本会话归档

## 未决 / 下一步

确认最终下单脚号与供货；核对 OSC3D2B0C 高度是否进壳体；holdover 验收数值可后补。
