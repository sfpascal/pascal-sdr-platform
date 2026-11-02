# M.2 螺柱改为单面 SMT（禁 PTH）— 2026-11-01

> **2026-11-02 修订**：Fei 确认恢复手册 **NPTH Ø3.0**（对面仍无铜环）。见 [m2-standoff-npth-2026-11-02.md](m2-standoff-npth-2026-11-02.md) / [m2-spigot-feasibility-2026-11-02.md](m2-spigot-feasibility-2026-11-02.md)。下文「省略 NPTH」已废止。

## 背景

`TE_M.2_1-2199230-x_M-Key_Socket_H4.2mm` 插卡端 (0,+28.25) 原配合板上 **MH5** = `MountingHole_2.2mm_M2_Pad_Via` **通孔+过孔环**（双面占铜）。Fei 要求改为**单面焊接螺柱**、选**最小面积量产料号**，并保证**对面布线/贴装可用**；t94u 追加：封装自带 SMT 焊盘、评估拧螺钉载荷下贴片是否够稳、**禁止螺柱下 PTH/via**。

主板上 **J1303 在 B.Cu**，故螺柱焊盘须在 **B 面**（与座同面）。

## 选型（最小面积）

| 项 | 值 |
|---|---|
| **MPN** | Würth **`9774025243R`**（WA-SMSI，M2 内螺纹，L **2.5±0.1** mm，本体 OD **4.35**） |
| **LCSC** | **C22431115** |
| **手册焊盘** | 建议铜盘 **Ø5.3** +（手册）**NPTH Ø3.0** — **2026-11-02 已恢复 NPTH**；对面无铜环 |
| **对比** | PEM `SMTSO-M2-*` 最小焊盘 **≥Ø6.2** 且要求板孔 **Ø3.73**（违反禁 PTH）；同高 M2 SMT 中 Würth 土地最小 |

高度：TE 模组底面 2.48 REF / 规范 Table 14 ≈2.45；2.5±0.1 + 锡膏与既有纪要一致，首板实测。

## Before → After

| | Before | After |
|---|---|---|
| 固定件铜 | MH5 PTH Ø2.2 + Pad_Via 双面 | J1303 内 **`STANDOFF`** 单面 SMT 圆盘 **Ø5.8** @ (0,28.25) |
| 对面 | 焊环/过孔占铜 | **无铜盘/无铜环、无 via**；**有 NPTH Ø3.0 钻孔**（2026-11-02） |
| BOM | MH5 Value=M2 / MountingHole | MH5 Value=**9774025243R**，`on_board **no**`（避免双焊盘；铜只在座封装） |
| layout4 | 含 MH5 PTH | 已删 MH5（座导入后自带 STANDOFF） |

库封装层名仍写 `F.*`（标准）；放置到 B 面后为 `B.*`。生成器 `gen_pascal_lib.py` 已同步。

## 机械稳定性结论

**判定：在工艺与扭矩受控下对 2230 NVMe「有条件够用」（CONDITIONAL PASS）；不做通孔加固。**

依据：

1. Würth 手册对该料 **拧紧扭矩上限 0.2 N·m**；装配须限扭（普通十字批手感即可，禁大力）。
2. WA-SMSI 系列公开性能材料：回流焊后破坏扭矩多落在焊点侧约 **0.6–0.8 N·m** 量级，相对 0.2 N·m 使用上限有裕度；并有热冲击 / 振动类考核叙述（见 Würth SMD Spacer performance flyer）。
3. 2230 模组短、螺钉力臂短，载荷远小于长卡；本板为手持终端换盘频次低。
4. **风险**：侧向插拔剪切、跌落冲击、重复拧松仍可能伤焊点——属 SMT 螺柱通病，与是否通孔无关。

### 已做加固（全程无 PTH/via）

- 铜盘 **Ø5.8**（相对手册 Ø5.3 略放大，增加焊脚；仍小于 PEM Ø6.2）。
- Fab **四胶点**标记：回流后可选在盘外点环氧/底部填充「点焊加固」（非强制首板）。
- **`STANDOFF` 接 GND**（散热/回流路径，仅同面铺铜，**禁止**用过孔阵到对面）。
- 独立 **CrtYd** 小框，不吞掉整卡 keep-in（卡下 0402 仍允许）。

### 明确禁止

- 螺柱位置 **PTH / via**；对面**铜环**；PCIE Ø4.2 PTH。**允许**手册 **NPTH Ø3.0**（见 2026-11-02 纪要）。
- 用通孔型 PEM / 规范 Ø4.2 金属化孔方案换稳定性。

## 文件

- `hardware/kicad/lib/pascal.pretty/TE_M.2_1-2199230-x_M-Key_Socket_H4.2mm.kicad_mod`
- `hardware/kicad/lib/tools/gen_pascal_lib.py`
- `hardware/kicad/pascal-sdr-min/14_mechanical.kicad_sch`（MH5）
- `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`（J1303 刷新；删 MH5）
- `hardware/kicad/pascal-sdr-min/pascal-sdr-min-layout4.kicad_pcb`（删 MH5）
- `docs/specs/m2-socket-2026-10-07.md` §4.2
- 备份：`D:\pascal-build\pcb\TE_M.2_*before-smt-standoff-*.kicad_mod` 及对应 pcb

## Reload

Pcbnew / 原理图 **Revert 或重开** 后 Reload；Update Footprint from Library 一次 J1303。layout4 从原理图更新座子后即带 STANDOFF。勿再放 MH5 通孔。

## 可见性（t95u）

焊盘在模组尖端 **(0,+28.25)**，易被当成“没有”。已加丝印/Dwgs 标注，详见 `docs/specs/m2-standoff-visibility-2026-11-01.md`。

## 盲孔评估（t97u）

**单层够用；不需要盲孔；胶可选。** 详见 `docs/specs/m2-standoff-blind-via-eval-2026-11-01.md`。
