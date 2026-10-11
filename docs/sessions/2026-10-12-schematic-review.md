# 2026-10-12 原理图全量复审

## 目标

结合现行 SDR 设计规格、器件 datasheet 与应用手册，重新检查 `pascal-sdr-min` 原理图的电气正确性。

## 决策与约束

- 本轮为只读审计，不修改原理图、PCB、BOM 或固件。
- 电气源以 `hardware/kicad/tools/pages/*.py`、库生成器及重新生成的 KiCad 网表为准，不以旧审查结论替代现行连接。
- 审查状态为 `BLOCKED`：发现 1 项 critical 和至少 4 项已复证的 major 电气缺陷。
- ERC、层次网和意图网检查通过只证明规则/连通性未回归，不能代替器件应用条件、模拟裕量和高速 SI 审查。

## 主要结论

- `T1001–T1006` 的 TCM1-83X+ 自建符号/接法与原厂 Config K 脚位不符：pin 2 应为 Primary/GND，pin 1/6 为 NC；当前六路射频链受影响。
- AD9545 的 10 MHz REFA 采用差分 AC 耦合，但手册只保证该模式用于 `>10.24 MHz`。
- RV-3028 后备锂电直连，缺 100–1000 Ω 限流电阻，且 VDD/VBACKUP 缺各自局部 100 nF。
- ADRV9009 两路 TX 馈电区缺手册要求的本地 10 µF 储能。
- LM74700 的 ANODE/NF_CS 缺手册 §6.3 要求的 22 nF 对地电容。
- USB3320 Device-only 的 ID 脚悬空；ULPI DATA[7:0]/STP 缺 UG583 推荐的 MPSoC 端 30 Ω 串阻位。
- 入口 TVS 与后级绝对最大额定值裕量很小；稳压器环路/有效电容/热、高速通道 SI 仍缺最终 PCB 条件下的闭合证据。
- 锁料校验仍因 D9WRW 为 EOL、SGM3833B 为 NRND 且行状态写 PASS 而为 `BLOCKED`。

完整分级记录写入 `.pcba-workflow/circuit-review.md`。

## 验证结果

- KiCad 10.0.6 ERC：0 error，4 条既有 `pin_to_pin` warning。
- `selftest.py`：25 sheets，242/242 层次网通过。
- `conncheck.py`：4070 个 intent pins，0 missing、0 conflict、0 short、0 open。
- 复核 TPD4E02B04 官方符号：pin 3 与隐藏 pin 8 同坐标并同接 GND，排除悬空误报。
- 电源树 `power-tree-and-sequence-2026-10-08.html`、时钟树 `clock-tree-2026-10-10.html` 及相关 `docs/specs/*.md` 已查；本轮未改设计，文档无需同步修改。
- 本轮未改位号、器件有无、层或坐标，位号对照图未重出。

## 文件创建或修改

- 更新 `.pcba-workflow/circuit-review.md`：写入本轮分级发现与门禁结论（该路径按现有规则被 Git 忽略）。
- 新增本会话记录 `docs/sessions/2026-10-12-schematic-review.md`。
- 未修改原理图、PCB、生成器、规格文档或固件。

## 开放问题 / 下一步

1. 获得修改授权后，优先修复 TCM1-83X+、AD9545 10 MHz 输入、RV-3028、TX 本地储能和 LM74700 ANODE 电容。
2. 同批处理 USB3320 ID、ULPI/SD 串阻与时钟去耦，并重新生成原理图、网表、ERC 和连接检查。
3. 原理图修改后同步电源树、时钟树、相关 spec、锁料表和 PCB；如器件/位号/坐标变化，重出正反面位号对照图。
4. PCB 冻结前完成 PDN/环路、热、浪涌及 LPDDR4/JESD/PCIe/USB SI 证据闭合。
