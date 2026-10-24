# HDL / JESD 200 MHz 路径指针（2026-10-23）

> 状态：**GTH 预算已冻（2026-10-24 Fei，`JESD_4LANE_FREEZE`）**；产品链仍 pointer。  
> 不替代 ADI UG-1295 / 官方 HDL；不声称链路已建链。

## 1. 产品目标（已冻于应用表）

- Profile：官方 **200 MHz** 满配意图  
- DEV_CLK **245.76 MHz**  
- RX L=2 @ 9.8304；ORx L=2 @ 4.9152；TX L=4 @ 4.9152 Gb/s  
- 器件/封装：本板 **XAZU4EV-SFVC784 = 4 GTH**；**已冻 `JESD_4LANE_FREEZE`（2026-10-24）**。历史「8 GTH 满配最小封装」文仅作背景，**不适用本板**。

## 2. 仓库现状

| 路径 | 是什么 | 不是什么 |
|---|---|---|
| `firmware/hdl/pl/` | 引脚/功耗验证：`jesd204_phy`×2、GTH 线速与 QPLL0 与 profile **速率对齐**；见同目录 README | 完整 ADI `axi_adxcvr` / TPL / DMA / 软件建链 |
| `firmware/hdl/ps8/` | PS8 BD 配置 | 产品应用 |
| `firmware/no-OS-pascal` | 固件覆盖层参数对齐 | 替代板级 JESD 签核 |
| F30 `io.rpt` | DIFF_TERM 证据 | 链路 BER |

## 3. 推进到产品 HDL（建议顺序）

1. 移植 ADI ADRV9009 参考：`axi_adxcvr` / `util_adxcvr` / `axi_jesd204_*` / TPL / DMA；RX/ORx/TX 时钟与 README 一样走 **QPLL0**。  
2. 与 F12 契约：锁钟 → 9009 RESET；`osc_in_diff_en=0`；SYNC 内部 100 Ω。  
3. 板级：PRBS → 官方 profile 建链 → 再 RF 单音。  
4. 完整 HDL 后导入 **PDM/XPE** → 关 F07。

## 4. 禁止

- 用现 PL 验证工程 `BUILD_DONE` 宣称 JESD 产品验收通过。  
- 无叠层/SI 就冻 GTH/JESD 铜。

## 5. GTH 车道现实（本板，2026-10-24）

| 项 | 本板事实 |
|---|---|
| 硅 / 封装 | **XAZU4EV-1SFVC784Q** → PL **GTH = 4**（quad 可用预算按器件） |
| 现验证工程 | `firmware/hdl/pl/`：`jesd204_phy`×2，**4×GTH**，速率与 200 MHz profile **单 lane 速率对齐**（QPLL0） |
| 历史「满配 8 lane」文 | [`adrv9009-full-duplex-200mhz-mpsoc.md`](adrv9009-full-duplex-200mhz-mpsoc.md) 按 **8 GTH** 最小封装讨论；**与现行 SFVC784=4 GTH 冲突** |
| PS-GTR | **不能**补 JESD GTH（协议/线速/例化路径均不符） |

**已冻（2026-10-24 Fei：`JESD_4LANE_FREEZE`）：**

- 本板 JESD **GTH 预算 = 4**（XAZU4EV-SFVC784）；**禁止**按 8×独立 GTH 封装假设做产品 HDL。  
- 车道映射以 `firmware/hdl/pl/` 现验证工程为准：两颗 `jesd204_phy`、**4×GTH**、QPLL0、线速与 200 MHz profile **对齐**（每 GT 可同时有 TX+RX 方向，详见该 README）。  
- 历史文「满配需 8 GTH / SFVD784」**不适用于本板**；若日后要减 lane（时序/SI），另开裁剪，不突破 4 GTH 上限。  
- 验证工程 BUILD_DONE ≠ 产品建链验收；F07/BER 仍 OPEN。

## 6. 修订

| 日期 | 内容 |
|---|---|
| 2026-10-23 | 初版 pointer |
| 2026-10-24 | §5 GTH 4 vs 8 lane 现实与裁剪提醒 |
| 2026-10-24 | **Fei `JESD_4LANE_FREEZE`**：4 GTH 预算已冻 |
