# 2026-10-10 会话 11：PCB 缩板（FX23L 下背面、阻容下背面）

- **日期**：2026-10-10（晚）
- **标题**：尽可能减小 PCB 板子尺寸
- **目标**：板子尽可能小；两个 60pin 扩展接口（FX23L-60S，J1301 / J1302）放背面；背面合理利用，部分阻容移到背面。

## 结论

- 板框 **100 × 98 → 86 × 93 mm**，面积 9800 → 7998 mm²（−18.4 %）。全部 1084 件放下，DRC 0 错误，3D 模型 89 种全部 verified。
- 面积最小的一档是 82 × 97（7954 mm²）。选 86 × 93 的理由：面积只多 0.6 %，射频边宽 4 mm，射频口节距 10.67 mm（82 宽时只有 10.0），形状更接近正方形。
- 缩深度的关键是 **M.2 横放**。竖放时射频岛 30 mm、XAZU 28 mm、M.2 座加卡加螺柱 38 mm 三段纵向串在一起，深度至少约 97 mm。

## 决策与约束

| 项 | 决定 |
|---|---|
| FX23L ×2 | 背面，沿两长边 (6.5 / 79.5, 56.5)，90°；只有四角 Ø1.2 定位柱穿板，正面逐柱让位 |
| M.2 2230 | 背面**横放**（J1303 90°），座在 XAZU 投影右下（靠 PS-GTR），卡朝 −x，压 XAZU 背面投影下半；螺柱 MH5 离 BGA courtyard 0.3 mm |
| M.2 卡下 | 只许 0402 / 0201、元件高 ≤ 0.6 mm（TE 座双面盘余 0.98 mm，扣后 0.38 mm）；`m2-socket` 原「投影下不放元件」改为此条；换 Foxconn 座须复核 |
| 背面尺寸上限 | 一般件 courtyard ≤ 20 mm²、最长边 ≤ 5.2 mm（原 12 mm² / 4.6 mm）：1210、钽 B 壳、SOT-23-6、MicroSiP、QFN-3×3 可下 |
| 背面偏好 | 非射频页阻容 / 磁珠背面罚分 0.5 mm（原 3 mm）；射频、时钟页阻容仍偏正面 |
| XAZU 背面投影 | 试排时整块空着，只给 `pdn_mpsoc.py` 放球下 0402；移出件由 60–74 降到 0 |
| 射频岛 | `10_adrv9009_rf` 页器件强制在岛内（y < 30） |
| 射频边宽度 | 原 RF spec「净宽 ≥ 90 mm」按「尽可能小」放宽到 86 mm；要回到 ≥ 90 用 `--size 90x91`（+2.4 %） |
| TF / TC2050 | 改为骨架内自动落位：TF 背面避开 FX23L / M.2 卡 / F9P；TC2050 正面，夹子区不进 M.2 卡下 |
| 人机边 | 铷钟 GPPO → FPC → 键 ×3 从右往左排，板宽收窄时不再互压 |

## 文件改动

**脚本**

- `hardware/kicad/tools/floorplan_pcb.py`：
  - 布局：FX23L 放背面；M.2 横放（`--m2 h|v`）；穿板件改为逐焊盘让位（`thru_rects`）；BGA 背面预留；射频页限在岛内；放宽背面尺寸，并降低阻容的背面罚分。
  - 骨架：TF / TC2050 自动落位；人机边从右往左排；F9P 让开 GPPO 地脚；LPDDR4 直接下移 4 mm。
  - 搜索与输出：矩形搜索（`--widths` 每个宽度二分深度，`--reuse-net` 供并行用）；写板时同步 DNP 属性。
- `hardware/kicad/tools/pdn_mpsoc.py`：
  - 板框改从 Edge.Cuts 读，射频岛下沿取 `floorplan_pcb.RFD`；M.2 卡区按座子与螺柱的相对方向算，横放竖放都能用。
  - 放置兜底：背面放不下时退到正面，两面都满再把半径加倍。
  - 外圈腾位只腾 0603 及以下，且排除采样电阻（修复了 R0517 被挪出核心球下的问题）。

**生成物**

