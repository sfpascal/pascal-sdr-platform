# 2026-10-10 补 3D 模型 + 刷新锁料表

- 日期：2026-10-10
- 会话：PCB 依赖检查后续（“上述 2、3 能否先补上”）
- 目标：补齐板上缺失的 3D 模型；锁料表补 `TPS2116DRLR`、刷新位号

## 决定与约束

- 39 种缺模型的封装在官方 kicad-packages3D 中也不存在（上一会话已用 GitLab API 核实），不再找下载源：
  - 有同体官方模型的借用：AD9545、TPS25730、TMP1075、9FGV0241、SN74AXC4T774。
  - 其余 34 种由 `gen_box_step.py` 生成单体长方体。X / Y / 高度取手册；方向与中心取封装 F.Fab，有 `fp_rect` 时取最大矩形，避免被 pin 1 箭头或板边示意线撑大；GPPO 直接给本体坐标。
- 长方体只用于整机干涉和高度检查。锁料表 `model_3d_status` 的逐行核对（朝向、pin 1）另做，本次不改该列。
- **Y0501 `ABS07-32.768KHZ-T` 封装错误**：原用 2.0 × 1.2 封装，实物是 3.2 × 1.5。按手册 p4 推荐焊盘新建 `pascal:Crystal_Abracon_ABS07_3.2x1.5mm`；官方 3215 件焊盘偏小 0.1 mm，属 MINOR，按“手册有推荐焊盘就自建”的口径处理。
- **新发现**：p11 / p12 / p13 的 7 颗器件仍用官方 SOT-23-5 / SOT-23-6 / VSSOP-8，没有切到 footprint-audit §2 审定的 TI 焊盘件（锁料表一直写的是审定件）。已改：
  - U1101、U1209 → `TI_DBV0005A`
  - U1103 / U1104 / U1202 / U1301 → `TI_DBV0006A`
  - U1210 → `TI_DCU0008A`
- **锁料表位号整体过期**：原理图按页编号后，24 行位号已对不上，不止 SN74LVC2G17 一行。按网表 value 匹配型号整体刷新（电感 value 写的是感值，沿用原位号，已逐个核对值与封装）。
  - 7 行数量变化：BLM31KN 2→3、BLM18KG471 3→7、BAT54J 2→3、ML414H 1→2、74LVC1G125 1→2、SS34 2→3、TVS2200 1→3。
  - 数量变化的行同步了 required / order 数量和行成本；每行 notes 里都记了变更。
- 新增 2 行，状态都是 `USER_REVIEW`：
  - U0604 `TPS2116DRLR`：LCSC C3235557，库存 75,838，10+ $0.3092。
  - Y0501 `ABS07-32.768KHZ-T`：LCSC C130253，库存 8,188，10+ $0.6076。
- 未提交（用户未要求）。

## 改动文件

- `hardware/kicad/lib/tools/gen_box_step.py`：新增 `BOXES` 表（34 种）、F.Fab 解析和单体长方体生成。
- `hardware/kicad/lib/tools/gen_pascal_lib.py`：
  - 新增 `model_path()`：本机不存在的官方模型回落到 `pascal.3dshapes/<封装名或模型基名>.step`。`stock_copy` 也走这条逻辑。
  - RSV0016A、NLG24P1、onsemi 485C 改指向本机已有的模型。
  - 新增 ABS07 封装。
- `hardware/kicad/lib/pascal.pretty/*`、`pascal.3dshapes/*.step`：重新生成（新增 34 个 STEP，以及 ABS07 封装）。
- `hardware/kicad/tools/pcb_3d.py`（新）：改写 PCB 封装实例上的模型字段，保存后保持 `.kicad_pro` 原样。本次写入 39 种封装、76 个实例。
- `hardware/kicad/tools/pages/p05.py`、`p11.py`、`p12.py`、`p13.py`：封装改动见上。
- `hardware/kicad/pascal-sdr-min/*.kicad_sch`、`pascal-sdr-min.kicad_pcb`：原理图重新生成；PCB 只改了 3D 模型字段。
- `.pcba-workflow/sourcing-lock.csv`：52 → 54 行。
- `docs/datasheet/ABS07/ABS07.pdf`、`README.md`（新）；`docs/datasheet/README.md` 登记。

## 校验

- 原理图：selftest 0 problems；conncheck 4032 个意图引脚 0 问题；ERC 0 错误 / 4 条基线警告；符号引脚在封装中都存在，封装文件都存在。
- `relink_pcb.py --dry-run`：改路径 0，关联不变。
- 3D：`pcb_3d.py --dry-run` 显示仍缺 1 种（Y0501 旧 2012 封装，GUI 更新换封装后消失）。`kicad-cli pcb render` 渲染正常。
- `validate_sourcing_lock.py`：错误比改前少 2 条（数量 / 位号数不一致、行成本），新增行没有引入新错误。剩下的是改前就有的费用、库存、3D、CAD 未核对类问题。

## 文档同步（schematic-doc-sync）

- 电源树 `power-tree-and-sequence-2026-10-08.html`：已查无需改（只换了封装，没有改位号、网络或参数）。
- 时钟树 `clock-tree-2026-10-10.html`：已查无需改（ABS07 / Y0501 只写频率和负载电容，不涉及封装）。
- 已改：
  - `footprint-audit-2026-10-08.md` §5.1：加 Y0501 和 p11–p13 两行，以及 3D 补齐说明。
  - `schematic-readiness-2026-10-09.md`、`vin-protection-stock-eval-2026-10-08.md`、`kicad-library-readiness-2026-10-01.md`：订正“无 3D 模型”的说法。
- `small-parts-lock-*`：已查无需改。用 rg 查了 2G17 / TPS2552 / J_FAN / X0401 的旧位号，没有残留。
- 无新增 spec，不需要登记 README / CATALOG。

## 待办 / 下一步

- KiCad GUI 中“从原理图更新 PCB”（按 UUID，不勾“按位号重新关联”）。比上一会话多 8 个封装替换：Y0501 + p11–p13 的 7 颗。更新后再跑一次 `pcb_3d.py`。
- 锁料表仍缺主芯片和连接器行，例如 ADRV9009、AD9528、ZU4EV、LPDDR4、QSPI、TPS62913、TPS82085、USB-C、GPPO 等。需要按 qualify-pcba-sourcing 流程补采购数据。
- `model_3d_status`：逐行核对模型朝向和 pin 1 后再改为 verified。
- 库里只剩 `Vishay_PowerPAK_SO-8L_Single_MinPad` 无模型；板上未使用，暂不处理。
