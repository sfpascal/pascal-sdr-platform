# 2026-10-08 补缺失原理图符号与封装

- 日期：2026-10-08
- 会话：补充缺失的原理图符号及封装（承接 PCB 就绪审计 §2）
- 目标：画原理图前把审计列出的符号 / 封装缺口全部补齐，引脚逐颗对手册。

## 决定与约束

- 全部走生成器 `hardware/kicad/lib/tools/gen_pascal_lib.py`（库文件是生成物，不手改）。
- 新增 8 个符号：`TPS70918DBVR`、`TPS70930QDBVRQ1`、`TPS72012QDRVRQ1`、`TPS2552DBVR-1`、`TPS22918DBVR`、`TPS3808G01DBVR`、`NXS0506GU`、`TUSB1044RNQR`。Value 即订货号，所以官方已有等价符号（`TPS3808DBV`、`TPS22917DBV`）也仍自建。
- `TPS709xx` 三颗共用 `TPS70933.csv`：只适用无后缀 TPS709；`TPS709A` / `TPS709B` 的 DBV 引脚不同，不能套用。车规 `TPS709-Q1` 引脚与之相同（已下载手册核对）。
- 新增 2 个封装，均按厂家焊盘图：
  - `Nexperia_SOT1161-1_XQFN-16_1.8x2.6mm_P0.4mm`：Nexperia SOT1161-1 封装资料 Fig 2，PDF 矢量按 0.4 mm 脚距标定取坐标（焊盘 0.22×0.55，1 脚 0.65，钢网 −0.02）。不用官方 `UQFN-16_1.8x2.6mm`（那是 TI RSV 焊盘）。
  - `TI_RNQ0040A_WQFN-40-1EP_6x4mm_P0.4mm_EP4.7x2.7mm`：tusb1044 p66 焊盘（0.6×0.2）、p67 钢网（6 × 1.3×1.19，73 %，矢量确认方向）。官方同名封装焊盘为 IPC 加长 0.825，不用。
- 官方库直接用（引脚已核）：`74xGxx:74LVC2G17`（无默认封装，放置时指定 `SOT-363_SC-70-6`）、`Sensor_Humidity:SHT4x`。
- `TPS72012QDRVRQ1` 用官方 `WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm`，EP 编号 7、尺寸与 DRV0006A 一致。
- 阻焊扩展沿用板级设置（0.4 mm 脚距下 Nexperia 推荐的 0.0625 会让阻焊桥只剩约 0.055 mm）。

## 发现的问题

- `docs/datasheet/NXS0506/NXS0506-2933463.pdf` 实为 Rev 2（2022-03），只有 WLCSP `NXS0506UP`；README 写的 Rev 4.1 与文件不符。已换成 Rev 4.1（含 `NXS0506GU` XQFN16 引脚），另存 `SOT1161-1.pdf`。

## 验证

- 生成器输出 33 个符号、22 个封装；引脚数 `NXS0506GU` 16、`TUSB1044RNQR` 41（含 EP）。
- `lib_smoke_test.py` ERC：只有不连线的四类预期违规，无 pin 冲突 / 重复。
- `kicad-cli fp export svg` 渲染两个新封装目检。

## 改动文件

- `hardware/kicad/lib/tools/gen_pascal_lib.py`（SIMPLE 新增 8 项；新增 RNQ0040A、SOT1161-1 封装）
- `hardware/kicad/lib/src/pins/`：`TPS2552-1.csv`、`TPS22918.csv`、`TPS72012-Q1.csv`、`TPS3808.csv`、`NXS0506GU.csv`、`TUSB1044.csv`
- 生成物：`hardware/kicad/lib/pascal.kicad_sym`、`pascal.pretty/` 两个新 `.kicad_mod`
- 手册：`docs/datasheet/NXS0506/`（Rev 4.1 替换 + `SOT1161-1.pdf` + README）、新建 `TPS3808/`、`TPS70930/`（PDF + README）、`docs/datasheet/README.md`
- `.pcba-workflow/sourcing-lock.csv`：7 行 `pinout_verified = yes`、`cad_status = verified`
- `docs/specs/pcb-readiness-audit-2026-10-08.md` §1 / §2 / §6、`kicad-library-readiness-2026-10-01.md`、`sd-levelshift-gbe-2026-10-06.md`、`unlocked-items-audit-2026-10-07.md`

## 待办

- `NXS0506GU`、`TUSB1044RNQR` 尚未写入 `sourcing-lock.csv`（需查 LCSC 料号、库存）。
- 新增器件 3D 模型未核（锁料状态仍为 `USER_REVIEW`）。
- PCB 仍 BLOCKED：原理图 01–14 页、壳体射频口坐标 / 板框、天线频段。

## 续：NXS0506GU / TUSB1044RNQR 收尾（同日）

- 锁料：新增 `U0601` `NXS0506GUX`（GU 卷带后缀，JLCPCB/LCSC C27795240，库存 2876，1.07 USD @10，MOQ 1），封装 / 引脚 / CAD / 3D 全部核过，用户 10-06 已锁 → **PASS**；二供 `NXS0506GU-Q100X`（C22709454，同封装同引脚，当前缺货）。
- 锁料：新增 `U0113` `TUSB1044RNQR`（C2675140，6.05 USD，JLC 库存仅 4），首版 DNP（装配数量 0），保持 `USER_REVIEW`；升级 C2 数据口前要从 TI / 代理备料。`RNQT`（C2876352）缺货且小批量单价翻倍。
- 3D：新增 `hardware/kicad/lib/tools/gen_box_step.py`，按 SOT1161-1 外形图（1.8×2.6×0.5，端子 0.2×0.4×0.127）用长方体生成 STEP（Nexperia 官网 3D 下载被人机验证拦截；本机无 CAD 内核）。`TUSB1044` 直接引用 KiCad 官方 `Texas_RNQ0040A` STEP（`${KICAD10_3DMODEL_DIR}`），生成器 `FP.model` 支持 `${...}` 路径。
- 验证：临时板放两个封装，`kicad-cli pcb export step` 两个模型均载入，`pcb render` 目检正常；库重生成后只有这两个封装变化。
- 文档：`pcb-readiness-audit` 锁料统计、`sd-levelshift` 门禁、`hardware/kicad/README.md`、新建 `docs/datasheet/TUSB1044/README.md`。
- 注意：本轮有另一个编辑进程同时改 `pcb-readiness-audit` / `sd-levelshift`，重复行已由对方清理，提交前已核对无冲突。
