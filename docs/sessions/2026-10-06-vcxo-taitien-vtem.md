# 2026-10-06 会话：Taitien VTEM 系列 VCXO 评估

- **日期**：2026-10-06
- **标题**：VCXO Taitien VTEM 评估
- **目标**：评估 `VTEMALJANF-122.880000` / `VTEMDLJANF-122.880000` 能否作为 AD9528 PLL1 的 122.88 MHz VCXO，替代或补充现锁的 `A0145-O-002-3`。

## 做了什么

1. 从 taitien.com 下载 VT-M 型 CMOS（XO-0052 Rev 22）、VT-M 型 LVPECL/LVDS（XO-0048 Rev 21）规格书和 VCXO 编码规则（XO-0131 Rev 44），存 `docs/datasheet/VTEM/`。官网没有名为 “VTEM” 的独立规格书；按编码规则 `VTEM…` = VT 封装 + 3.3 V + `M`（倍频型），对应 VT-M 型。
2. 逐位解码两个料号；第 5 位 `D` 在编码表中不存在。
3. 用 PyMuPDF 抽 AD9528 手册 Table 4/6/21、p27/28/42，渲染 Fig 12–16 读出 CVHD-950 与 A0145-0-011-3 的相噪标记值；网上查 CVHD-950 公开相噪；从 ADRV9009-W/PCBZ BOM 与 IPC-356 网表核对样板 VCXO 周边（R407 0 Ω + C406 0.33 µF DNI、E906 30 Ω 磁珠、C407/C938 0.1 µF、MABA 变压器）。
4. 写评估文档，补 2026-10-05 会话 4 记录，在总规格书加 AD9528 匹配要求小节，更新索引。

## 决策与约束

- `VTEMALJANF`：**有条件满足**——供电、CMOS 单端接口、压控范围（0.3–3.0 V）、VC 阻抗（≥ 1 MΩ）、总牵引（±50 稳定度 + ±50 APR）、−40~85 °C、7×5 焊盘都合格；但它是内部倍频 PLL 的 VCXO，相噪比 A0145 差约 20 / 18 / 11 dB（100 Hz / 1 kHz / 10 kHz），抖动 0.6–1.2 ps，**不能当 A0145 的性能等效替代**，只适合功能 / 调试备份。
- `VTEMDLJANF`：第 5 位 `D` 查不到，**BLOCKED**。
- 若作备份：只能走 AD9528 `VCXO_IN` 单端 CMOS 模式，不能经 MABA 变压器进差分口；脚 5 在 VTEM CMOS 版是 NC（A0145 为 OUT−）。
- **不改锁、不改库**（`gen_pascal_lib.py` 未动），A0145 仍为主料；是否做共焊盘 / CMOS 旁路待用户拍板。
- 发现 `rf-clk-buck-vcxo-2026-09-24.md` 把 A0145 封装 `YSML276W197H71` 写成“约 14×9”，实为 7.0×5.0 mm；只在评估文档附注里记录，未改该页。

## 改动文件

- 新建 `docs/datasheet/VTEM/`：`XO-0052-VT-MCMOS-Type.pdf`、`XO-0048-VT-MLVPECL-Type.pdf`、`Model-Numbering-Guide_VCXO.pdf`、`README.md`
- 新建 `docs/specs/vcxo-taitien-vtem-2026-10-06.md`
- 新建 `docs/sessions/2026-10-05-4-vcxo-oy-check.md`（补写）
- 新建 `docs/sessions/2026-10-06-vcxo-taitien-vtem.md`（本文件）
- 修改 `docs/specs/handheld-terminal-min-system.md`：§4.16.2 新增 “122.88 MHz VCXO 与 AD9528 的匹配要求”
- 修改 `docs/specs/README.md`、`docs/CATALOG.md`（规格表、手册表、会话区 2026-10-05 补 `4-vcxo-oy-check`、新建 2026-10-06）、`docs/datasheet/README.md`
- 临时脚本与抽取文本在 `D:\pascal-build\`（不入库）

## 待办

- 向 Taitien 确认（详见评估文档 §6）：`D` 的含义；两个料号是否有效在产；122.88 MHz 整数 / 分数模式与杂散；实测相噪曲线；控制电压 0.3–3.0 V 与 “0–VDD” 的矛盾、1.65 V 频偏、Kv 与极性；PSRR；长期老化；**A0145 规格书**。
- 用户拍板：是否把 VTEM 作为功能备份做共焊盘 + CMOS 直连 0 Ω 选贴。
- PLL1 环路带宽定后（ADIsimCLK），确定 `VCXO_VT` RC 值。
- 下次修订 `rf-clk-buck-vcxo-2026-09-24.md` 时更正 A0145 封装尺寸描述。
