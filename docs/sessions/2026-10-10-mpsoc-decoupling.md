# 2026-10-10 MPSoC 去耦核实

目标：按 Xilinx PDM 工具和 PCB 布局核实全部去耦电容，并按结论修正原理图。

## 决定与约束

- PDM 2025.2 的 UltraScale+ XA 去耦计算只在 GUI 里可用，batch Tcl 只有通用命令，无法自动运行。
- 验证 PL 工程仅约 394 LUT，导入 PDM 会严重低估；改以 AR39033 / UG583 v1.19 表 1-9 的满载值为保守基线（用户选择），完整 HDL 后在 PDM 中复算并只做删减。
- 仓库还没有 `.kicad_pcb`，布局核实改为写入布局约束（UG583 表 1-11 距离 + BGA 背面 10 µF 0402 优先）。
- VCCINT 与 VCCINT_IO/VCCBRAM 分开供电符合 MPSoC 规则（只要求 VCCINT_IO 接 VCCBRAM）。
- VCC_PSPLL 加 100 µF：TPS72012 只要求 Cout ≥ 2.2 µF、ESR < 250 mΩ，无上限。
- 原有 100 nF 保留（不在 Xilinx 表内），布局时让位给 10 µF 0402。

## 文件变更

- `hardware/kicad/tools/pages/p05.py`：核电去耦清单改为 AR39033 基线（VCCINT 330/4×100/47/10、VCCINT_IO 47/10、PSINTFP 2×100/2×10、PSINTLP 100/10、PSPLL 100/10、1.8V_DIG 2×100/47/6×10）。
- `hardware/kicad/tools/pages/p05b.py`：HP bank 47 µF + 3×10 µF 0402；HD bank 47 µF/10 V + 4×10 µF/10 V 0402。
- `hardware/kicad/tools/pages/p08.py`：PS_MGTRAVTT（含 MGTVCCAUX）补 4.7 µF。
- 重新生成全部 `.kicad_sch`；conncheck 3959 脚 0 问题，selftest 0 问题，ERC 与基线一致（2 error + 4 warning pin_to_pin），压字 0。
- 新增 `docs/specs/mpsoc-decoupling-2026-10-10.md`：每轨核实表 + 布局约束。

## 续：稳压器电容上限与料号（同日）

- 核 `TPS82085` 手册 p11：> 150 µF 只要求启动期降载，非硬上限。PSINTFP 合计约 315 µF，启动峰值约 1.15 A ≪ I<sub>LIM</sub> 最小 3.7 A，保留 68 µF 钽；`passive-cap-policy` §3.2 原「须 ≤ 150 µF」一句加 10-10 更正。
- `passive-cap-policy` §4.2 增加 MPSoC 新增容值的候选料号（330 µF X6S 1210、100 µF 0805、47 µF 0603/0805、10 µF 0402 X6S / 10 V），状态为候选，待嘉立创库存与 DC 偏压核实。
- 按用户要求提交（含 10-09 第 7、8 轮未提交的原理图 / 文档修改）。

## 续 2：料号锁定（同日）

- 逐颗核 Murata / Samsung 规格页与 LCSC / 嘉立创库存：330 µF `GRM32EC80E337ME05L`（C314600）、47 µF 0603 `GRM188R60J476ME15D`（C140782）、47 µF/10 V 0805 `GRM21BR61A476ME15L`（C124129）、10 µF X6S 0402 `GRM155C80J106ME11D`（C237279）、10 µF/10 V 0402 `CL05A106MP8NUB8`（C307415）。
- 100 µF 0805 原候选 `GRM21BR60J107ME15L` 库存仅数十颗（每板需 10 颗），改 Samsung `CL21A107MQYNNWE`（C6882730）。
- `passive-cap-policy` §4.2 候选表改为锁定表（每板用量、库存），并修正上次插入位置把原表末行挤出的问题。

## 待办

- 完整 PL 设计后：`report_power -xpe` 导出，PDM GUI 导入复算，按结果删减电容。
- 布局阶段按 `mpsoc-decoupling` 约束逐颗核对距离与过孔。
- ~~BOM 锁定~~：10-10 已完成。
- 首板实测 PSINTFP（`TPS82085` #5）启动波形，确认不触发打嗝。
