# kicad

工程：[`pascal-sdr-min/`](pascal-sdr-min/)（KiCad 10.0，2026-10-01 建骨架）。根图 = 00 封面，下挂 01–14 共 14 张层次子图，分页按 [`docs/specs/schematic-readiness-2026-10-01.md`](../../docs/specs/schematic-readiness-2026-10-01.md) §5（框架 §12 旧分页已作废）。子图目前只有占位文字，未放任何符号；`kicad-cli sch erc` 0 违规。

| 文件 | 页 |
|---|---|
| `pascal-sdr-min.kicad_sch` | 00 封面 / 框图 / 电源树索引 / BOOT 表 |
| `01_power_entry` … `14_mechanical` `.kicad_sch` | 01–14，文件名即页号 + 内容 |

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

审图与布局调用 Cursor skill `pascal-sdr-pcb`（额外门禁在 `sdr-gates.md`），打样 DFM 对照 [`docs/specs/jlcpcb-hdi-prototype-process.md`](../../docs/specs/jlcpcb-hdi-prototype-process.md)。不要对 JESD / LPDDR4 / RF 把自动布线当完成。
