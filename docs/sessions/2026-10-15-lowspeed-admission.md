# 2026-10-15 摊 courtyard → 分类 via_dangling → 低速准入

**目标：** 收 courtyard 叠压、分类并清理可清悬空孔，据此给出普通低速布线准入结论。

## 决策与约束

| 项 | 结论 |
|---|---|
| 普通低速控制线 | **CONDITIONAL GO（受限试布）** |
| LPDDR4 / JESD / RF / 电源关键 | **仍 NO-GO** |
| Placement freeze / 发板 | **仍 NO-GO** |

**允许：** 仅 `Default` 类、非阻抗网；数字岛内；避开 LPDDR4 / JESD / RF / 电源走廊与 BGA VIP 扇出待平面连接区；铜不冻结。

**禁止：** 占用保留走廊；把试布铜当冻结；关键或阻抗类网；宣称低速冻结（须先关 F12/F14/F15 使用约束，并再降走廊密度）。

**§11 物理前置对照（remediation）：**

| 条件 | 状态 |
|---|---|
| §5.4 主归位 / 射频岛违规 | 已基本关闭（前序会话） |
| 三颗 BGA P/G 扇出 | 近旁同网过孔 100% |
| 低速网不误入阻抗类 | `RF_DIFF` 24/24；清单已导出 |
| 背面全局 + BGA 局部 fiducial | 已落 |
| 短路 | **0**（DRC 15h） |

**残余风险（不阻断受限试布，阻断冻结）：**

- courtyard 叠压 **25**（大件软叠，自动摊不开）：含 `J0601`/`R0714`/`C0448`、`U060x` 簇、`Y0402`/`C0412`、`U0602`/`U0801` 等 → **USER_REVIEW**
- `via_dangling` **89**：分类全为 `expected_fanout_stack`（VIP 叠孔待区铜/短铜连焊盘，**非**孤儿）；L10 孤儿已清 **0**
- 未连接 **499**：尚未布线预期
- LPDDR/JESD 走廊±4 mm 器件密度仍高（前序评估 ≈50 / 83）

## 本轮动作与证据

1. **摊 courtyard**（`fix_courtyard_from_drc.py`）：第一遍挪约 30 件；第二遍 0 可挪；残余 25 FAIL。
2. **分类 via_dangling**（`classify_via_dangling.py`）：清 L10 孤儿 31；匹配孔 178 全归 `expected_fanout_stack`；disposition = keep，靠区填/短铜连焊盘，不布信号线。
3. **DRC 15h**（`D:/pascal-build/pcb/drc_report_2026-10-15h.json`）：总 **533**；短路 0；courtyard 25；dangling 89；`holes_co_located` 199（叠孔预期）。
4. **分类 JSON：** `D:/pascal-build/pcb/via_dangling_class.json`
5. **位号对照图：** 已重出 `assembly/refdes-top.pdf` / `refdes-bottom.pdf`（courtyard 挪件后）。

## 文档同步

| 文档 | 变更 |
|---|---|
| `docs/specs/pcb-start-readiness-2026-10-12.md` | §1 低速行 → CONDITIONAL GO；快照行；§4.2 / §6 改写 |
| `docs/specs/pcb-remediation-plan-2026-10-12.md` | 现状基线一句：低速受限试布 |
| `docs/specs/pcb-layout-handbook-2026-10-11.md` | 步骤 5：准入已批受限试布 |
| 电源树 / 时钟树 HTML | 已查无需改（未改原理图） |

## 未决 / 下一步

1. 对余 25 courtyard 做人工 USER_REVIEW 或挪邻居（含 `J0601` TF 走廊与电源 IC 簇）。
2. 区填复核：确认 `expected_fanout_stack` 孔已由平面/短铜接到同网焊盘，再视 PI 是否降 dangling 计数。
3. 走廊±4 mm 再清器件后，可申请「低速铜可冻结」升级（仍非关键）。
4. 关键布线仍等 F05/F06、叠层回签与走廊预算。
