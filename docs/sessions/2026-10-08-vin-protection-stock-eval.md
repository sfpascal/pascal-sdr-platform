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

## 待决（已结）

- ~~用户在 A / B / C 中选择~~ → **用户选 A（全套）**。

## 用户决定与落实

**决定**

- 方案 A：`SMAJ24CA` + `LTC4368-2`（Q1）+ `LM74700`（Q2）+ `SQJQ900E` 背靠背 + `WSL2726` 3 mΩ，替换 `V15P8HM3`。
- `WSL2726` 3 mΩ 高 2.79 ±0.2 mm，超出 2.7 mm 限高。用户选择保留，紧贴 Nano-Fit 座放在其局部高区；需结构确认净空 ≥ 3.0 mm。

**选型（嘉立创 10-08）**

- 稳压管 `BZT52C15-7-F`（C177014，库存 33 098，SOD-123）：V<sub>Z</sub> 13.8–15.6 V，最低值也高于栅驱上限 13.1 V。
- 输入 TVS `SMAJ24CA`（C148223，库存 10 216，SMA）：选双向，反接时不导通；V<sub>C</sub> 38.9 V 低于 40 V。

**更正**

- 评估稿原写"Type-C 在线时反接到 −24 V、不在线时到 −40 V"，有误。
- Q2 承受的是 V<sub>VIN</sub> − V<sub>Lab</sub>：20 V PD 在线时只到 −20 V；不在线时受 TVS 限制，到 −24 V。

**库**（`gen_pascal_lib.py`）

- 符号：`LTC4368xMS-2`、`LM74700QDBVRQ1`、`SQJQ900E`（2 单元）、`WSL2726`。
- 封装：
  - `ADI_MS10_MSOP-10_3x3mm_P0.5mm`：p19 推荐焊盘。
  - `Vishay_PowerPAK_8x8L_Dual`：
    - 按 p9 焊盘图；引脚距 2.00 取自 p8 的 e；
    - D1 = 5，D2 = 6；
    - 漏极钢网 4 窗，开口约 66 %。
  - `R_Vishay_WSL2726_Kelvin`：p2 a / b / c / d / w。
- `LM74700` 复用 DBV0006A，已与 p34 焊盘核对。
- kicad-cli 导出 SVG，目视核对通过。
- Vishay 的 STEP 有授权限制，不入库；这两颗暂无 3D 模型。

**文档同步**

- 评估稿：门禁改为已定 A，新增 §5 落实。
- `power-architecture`：§1.4.2、§2 图和器件表。
- `small-parts-lock`：§0 新增 3 行，§1 解除"≤ 20 V"。
- 其他：
  - `handheld-terminal-min-system`：第 29 项、汇流拓扑；
  - `current-bom-min-system-map`；
  - `surge-protection-review`：头注；
  - `port-tvs`、`schematic-readiness`、`kicad-library-readiness`、`footprint-audit`、`specs/README`；
  - 电源树 HTML：节点、详表 4 行、KPI、待实测。

**锁料**

- `.pcba-workflow/sourcing-lock.csv` 新增 6 行：
  - 客供 U0115、U0116、Q0110、R0110；
  - 外购 D0113、D0114。
- D0112 的备注改为"24 V 误接已由上游 Q0110 阻断"。
- `validate_sourcing_lock.py` 对新行只剩两类预期报错：
  - 客供件 stock_quantity 待用户提供；
  - Q0110 / R0110 没有 3D 模型。

**手册**

- 新增 `docs/datasheet/BZT52C15/`（ds18004.pdf）和 `docs/datasheet/SMAJ24CA/`（littelfuse-smaj.pdf），附 README，并加入索引。

## 10-09 用户补充

- 4 种库存件数量足够。锁料表里这 4 行的 stock_quantity 按订购量 10 填写。
- `LTC4368-2` 用工业级：
  - 符号改名为 `pascal:LTC4368IMS-2`（工作温度 −40~85 °C，整机目标是商业级，够用）；
  - 锁料表、评估稿、`power-architecture`、`small-parts-lock`、`kicad-library-readiness` 同步修改。
- 仍用 `WSL2726`。Nano-Fit 附近局部净空 ≥ 3.0 mm 改记为布局 / 结构约束。
- 校验脚本对新行只剩 Q0110 / R0110 没有 3D 模型这一类预期报错。

## 后续

- 布局时把 `WSL2726` 放在 Nano-Fit 座的局部高区内，并在结构评审中核对 ≥ 3.0 mm 净空。
- 画 01 页时：
  - Q1 栅极 3.3 nF 到地；
  - RETRY 脚选锁存或电容重试；
  - `LTC4368` SHDN 默认拉高；
  - `LM74700` EN 直接接 ANODE（常开）。
- 首板实测：Nano-Fit 口 24 V 误接、反接、VIN 节点短路时的动作波形。
