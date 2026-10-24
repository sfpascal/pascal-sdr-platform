# F07 PDM/XPE 指针（2026-10-24）

> 状态：**DRAFT pointer**；不关闭 F07。  
> 关联：[pl-build-power-2026-10-07.md](pl-build-power-2026-10-07.md)；[hdl-jesd-200mhz-pointer-2026-10-23.md](hdl-jesd-200mhz-pointer-2026-10-23.md)；`JESD_4LANE_FREEZE`。

## 1. 现有证据（≠ F07 关闭）

- PL **验证工程** `report_power` 已跑（典型/最大约 4 W 量级，见 pl-build-power）；用于核电方案不改的首轮复核。  
- 满载去耦保守配置 → **不挡**低速试布，**挡**最终 PDM PASS。

## 2. 关闭路径

1. 产品 HDL（ADI 全链）在 **`JESD_4LANE_FREEZE`（4 GTH）** 约束下实现。  
2. 导入 **PDM/XPE**（或 Vivado `report_power` 产品激励）。  
3. 角点与 [f25-pwr-eval-outline-2026-10-23.md](f25-pwr-eval-outline-2026-10-23.md) 电源关闭联动（F07≠F25，但同用产品活动性）。

## 3. 禁止

- 用验证工程 BUILD_DONE / 旧 report_power 宣称 F07 已关。
