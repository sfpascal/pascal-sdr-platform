# 2026-10-10 会话 6：XAZU4EV 电源平面分割与去耦放置

**目标**：按用户要求「ZU4EV 核心电压电流较大，需确保电源平面分割合理、去耦电容紧邻管脚放置」，在 PCB 上落实平面分割与 BGA 去耦；随后按用户选定做 VCCINT 远端采样，并立「原理图改动必须同步文档」规则。

## 决策与约束

- **U0501 由 0° 改 270°**：核对封装球位（A1 左上，GTH 224 在 1–4 列，bank 504 在右下）发现 0° 时 GTH 对着 LPDDR4、DDR 背对 LPDDR4，与 `floorplan_pcb.py` 注释「GTH 朝 9009」相反。270° 后 GTH 朝 9009、DDR 朝 LPDDR4、PS-GTR 朝 M.2。就地旋转，不重跑整板 floorplan（沿用用户 keep98 决定）。
- **叠层分工**：L2 / L4 / L7 / L9 整板地；L6 电源分割（VCCINT 核心 + 向右通道到 MPM3860；1.1V 覆盖 DDR 下半区、LPDDR4 走廊并向下到 TPS65400），其余铺地；L6 与 L7 间距 0.097 mm 组成电源 / 地对。小电流核电（PSINTFP / PSINTLP / VCCINT_IO / VCU / PLL / MGT / 1.8V_DIG）走 L10 局部铺铜与 L1，交人工。
- **去耦**：0402 跨在「本轨电源球—相邻 GND 球或空脚」（含斜向），两端盘中孔；先 µF 档（稀缺电源轨优先），再 100 nF（按电源轨优先级），放不下的 100 nF 移外圈；0603 / 0805 放 BGA 外圈；1210 / 聚合物留正面。球下按 IPC 最紧档排，`.kicad_dru` 只在规则区 `MPSOC_DECAP` 内放宽 courtyard。
- **VCCINT 压降**：L6 路径估 3.4 mΩ，3 A 约 10 mV，基本吃掉 ±12 mV 余量。**用户选远端采样**（不提设定值）：
  - R0302（20.0 k，MPM3860 分压上电阻）改接新网 `VCCINT_SNS`；C0307 39 pF 前馈仍接本地 VCCINT（COT 纹波取自模块输出）。
  - R0517 0 Ω（05 页）在 BGA 背面跨 VCCINT 球 V11 与空脚 W11 位，作 net-tie。
  - R0354 100 Ω（02b 页）本地 VCCINT → `VCCINT_SNS`，采样线开路时兜底。
  - `VCCINT_SNS` 加入 `pagekit.RAILS`（电源符号），05 页加 PWR_FLAG；新位号显式指定，避免 02b / 05 页自动编号漂移。
- **新规则**（用户要求）：今后任何原理图调整都要检查并更新电源树 / 时钟树 HTML 与 spec 设计文档 → `.cursor/rules/schematic-doc-sync.mdc`（always apply）。
- PCB 只同步 `VCCINT_SNS` 一张网（脚本内），射频电源新器件仍等「从原理图更新 PCB」，避免一次带入未排布的大批器件。

## 结果

- 76 颗 0402 中 47 颗在 BGA 正背面（R0517 占一对核心球位，较之前 49 颗少 2），全部 10 µF / 2.2 µF / 1 µF 仍在球下；VCCINT 10 颗 0402 有 7 颗在核心下，3 颗 100 nF 在外圈 17–18 mm。
- BGA 背面原有 60 件非去耦器件全部移出；RTC 晶振在 BGA 边外约 1 mm。
- 外圈：10 µF ≤ 14.6 mm，47 / 100 µF ≤ 16.6 mm（距 BGA 中心）。
- R0517 两焊盘对 V11 / W11 偏差 0.11 mm；R0354 在 R0302 旁（同在背面）。
- 原理图：ERC 0 错误 / 4 基线警告；conncheck 4035 脚 0 问题；selftest 0；压字 0。
- PCB DRC（铺铜后）0 错误；警告仅基线 + `isolated_copper` 2。

## 文档同步检查（按新规则）

- 电源树 `power-tree-and-sequence-2026-10-08.html`：MPM3860 节点、器件表（分压 20.0 k / 47.5 k、远端采样）、VCCINT 精度行、页脚复核说明 → **已改**。
- 时钟树 `clock-tree-2026-10-10.html`：无时钟改动 → **已查无需改**。
- `mpsoc-pdn-layout-2026-10-10.md`：结论、§4 / §4.1 实现与布线要求、§5 去耦表、§7 验证、§8 待决 → 已改。
- `power-budget-2026-09-25.md` §6 / 器件表、`mpsoc-core-power-2026-10-01.md`：顺带修正**残留旧分压 10.0 k / 24.0 k**（原理图 10-09 已是 20.0 k / 47.5 k）。
- `docs/specs/README.md`、`docs/CATALOG.md`：条目更新。
- `small-parts-lock` / `sourcing-lock.csv`：新增为通用 0402 电阻 → 已查无需改。

## 文件

- 新增：`hardware/kicad/tools/pdn_mpsoc.py`；`docs/specs/mpsoc-pdn-layout-2026-10-10.md`；`docs/specs/assets/mpsoc-pdn-bottom-2026-10-10.png`；`.cursor/rules/schematic-doc-sync.mdc`。
- 修改：`pascal-sdr-min.kicad_pcb`（脚本输出）、`pascal-sdr-min.kicad_dru`、`floorplan_pcb.py`、`pagekit.py`、`pages/p02b.py`、`pages/p05.py`、`02b_power_core.kicad_sch`、`05_mpsoc_power_cfg.kicad_sch`；文档见上节及 `board-outline-floorplan-2026-10-10.md`、`mpsoc-decoupling-2026-10-10.md`。
- 未改：`.kicad_pro`（运行后还原）、ADI no-OS。

## 待决 / 下一步

1. `VCCINT_SNS` 细线人工布：R0517 W11 端 → R0302，0.1 mm 单线，远离 MPM_SW / BST；R0302（背面）与 R0303 / C0307（正面）细排时宜同面贴近 U0204 FB 脚。
2. 核电稳压器挪近各自球簇：U0206 / U0205 到 BGA 左下，U0207 / U0209 / U0210 到 BGA 上沿两侧，U0204 到右侧 15 mm 内。
3. LPDDR4 下移约 4 mm（正面需先让位）。
4. 射频电源新器件（ADP1763 / ADM7154 等）导入 PCB。
5. `assets/mpsoc-pdn-bottom-2026-10-10.png` 仍是 49 颗版本（未画 R0517），细排后重出图。
6. 细排开始后不要再跑 `pdn_mpsoc.py` / `floorplan_pcb.py --write`。
7. 本次未提交。
