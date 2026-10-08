# 2026-10-08 · 全部器件封装 / 焊盘对照手册审计

目标：按用户要求"检查全部器件封装和焊盘，严格按照手册全部再对照一遍"，把 82 个器件的封装逐项对照原厂外形、推荐焊盘和钢网页，并修正偏差。

## 决策与约束

- 判定口径：偏差 ≤ 0.05 mm 为 PASS；编号正确但尺寸偏离手册推荐焊盘为 MINOR；尺寸或阻焊方式与手册冲突为 FAIL。
- 因为用户要求"严格按照手册"，**FAIL 和手册给出明确推荐焊盘的 MINOR 全部改为 `pascal:` 自建封装**，不再沿用 KiCad IPC 标称焊盘。手册不给焊盘的（AD9545 / AD9528 等）保留官方件。
- 4 个 FAIL：`TPS82085` SIL0008C（应为阻焊定义 0.5 × 0.4 开窗）、`TPD4E02B04` DQA0010A（3/8 脚为宽 GND 焊盘）、`TPS72012` / `TVS2200` DRV0006A（焊盘宽于引脚）。
- TC2050、SKRTLAE010 用官方封装副本补禁布区（TC2050 两排间禁走线；SKRTLAE010 禁铜区由 Dwgs.User 画线改为 F.Cu rule area）。生成器从 KiCad 安装目录读官方件，可用环境变量 `KICAD10_FOOTPRINT_DIR` 覆盖。
- 新封装复用同外形官方 STEP 模型，原点一致。
- 保留提醒：`TPS25730` 合并焊盘号 20/23/32/34、EP 39/40；`BZB84` 用 `D_Zener_Dual_CommonAnode_KKA`；ZED-F9P ±0.05 偏差与分板 tab。

## 改动文件

- `hardware/kicad/lib/tools/gen_pascal_lib.py`：新增 21 个封装（TI DRV0006A / DQA0010A / DBV0005A / DBV0006A / DCU0008A / DCK0006A / RSV0016A / RGZ0048B / SIL0008C SMD，onsemi 485C，SGMicro TQFN-16，Renesas NLG24P1，Microchip 32QFN-5x5B，Vishay PowerPAK MinPad，C7 MfrLand，YXC YSO110TR，BLM31KN / BLM18KG / FBMJ2125，XGL4020 / DFE322520F / LQH3NP）和 `stock_copy()`；SIMPLE 表默认封装改指向新件；TPD2S300 阻焊 0.025；MT25 / XAZU 描述页码。
- 生成产物：`hardware/kicad/lib/pascal.kicad_sym`、`hardware/kicad/lib/pascal.pretty/`（共 46 个封装）。
- `.pcba-workflow/sourcing-lock.csv`：19 行 footprint 改为 `pascal:` 新件，3 颗电感 cad_status → verified。
- 新增 `docs/specs/footprint-audit-2026-10-08.md`（汇总审计）；更新 `docs/specs/kicad-library-readiness-2026-10-01.md`、`pcb-readiness-audit-2026-10-08.md`、`handheld-terminal-min-system.md`、`small-parts-lock-2026-10-07.md`、`docs/CATALOG.md`、`docs/specs/README.md`。
- 新增手册目录（各带 README，PDF 走 LFS）：`XGL4020`、`DFE322520F`、`LQH3NP`、`IHLP-2525CZ-01`、`74438356022`、`BLM31KN121SN1L`、`BLM18KG471SN1D`、`FBMJ2125HS420`（含太阳诱电 FB M 目录）、`S3225000081040`、`OT322524MJBA4SL`、`BAT54J`、`BAT54S`、`LIS2MDL`、`53261-0471`、`TC2050-IDC-NL`；`docs/datasheet/README.md` 索引加行。

## 验证

- `kicad-cli fp upgrade` 解析全部 46 个封装通过，多边形焊盘与 keepout 保留；新封装焊盘坐标逐个导出与手册数值比对；SQJ479EP 渲染与 Vishay p9 图形一致。
- `sym_equiv.py`：35 个符号引脚映射差异 0，BC-196 球坐标不变。
- `lib_smoke_test.py` ERC：只有孤立实例预期项（未连接 / 未驱动 / lib_symbol_issues），无引脚冲突。

## 补充（小 IC 子审计 A / B 回报后）

- 两份子审计与已提交修改一致；新增 `pascal:Nexperia_SOT353-1_TSSOP-5_SC-88A`（`74LVC1G125`，Nexperia SOT353-1 p3），PDF 入库 `docs/datasheet/74LVC1G125/Nexperia_SOT353-1.pdf`。
- sourcing-lock：`74LVC1G125` 封装更新；`LP5907` / `PCA9306` / `SN74LVC1T45` 的 `pinout_verified` 改为 yes（已逐脚核对手册引脚表）。
- 板级阻焊外扩：建 `.kicad_pcb` 时设 0.05 mm（TI ≤ 0.07，VSSOP ≤ 0.05）。

## 补充（Molex 105314-1204 图纸）

- 用户给出产品页 `molex.com/en-us/products/part-detail/1053141204`。脚本直连（WebFetch / curl）被站点拦截，改用 IDE 浏览器打开页面后在页面上下文中 fetch，取得 `1053141204_sd.pdf`（SD-105314-100 H1）与 `PS-105300-100-001.pdf`，入库 `docs/datasheet/105314-1204/`。
- 核对：引脚孔 Ø1.20、节距 2.50、定位柱到两排 7.18 / 9.68、CKT 1/2 远排 —— 官方封装一致；定位孔不符（图纸 Ø1.60 +0.05 圆 + 1.75 × 1.60 长圆，官方两孔 Ø1.7）→ 新增 `stock_copy` 副本 `pascal:Molex_Nano-Fit_105314-xx04_2x02_P2.50mm_Horizontal_SD105314`，库共 48 个封装。PCB 图 "9.99" 与 7.18 + 2.50 不自洽，以侧视图为准。

## 未决 / 下一步

- ~~Molex `105314-1204` 图纸仍未下载到~~（已闭合，见上）。
- ~~Molex `53261-0471` pin 1 方向待核~~：已从 molex.com 取单件图 `532610471_sd.pdf` 入库，第 2 页元件面视图与官方封装一致（旋转 180°，pad 1 = CIRCUIT 1），闭合。
- ~~XGL4020 / DFE322520F / LQH3NP 缺 3D 模型~~（已补，见下）。

## 补充（3 颗电感 3D 模型）

- XGL4020：coilcraft.com 机械模型页取得官方 `XGL4020.STEP`（Y 轴朝上），放本地 `pascal.3dshapes/Coilcraft_XGL4020.step` 并加入 `.gitignore`（原厂模型不再分发，README 写明下载步骤）。封装 rotate −90 / z +0.1；临时板 `kicad-cli pcb render` 核对：本体在板上、端子贴板、顶面起始端竖条与 pad 1 / 丝印极性线同侧。第一次用 +90 渲染发现模型倒扣，已改。
- DFE322520F / LQH3NP：Murata 产品详情站 pim.murata.com 对本机一律 404，官方 STEP 拿不到；`easyeda2kicad` 拉到的 LCSC 模型是他家通用件（CMI3225 1.3 mm 高、LVS303015），外形不符，弃用。改在 `gen_box_step.py` 增加两个长方体模型（按手册外形，含端电极），入库。
- 锁料 `model_3d_status` 三行 → `verified`，notes 记来源。
- ZED-F9P -15B 手册未入库。
- 仓库根目录未跟踪的 `.agents/` 是 `.cursor/skills` 的镜像副本，来源不明，未提交。