- `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`：整板重建，依次跑了 `pcb_rules.py` → `pdn_mpsoc.py` → `pcb_3d.py`。
- `.kicad_pro` 内容没变。

**文档**

- `docs/specs/board-outline-floorplan-2026-10-10.md`：全文更新，包括新板框、固定件坐标、分区规则、FX23L 背面影响、搜索结果表和复现命令。
- `docs/specs/mpsoc-pdn-layout-2026-10-10.md`：结论第 6 条；§5 1210 说明；§8 第 3、4 项关闭并新增第 6 项；新增 §9（M.2 卡压 BGA、外圈距离、稳压器新坐标、DRC 和一致性）。
- `docs/specs/rf-ssmp-edge-assignment-2026-09-25.md`：射频边宽度放宽到 86 mm，更新门禁行的 7 口坐标。
- `docs/specs/m2-socket-2026-10-07.md`：模组投影下从「不放元件」改为「0402 ≤ 0.6 mm」。
- `docs/specs/adrv9009-supply-noise-2026-10-10.md`：「板框保持 100 × 98、PCB 不重排」改为已重建，新器件全部入板。
- `docs/specs/handheld-terminal-min-system.md`：5 处板框数字。
- `docs/specs/rf-connector-gppo-jhd-eval-2026-10-05.md`：补新的射频边宽度。
- `docs/specs/schematic-readiness-2026-10-09.md`、`pcb-readiness-audit-2026-10-08.md`。
- 索引：`docs/specs/README.md`、`docs/CATALOG.md`。
- `hardware/kicad/README.md`。
- 技能：`.cursor/skills/pascal-sdr-pcb/SKILL.md`、`.agents/skills/pascal-sdr-pcb/SKILL.md`。

**文档同步检查**：本次没有改原理图、原理图生成器或符号库。电源树和时钟树 HTML 不涉及板框与位置，已查无需改。锁料表没有换料，无需改。

## 验证

| 项 | 结果 |
|---|---|
| 试排 86 × 93 | 未放 0；正面占用 82.7 %，背面 71.0 % |
| `pdn_mpsoc.py` | 移出 0、失败 0；球下 47 颗 0402 + R0517（BGA 中心 (−3.2, −2.8)）；3 件改到正面（C0918、R0481、R0482） |
| 器件分布 | 正面 420 / 背面 664；阻容磁珠背面 602 |
| DRC | 0 错误；警告：丝印 431、padstack 32；未连线 499（未布线） |
| 原理图一致性 | DNP 已同步；剩 44 项「从 BOM 排除」不一致（测试点 / 安装孔 / Fiducial 封装自带，符号未勾），原有问题 |
| `sourcing_lock.py check3d` | 89 种封装全部 verified |

## 过程中的问题

- 第一版只让阻容下背面、BGA 投影不预留，试排可到 82 × 92。但 `pdn_mpsoc.py` 需要移出 74 件，满板找不到位置，有 37 件失败；随后又发现 1210 留在 BGA 投影里，与球下去耦短路。改为 BGA 背面整块预留后彻底解决，代价是板框面积多约 3 %。
- `pdn_mpsoc.py` 必须从新生成的板起跑。本次误连跑了两次，已按完整顺序重跑。
- 并行搜索会覆盖 `floorplan.json`；最后已按 86 × 93 重新生成。

## 待办 / 下一步

1. 壳体：新板框、安装孔中心距 78.8 × 85.8、FX23L 扩展板从背面插接的叠高与背面限高，交 `enclosure/` 出 2D 草图。
2. BOM：M.2 卡下的球下 0402 要选厚 ≤ 0.6 mm 的档；SSD 座限 TE（Foxconn 座需复核余量）。
3. 射频口节距 10.67 mm 对 SSMP 跳线弯折和壳体 SMA 间距的影响，等壳体草图核对。
4. 原理图侧给测试点、安装孔、Fiducial 符号勾「从 BOM 排除」，消掉 44 项一致性差异。
5. 核电稳压器按 `mpsoc-pdn-layout` §9 挪近球簇（U0207 / U0209 / U0210 / U0211），细排时做。
6. 未提交（等用户说提交）。
