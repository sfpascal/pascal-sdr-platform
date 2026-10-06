# 2026-10-05（3）：射频座门禁关闭 + Type-C 1240H 建封装

**目标：** 记录用户对射频座三项的确认；按 Type-C 资料建 `UT12113-1240H-7H` 封装。另：用户要求本次及以后会话一律用中文。

## 决策与约束

- **GPPO-JHD12 为全擒纵**（用户确认）；**嘉立创可做板边铣缺口 + 槽壁镀覆**（用户确认）；**SSMP / GPPO → SMA 跳线用现有转接线**，型号暂不锁。射频座门禁全部关闭。
- 用户给的 Type-C 参考图（`c364d36e….pdf`）标题栏是 **`UT12113-11601-7H` / `11602-7H`**（C/H 1.6，焊盘 0.35 × 0.80 两排、L 形槽），与已锁 `1240H`（C/H 2.42，0.27 × 0.90 错位两排、8 条外壳槽）焊盘不同。问用户后决定：**保持 `1240H`，按仓库里 1240H 自己的图纸建库**。参考图入库备查，不采用。
- 1240H 图纸是**矢量 PDF**（之前误判为图片）。用 PyMuPDF 取图形路径，按 18 pt/mm 换算（用脚距 0.5、焊盘 0.27 × 0.90 校准），再逐项对标注：两排间隙 0.73、错位 0.25、B12 到圆孔 0.725、孔距 7.20、外壳槽间距 8.64 / 9.20、孔线到中排 / 前排槽 1.55 / 5.15，全部吻合。右定位孔拟合为 0.85 × 0.70 长圆，左为 Ø0.70 圆。
- L 形外壳槽用两条长圆槽叠成（KiCad 无 L 形钻孔）。外壳脚号 `SH` 对应自带 `Connector:USB_C_Receptacle`。
- 新增工作区规则 `.cursor/rules/language-zh.mdc`：会话一律中文。

## 校验

- 生成器：25 符号 / 18 封装；`kicad-cli fp upgrade --force` 全部通过；Type-C 34 个焊盘（24 + 8 槽 + 2 NPTH）。
- SVG 渲染与图纸第 2 页一致。

## 改动文件

- `.cursor/rules/language-zh.mdc`（新）
- `hardware/kicad/lib/tools/gen_pascal_lib.py`：新增 `ut12113_1240h()`。
- `hardware/kicad/lib/pascal.pretty/USB_C_Receptacle_FIT_UT12113-1240H-7H.kicad_mod`（生成物）
- `docs/datasheet/USB-TYPE-C/UT12113-11601-7H_11602-7H.pdf`（用户参考图，入库备查）及该目录 `README.md`
- `docs/specs/typec-foxconn-ut12113-2026-09-24.md`：门禁、新增 §6 封装。
- `docs/specs/rf-connector-gppo-jhd-eval-2026-10-05.md`、`rf-connector-jlink-ssmp-2026-09-25.md`、`handheld-terminal-min-system.md`、`current-bom-min-system-map.md`：射频座三项确认、跳线不阻塞；Type-C 封装状态。
- `docs/specs/kicad-library-readiness-2026-10-01.md`、`schematic-readiness-2026-10-01.md`、`docs/datasheet/README.md`、`docs/CATALOG.md`：计数 18、Type-C 移出未决、更正"图片 / 沉板"误判。

## 待办 / 未决

1. ~~Type-C 板厚 1.2 vs 1.55~~ **用户已接受**（同日追加）。
2. ~~嘉立创 0.50 金属化槽~~ **用户确认可做**（同日追加）。外壳槽是否做通孔回流钢网，出钢网时再定。
3. Type-C 板边位置按壳体开口定（插口面约在封装 y = +8.36）。
4. `TUSB1044`（C2 预留）未建库，首版不贴。
