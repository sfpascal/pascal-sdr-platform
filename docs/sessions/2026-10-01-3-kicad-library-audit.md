# 2026-10-01（3）：全部器件符号 / 封装就绪度检查

**目标**：用户要求「检查所有元件原理图及封装是否就绪」。

## 结论

- **未就绪。** 仓库 `hardware/kicad/lib/` 无任何符号库 / 封装库（只有 XAZU4EV 引脚 CSV）。
- 对照 KiCad 10 自带库（索引 22 860 符号 / 15 455 封装）与 `docs/datasheet/` 机械图：现成可用 14 种；封装现成缺符号 13 种；有近似件须改 10 种；符号 + 封装全自建 11 种（含 XAZU4EV、ADRV9009、MPM3860、TPS62916、TPS259474L）；料号未锁约 20 项。
- **自带默认封装与手册冲突 3 处**：`TPS65400`（RGZ0048B EP 4.1，自带 RGZ0048A EP 5.15）、`AD9545`（CP-48-13 EP 5.6，自带 LFCSP-48 EP 4.1）、`TPD2S300`（YFF 0.4 mm 球距，自带 DSBGA-9 为 0.5 mm）。
- D9WRW 球阵与 `BGA-200_10x14.5mm` 一致，但焊盘 0.27 mm 对 Micron Ø0.35 SMD；`MT25QU` TBGA24 栅格一致，焊盘 0.32 对 Ø0.40。须派生。
- `TPS82085` 是 SIL0008C（不是 D）；`AD9528` CP-72-6 的 EP 手册未给，须下 ADI 图纸。
- 11 份手册仓库里没有（SQJ479EP、BZB84-B16、V15P8HM3、JL-SSMP、A0145、VCC1、SK6812 1515、GDH04S04、FTSH-105、TUSB1044、CP-72-6）。

## 改动文件

- 新建 `docs/specs/kicad-library-readiness-2026-10-01.md`
- `docs/specs/schematic-readiness-2026-10-01.md` §2 KiCad 库条目加指向
- `docs/specs/README.md`、`docs/CATALOG.md` 加目录行

D: 构建树（不入库）：`D:\pascal-build\kicad-check\`（`idx.py`、`pkg.py`、`pages.py`、`render.py` 及输出）。

## 下一步

按新页 §6：项目库骨架 → 主芯片（XAZU4EV 符号脚本、SFVC784 / BC-196-13 / D9WRW 封装）→ 电源 → 时钟 → 接口；并补下 11 份缺失手册。
