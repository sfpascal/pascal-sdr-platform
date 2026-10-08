# 2026-10-08 库存器件做 VIN 统一保护评估

**目标**：评估能否用库存 `LM74700QDBVRQ1`、`SQJQ900E`、`LTC4368`（LTGTJ）、`WSL2726` 3 mΩ、`SH8K26GZ0TB` 对 VIN 输入做统一保护。

## 结论与依据

- 汇流点之后做"统一"保护没有收益：
  - Type-C 的 VBUS 在 `TPS25730D` 内部开关之前，汇流点之后的器件保护不到它；
  - 汇流点之后已有 `TPS259474L` eFuse，用 `LTC4368` 替换会丢失 ILM 电流监测和 `SYS_PG`；
  - VIN 节点上的 PPHV 仍受 28 V 限制。
- 真正可能接错电源的是 Nano-Fit 实验室口。推荐在这条支路用 `LTC4368-2` + `LM74700` + `SQJQ900E` 背靠背 + `WSL2726` 替换 `V15P8HM3`：
  - Q1 负责过压 / 欠压 / 短路断开；
  - Q2 做理想二极管，保持与 Type-C 的无缝 OR。
- 丝印 LTGTJ 已按手册订货表确认为 `LTC4368-2`（反向门限 −3 mV）。
- `SH8K26` 的 V<sub>GSS</sub> 只有 ±12 V，低于两颗控制器的栅驱电压（13.1 V / 13.9 V），不可用；且已 NRND。
- 3 mΩ 采样电阻对应 13–20 A 断路，只作短路保护。
- 风险：
  - Q1 的 V<sub>GS</sub> 最坏 20.85 V，需要加 15 V 稳压管；
  - Q1 前面需要另选 VRWM 约 28 V 的 TVS；
  - 面积增加约 120 mm²；
  - PowerPAK 8 × 8L 双管和 WSL2726 的封装需要自建。

## 文件

- 新增 `docs/specs/vin-protection-stock-eval-2026-10-08.md`（门禁 USER_REVIEW）。
- 新增手册目录 `docs/datasheet/{LTC4368,LM74700-Q1,SQJQ900E,SH8K26,WSL2726}/`（PDF + README），并更新 `docs/datasheet/README.md`。

## 待决

- 用户在 A（全套）/ B（只做理想二极管）/ C（维持现状）中选择。
- 选 A 时：锁定稳压管和输入 TVS 型号，更新 01 页、锁料表、电源树 HTML 和 power-architecture。
