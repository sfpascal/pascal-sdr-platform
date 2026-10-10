# kicad

工程：[`pascal-sdr-min/`](pascal-sdr-min/)（KiCad 10.0）。**2026-10-09 改为三层**：总图 → 6 个模块图 → 15 张页图，接口约定见 [`docs/specs/schematic-hierarchy-2026-10-09.md`](../../docs/specs/schematic-hierarchy-2026-10-09.md)。01 / 01b / 01c 三页已画（由 `tools/pages/` 生成），其余页图只有标题、待画清单和层次标签。

| 文件 | 内容 |
|---|---|
| `pascal-sdr-min.kicad_sch` | 00 总图（A2）：模块框、模块间总线、接口表、电源轨清单 |
| `M1_power` … `M6_mech` `.kicad_sch` | M1 电源 / M2 时钟 / M3 MPSoC / M4 射频 / M5 外设 / M6 机械（A3），各自挂本模块的页图 |
| `01_power_entry` … `14_mechanical`、`05b_mpsoc_pl_io` `.kicad_sch` | 页图（A3），文件名即页号 + 内容 |

`tools/` 是框架生成器（Python 3，无第三方依赖）：

- `frame_data.py`：页、模块、跨页总线和各页用到的成员。**加跨页信号先改这里**，不要在图上手加层次端口。
- `gen_frame.py --out pascal-sdr-min`：重新生成总图、模块图和页框，并更新 `.kicad_pro`。页图里已放符号时拒绝覆盖（`--force` 强制）。
- `selftest.py <临时目录>`：每个总线成员挂测试电阻，导出网表，检查跨页连通。临时目录放 `D:`。
- `kisch.py`：KiCad 10 原理图 S 表达式的最小写入库（导线按两点线段拆分，内嵌库符号）。
- `symgeom.py` / `pagekit.py`：读库符号的引脚几何，按引脚放标签、电源符号、无连接标记和阻容；`pagekit.Page` 是画页的接口。
- `pages/`：已画页的生成脚本（`p01.py`、`p01b.py`、`p01c.py`），在 `pages/__init__.py` 的 `DRAWN` 里登记。**这些页是生成物，改图改脚本**，不要在 KiCad 里手改；生成页的标题栏注释带 `MARK`，`gen_frame.py` 只覆盖带标记的页，手画页（无标记且有符号）仍受保护。

XAZU4EV 数字岛可对照 Trenz TE0820，但 LPDDR4 页必须新画，见 [`docs/specs/te0820-xazu4ev-lpddr4-reference.md`](../../docs/specs/te0820-xazu4ev-lpddr4-reference.md)。第 08/09 页（GTH、9009 数字）对照 [`docs/specs/adrv9009-zu11eg-jesd-reference.md`](../../docs/specs/adrv9009-zu11eg-jesd-reference.md)。

`lib/` 是项目库 `pascal`（已登记到工程 `sym-lib-table` / `fp-lib-table`）。不要把临时焊盘直接铺到板边，也不要改 KiCad 自带库；派生封装一律进 `pascal.pretty`。

- `lib/pascal.kicad_sym`、`lib/pascal.pretty/`：**生成物，勿手改**。改引脚 / 焊盘就改 `lib/src/` 下的数据再跑 `lib/tools/gen_pascal_lib.py`。
- `lib/src/pins/*.csv`：每颗器件的引脚表（`number,name,type,side[,unit]`，`-` 行 = 空一格），从手册引脚表录入。
- `lib/src/land/TI_*.json`：TI 推荐焊盘 / 钢网矢量，`lib/tools/extract_ti_land.py` 从手册 PDF 抽取。
- XAZU4EV 符号直接读 AMD `docs/datasheet/MPSOC/xczu4evsfvc784pkg.txt`（784 脚，按 bank 拆 11 单元）。`lib/src/xazu4ev-sfvc784-vivado2025.2-pins.csv`（Vivado 2025.2 导出，无表头，`pin,PIN_FUNC,BANK`）与它逐脚一致，留作对照。
- SFVC784 封装按 AMD UG1075 Fig 5-9 / Table 9-1 生成，不借用其它 784 球封装。
- ADRV9009 BC-196-13 的焊盘取自 ADRV9009-W/PCBZ Rev B 评估板 Gerber（U101），见库就绪度文档 §8.2。VCXO 已改为 Crystek `CVHD-950X-122.880`，焊盘按规格书 CVHD-950 Rev Z p3。
- `lib/tools/lib_smoke_test.py --out D:\...`：全部符号同图 ERC 冒烟。
- `lib/tools/gen_box_step.py`：没有厂家 / KiCad 模型的封装，按外形图用长方体生成 STEP 到 `lib/pascal.3dshapes/`（目前只有 SOT1161-1）。有 KiCad 官方模型的直接引用 `${KICAD10_3DMODEL_DIR}`，不复制进仓库。
- `lib/tools/gen_box_step.py`：没有厂家 / KiCad 3D 模型的封装，按外形图用长方体拼 STEP，输出到 `lib/pascal.3dshapes/`（目前只有 `Nexperia_SOT1161-1_XQFN-16`）。有官方模型的封装直接引用 `${KICAD10_3DMODEL_DIR}`。
- 器件清单、依据页码、未解决项见 [`docs/specs/kicad-library-readiness-2026-10-01.md`](../../docs/specs/kicad-library-readiness-2026-10-01.md) §8。

PCB：`pascal-sdr-min.kicad_pcb`（10-11 重建，**82 × 96 mm**，10 层 1.55 mm）由 `tools/floorplan_pcb.py` 按真实封装试排得到，只是布局起点。必须用 KiCad 自带 Python 跑（`"D:\Program Files\KiCad\10.0\bin\python.exe"`）；不带参数 = 搜最小板框（`--widths` 指定宽度、各自二分深度），`--size WxH --write` = 重建 PCB（会覆盖手工细排，细排开始后别再用），之后依次跑 `pcb_rules.py`、`pdn_mpsoc.py`、`pcb_3d.py`。写板时只改 `.kicad_pro` 的 `board` / `net_settings`（HDI 规则），其余字段原样还原。厂家焊盘图的 DRC 例外在 `pascal-sdr-min.kicad_dru`。坐标与规则见 [`docs/specs/board-outline-floorplan-2026-10-10.md`](../../docs/specs/board-outline-floorplan-2026-10-10.md)。

叠层与阻抗 netclass：`tools/pcb_rules.py`（同上用 KiCad python 跑）。写入 `JLCH101611Y1-2116` 叠层、8 个阻抗类 + 网名匹配，并把 PCB 上旧的 LPDDR4 `_T_/_C_` 差分网改成 `_P/_N`。`--write` 重建 PCB 后要重跑本脚本。

审图与布局调用 Cursor skill `pascal-sdr-pcb`（额外门禁在 `sdr-gates.md`），打样 DFM 对照 [`docs/specs/jlcpcb-hdi-prototype-process.md`](../../docs/specs/jlcpcb-hdi-prototype-process.md)。不要对 JESD / LPDDR4 / RF 把自动布线当完成。
