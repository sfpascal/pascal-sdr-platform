# 2026-10-11 缩板第二轮（继续调整）

- 日期：2026-10-11
- 会话：缩板第二轮
- 目标：在 10-10 晚 86 × 93 mm 基础上继续缩小主板。

## 结论

- 板框 **86 × 93 → 82 × 96 mm**，面积 7998 → 7872 mm²（−1.6 %；比最初 100 × 98 −19.7 %）。全部 1084 件放下，DRC 0 错误，3D 模型 89 种全部 verified。
- 规则内（射频岛留白、阻容保持 0402）已到底：82 × 95 只差 5 个测试点，宽 80 时 J0103 与 SW1201 相撞。

## 决策与约束

- 新增「背面中尺寸档」：非射频页 `U*` / `L*` 可下背面，courtyard ≤ 85 mm²、最长边 ≤ 10.5 mm，背面罚分 0.5；排除 IHLP 功率电感、`U0203` / `U0204` / `U0501` / `U0701`。结果背面 42 颗 U / L。
- 评估了两项更大的手段，用户均否决：
  - 03 射频电源 / 04 时钟页器件进射频岛（`PASCAL_RF_ANCHOR_DY=-12`）：可到 82 × 94（7708）/ 86 × 91（7826）。用户：射频岛保持留白。
  - 数字页 265 颗电阻和 ≤ 100 nF 电容 0402 → 0201（叠加上一项）：可到 82 × 91（7462）/ 86 × 89（7654）。用户：保持 0402。
- 用户同意宽度收窄到 82（射频口节距 10.0 mm）。
- `RF_ANCHOR_DY` 环境变量保留，默认 2（行为不变），便于以后复评。

## 验证

| 项 | 结果 |
|---|---|
| 试排 82 × 96 | 未放 0；正面占用 83.1 %，背面 72.9 % |
| `pdn_mpsoc.py` | 跑一次；4 件改正面（C0601、C0528、C0507、C0611）；R0517 在 BGA 中心 (−3.2, −2.8) 背面 |
| 射频岛 | `10_adrv9009_rf` 全在岛内；非射频页 0 件进岛；J1301 / J1302 在背面 |
| DRC | 0 错误；警告为丝印 / padstack；未连线 499（未布线） |
| 原理图一致性 | 44 项「从 BOM 排除」，原有问题 |
| `check3d` | 89 种 verified |

发现：1.8V_DIG 体电容 C0569 / C0570（100 µF）被 `pdn_mpsoc.py` 半径加倍兜底挤到 BGA 外约 40 mm，已记为细排项。

## 改动文件

- `hardware/kicad/tools/floorplan_pcb.py`：中尺寸背面档（`BOT_MID*`、`is_mid`）、`RF_ANCHOR_DY` 环境变量。
- `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb` / `.kicad_pro`：按 82 × 96 重建（`--write` → `pcb_rules` → `pdn_mpsoc` → `pcb_3d`）。
- 文档：
  - `docs/specs/board-outline-floorplan-2026-10-10.md`：结论、坐标表、中尺寸档规则、利用率、搜索表、§5.1 未采用手段、待办。
  - `docs/specs/mpsoc-pdn-layout-2026-10-10.md`：结论第 6 条、§9 外圈距离 / 兜底件 / 稳压器坐标。
  - 尺寸与节距：`rf-ssmp-edge-assignment`、`rf-connector-gppo-jhd-eval`、`m2-socket`、`adrv9009-supply-noise`、`handheld-terminal-min-system`、`schematic-readiness`、`pcb-readiness-audit`、`docs/specs/README.md`、`docs/CATALOG.md`、`hardware/kicad/README.md`、两份 `pascal-sdr-pcb` SKILL.md。
- 原理图未改：电源树 / 时钟树 HTML 与电源、时钟 spec 已查无需改。

## 待办

- 细排：背面 Buck / LDO（U0206 / U0209 / U0210 等）散热复核，必要时回正面；核电稳压器挪近球簇；C0569 / C0570 挪到 L0203 输出侧。
- 射频口节距 10.0 mm 与壳体 SMA / SSMP 跳线弯折核对（等 `enclosure/` 草图）。
- 原有：M.2 卡下 0402 限高 0.6 mm 写进 BOM；原理图侧补「从 BOM 排除」属性；壳体 2D 草图。
- 本轮未提交。
