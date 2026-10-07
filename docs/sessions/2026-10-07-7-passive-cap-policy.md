# 2026-10-07 会话 7：阻容规则、主电源滤波与库存钽分配

目标：复核未选型 / 未锁定器件，落实用户规则——阻容最小 0402、主电源 1210 并联不用电解、核心电源适当用库存钽电容。

## 决策与约束

- **阻容最小 0402**，够用即取最小封装。原文档里 0201 的位置（USB3 隔直与 0 Ω 直通、9009 去耦、射频 π 匹配）全部改 0402；顺带更正 USB GTR 隔直「100 nF NP0 0201」为 100 nF X7R 0402。
- **主电源 1210 MLCC**（规格书已核）：VIN / SYS `GRM32ER71H106KA12L`（10 µF / 50 V X7R）；5 V / 3.3 V 母线 `GRM32ER71E226KE15L`（22 µF / 25 V X7R）；≤ 2.1 V 母线 `GRM32ER60J107ME20L`（100 µF / 6.3 V X5R）。不用电解，`TPS65400` 手册建议的 47 µF 电解改为 1210 组。
- **库存钽**（C1-0053，Panasonic POSCAP，官网型号页核规格）：
  - VCCINT（`MPM3860`）`6TPE220MI` ×1（+1 DNP）。
  - PSINTFP（`TPS82085` #5）`4TPB68M` ×1。`TPS82085` 输出总电容 > 150 µF 可能在启动时打嗝，不能放 220 µF。
  - 5V_DIG 母线 `10TPB220ML` ×1。
  - SYS 阻尼 `25TQC22MYFD`（NRFND）预留 DNP。
  - 无料号的两种 470 µF、标签可疑的 1206 100 / 220 µF MLCC 不用；`6TPG150M` 规格待核。
  - 库存支撑 10 块板。
- 收发器轨、`TPS62913` / `TPS62916`（TI 推荐 ≤ 0805 陶瓷、有效输出电容有上下限）、LDO 均不用钽。
- UG583 v1.29 写明 VCU 不用时 `VCCINT_VCU` 可接地减漏电；**用户决定维持独立供电**（保留以后用 VCU 的可能），`TPS82085` #1 保留。
- UG583 去耦数量表已移到 AMD AR 39033 / PDM；AR 页面本次 503 未取到。

## 文件

- 新增：`docs/specs/passive-cap-policy-2026-10-07.md`；`.cursor/rules/passive-parts.mdc`。
- 修改：`power-architecture`、`usb-ulpi-ss-protect`、`rf-balun-tcm1-83x`、`minimum-system-hardware-framework`、`current-bom-min-system-map`、`bom-audit-2026-09-23`、`handheld-terminal-min-system`、`mpsoc-core-power`、`unlocked-items-audit`、`CATALOG.md`、`specs/README.md`。

## 未决 / 下一步

1. ~~`VCCINT_VCU` 是否接地~~ 已定：独立供电。
2. 电感选型（`TPS65400` ×4、`TPS62913` ×3、`TPS62916`、`SGM3833`），连同 `TPS65400` 补偿（含 `10TPB220ML` ESR 零点）。
3. 0402 阻容料号批量锁（`$qualify-pcba-sourcing`，嘉立创基础库）。
4. 核实 `6TPG150M` 规格、库存 1206 大容量 MLCC 的真实料号。
5. 用 PDM / AR 39033 定 MPSoC 各轨去耦数量；扇出阶段核 SFVC784 / BC-196 背面 0402 位。
6. 其余未锁器件见 `passive-cap-policy` §4.1，最大缺口仍是上电时序文档。
