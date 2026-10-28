# F07 PDM/XPE 状态一页（2026-10-26）

> **状态：** **DRAFT / WAITING_PRODUCT_HDL** — 不关闭 F07。  
> **确认包：** Fei t40u §1.9「按建议；产品 HDL 后 PDM」。  
> **关联：** [pl-build-power-2026-10-07.md](pl-build-power-2026-10-07.md)；[hdl-jesd-200mhz-pointer-2026-10-23.md](hdl-jesd-200mhz-pointer-2026-10-23.md)；`JESD_4LANE_FREEZE`；[f25-pwr-eval-outline-2026-10-23.md](f25-pwr-eval-outline-2026-10-23.md)；[power-margin-decouple-audit-2026-10-24.md](power-margin-decouple-audit-2026-10-24.md) § PSINTFP。

---

## 1. 现状（一句话）

**产品级 PDM/XPE 必须等产品 HDL（ADI 全链，受 4 GTH 冻结）可综合并带真实激励后再跑；验证工程 `report_power` 只作方案量级复核，≠ F07 CLOSE。**

---

## 2. 已有 vs 仍缺

| | 内容 |
|---|---|
| **已有** | PL 验证工程 `report_power`（典型/最大约 4 W 量级）；满载去耦保守配置；电源余量纸面审计（含 PSINTFP ≈16.7%） |
| **仍缺** | 产品 ADI JESD 全链 HDL；产品激励下的 PDM/XPE（或 Vivado `report_power`）；角点与 F25-PWR / PSINTFP 复核归档 |
| **不挡** | 低速试布；探点布局；非最终电源铜预留 |
| **仍挡** | 最终 PDM PASS；以验证工程功耗宣称电源方案已关 |

---

## 3. 关闭路径（不变）

1. 产品 HDL 在 **`JESD_4LANE_FREEZE`（4 GTH）** 下实现并可综合。  
2. 导入 **PDM/XPE**（或产品激励 `report_power`）。  
3. 角点对照 F25-PWR；**PSINTFP** 若 >约 2.7 A → 第二颗 TPS82085 或升额。  
4. Fei 审功率角点归档 → 才可标 F07 CLOSE。

---

## 4. 禁止

- 用验证工程 BUILD_DONE / 旧 `report_power` 宣称 F07 已关。  
- 无产品 HDL 时「估计」一张 PDM 当签核。

---

## 5. 修订

| 日期 | 内容 |
|---|---|
| 2026-10-24 | 初版 pointer |
| 2026-10-26 | 刷新为一页状态：明确 **WAITING_PRODUCT_HDL**；链确认包与 PSINTFP |
