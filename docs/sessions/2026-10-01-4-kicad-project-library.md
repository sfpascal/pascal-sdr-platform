# 2026-10-01（4）：项目库 `pascal` 建库（符号 + 封装脚本生成）

**目标**：用户「可以继续做全部」——按 [`kicad-library-readiness-2026-10-01.md`](../specs/kicad-library-readiness-2026-10-01.md) §6 执行：项目库骨架、补缺失手册、从手册数据批量生成符号与封装、kicad-cli 校验。

## 结论

- 项目库 `hardware/kicad/lib/pascal.kicad_sym`（**23 个符号**）+ `pascal.pretty/`（**13 个封装**）已生成，并登记到 `pascal-sdr-min` 的 `sym-lib-table` / `fp-lib-table`。
- 主芯片全部有了：
  - XAZU4EV：784 脚，按 bank 拆 11 个单元；SFVC784 封装按 UG1075 生成。
  - ADRV9009：196 球，3 个单元；封装 BC-196-13。
  - D9WRW：200 球，3 个单元；封装 WFBGA-200，焊盘 0.35。
  - MT25QU：TBGA-24，焊盘 0.40。
- 电源 / 时钟 / 接口 IC 全部有符号；自建异形封装 4 个：MPM3860、TPS62916 RPY、TPS259474L RPW、HD3SS3212 RKS。
- 另自建：TPD2S300 YFF、SK68XX-EC15、ROM1490X、ML414H、FTSH-105。
- 校验结果：
  - 引脚 / 球数对账一致：784 / 196 / 200 / 24。
  - kicad-cli 强制解析回写通过。
  - SVG 目检与手册图一致。
  - ERC 冒烟只有不连线导致的预期违规，无叠脚冲突。
- **新发现的设计问题**：`VCC1-A3B`（PS_REF_CLK）代码 A = 5.0 V 供电，不能直接用，须换 3.3 V / 1.8 V 版本（料号待定）。
- **设计决定（须复核）**：ADRV9009 焊盘 ADI 不给，取 Ø0.40 NSMD，投板前对 `ADRV9009-W/PCBZ` Gerber。
- 更正：审计页说 `JL-SSMP-JHD02B` "无手册"不对，仓库有图纸 jpg，但只有最小焊接区，不足以出封装。
- 未解决（须向厂家要资料）：
  - Type-C 座 `UT12113-1240H-7H`：沉板开槽，图纸为图片。
  - `JL-SSMP-JHD02B`。
  - VCXO `A0145-O-002-3`：无规格书。
  - `GDH04S04`：图纸 403。
  - `SK6812` 1515 实际订货型号待确认。

## 关键做法

- 引脚表全部落成 `hardware/kicad/lib/src/pins/*.csv`，逐脚从手册录入，可追溯。
  - XAZU4EV 直接解析 AMD `xczu4evsfvc784pkg.txt`。
  - D9WRW 按 Micron Figure 6 文字坐标抽取。
- TI 封装从手册矢量图抽取（`extract_ti_land.py`）：
  - 比例按已知脚距逐页标定，因为 TI 页面上的 "SCALE nnX" 与实际不符。HD3SS3212 的侧脚位置就是这样定的：列距 (2.3) 与钢网图一致。
  - 编号用页面上的脚号文字核对。
- 符号同名电源脚叠放，隐藏的副本用 passive，避免隐式全局网络；NC / DNU 不叠放。
- 器件名只用 BOM 映射表里已有的订货号；不自编后缀。顺手纠正了初稿里写错的 `NCV59748MN1ADJTBG`，正确为 `MWADJTBG`。
- AD9528 CP-72-6 EP 从 ADI 图纸确认为 5.30 SQ，自带 `LFCSP-72-1EP_10x10mm_EP5.3x5.3mm` 可用。

## 改动文件

- 新建：
  - `hardware/kicad/lib/pascal.kicad_sym`
  - `hardware/kicad/lib/pascal.pretty/*.kicad_mod`（13 个）
  - `hardware/kicad/lib/src/pins/*.csv`（23 个）
  - `hardware/kicad/lib/src/land/TI_RPY0014A.json`、`TI_RPW0010A.json`
  - `hardware/kicad/lib/tools/gen_pascal_lib.py`、`extract_ti_land.py`、`lib_smoke_test.py`
- 修改：`hardware/kicad/pascal-sdr-min/sym-lib-table`、`fp-lib-table`（登记 `pascal`）
- 新增手册（LFS）：
  - `MPSOC/ug1075-…-v1.13.pdf`
  - `AD9528/cp_72_6-package.pdf`
  - `SQJ479EP/`、`V15P8HM3/`、`BZB84/`、`TUSB1044/`、`VCC1/`、`SK6812/`、`FTSH/`
- 文档：
  - `docs/specs/kicad-library-readiness-2026-10-01.md`：新增 §8，更正 JL-SSMP 一行。
  - `docs/datasheet/README.md`。
  - `docs/specs/current-bom-min-system-map.md`：VCC1-A3B 5 V 警告。
  - `docs/specs/schematic-readiness-2026-10-01.md`。
  - `docs/specs/README.md`、`docs/CATALOG.md`、`hardware/kicad/README.md`。

D: 构建树（不入库）：`D:\pascal-build\pins\`（手册抽取辅助脚本、渲染图）、`D:\pascal-build\kicad-check\`（kicad-cli 回写、SVG、ERC 临时工程）。

## 下一步

1. 向 FIT / 嘉兰 / Taitien / TE 要 Type-C 座、SSMP、A0145、GDH04S04 的封装或图纸。
2. 改选 PS_REF_CLK 振荡器电压版本。
3. 开画 05（MPSoC 电源 / 配置）、07（LPDDR4）页；先做 MPSoC 引脚 / bank 规划（schematic-readiness P0）。
4. 布局阶段给自建封装补 3D 模型并跑 DRC。
