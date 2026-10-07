# 2026-10-07 M.2 螺柱焊盘、螺柱孔位与 SSD 型号

**目标**：按用户指示先预留 2.48 mm M2 SMT 螺柱焊盘；下载 M.2 规范评估螺柱孔位置；锁定 SSD 为金士顿 2230 PCIe 4.0。

## 决策与约束

- **螺柱孔位置 (0, +28.25)**（相对 TE 座封装原点）：M.2 规范 Rev 1.0 Fig 51 的 MODULE SEATING PLANE 在定位孔连线往奇数排 1.75（y = −1.75），Fig 18 的 LENGTH 量到螺丝半圆缺口中心，2230 → −1.75 + 30 = 28.25；与 Foxconn DIM.P、社区实板经验一致。Fig 51 的 "FRONT" 也再次确认模组朝偶数排 +y。
- 规范 Table 14：H4.2 座螺柱 L = 2.45 ± 0.03（+锡膏 ≈ 2.50），与 TE 2.48 REF 一致；§2.5 要求螺柱接地、作散热通路。
- **螺柱焊盘按 Würth `9774025243R` 预留**（M2，L 2.5 ± 0.1，嘉立创 C22431115 有货，KiCad 官方封装 + STEP，已对手册核焊盘）。规范推荐的 Ø4.2 金属化孔 / Ø6.5 焊环没找到对应现货料，两者焊盘不兼容，换料须改封装。高度偏差 ≤ 约 0.17 mm，首板实测后锁。
- **SSD：Kingston NV3 2230 `SNV3SM3/500G|1T0|2T0`**：单面，22 × 30 × 2.3，PCIe 4.0 ×4（本板 Gen2 ×2 降速）；工作温度 0–70 °C（消费级），整机温度规格待核。
- M.2 座封装 F.Fab 增加 2230 模组外框与螺柱中心标记；测试板渲染（座子 + Würth 螺柱 @ 28.25）位置正确。
- 规范只拿到公开转载的 Rev 1.0（2013）；现行 Rev 4.0 / 5.x 为 PCI-SIG 会员文档，机械尺寸（2230 长度、焊盘、螺柱表）在 Rev 1.0 已定且未变 `[假设，未对 Rev 5.x 原文]`。

## 文件

- 新增：`docs/datasheet/M.2-spec/pcie-m2-spec-r1.0-2013.pdf`、`docs/datasheet/9774025243R/wurth-9774025243R.pdf`、`docs/datasheet/SNV3SM3/kingston-SNV3S_en.pdf`（LFS）、本记录
- 修改：`hardware/kicad/lib/tools/gen_pascal_lib.py`、`hardware/kicad/lib/pascal.pretty/TE_M.2_1-2199230-x_M-Key_Socket_H4.2mm.kicad_mod`、`docs/specs/m2-socket-2026-10-07.md`（§4.1 / §4.2 / §5 / Gate）、`docs/specs/unlocked-items-audit-2026-10-07.md`、`docs/specs/handheld-terminal-min-system.md` §8.3、`docs/CATALOG.md`

## 待办

- 首板实测螺柱高度与模组水平度，再锁螺柱
- 整机工作温度若超 0–70 °C，需评估工业级 2230 盘
- 其余未锁项：上电时序 + `PS_POR_B` 监控、电感、0402 料号、`VCC_PSPLL` LDO
