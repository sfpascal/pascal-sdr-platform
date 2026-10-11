# 2026-10-11 PCB 绘制手册

标题：整理 PCB skill 与约束。目标：画铜前只读一份现行清单。

## 决定

- 新规格 `docs/specs/pcb-layout-handbook-2026-10-11.md` 是画 PCB 的入口。skill 仍管流程；数字冲突以手册为准。
- 优先级：手册与 `pascal-sdr-pcb` → 手册 / UG583 / 板厂 → `pcb-layout-review` → 一博已校验规则。创客树和一博原文不当门禁。
- 手册写入的现行值：板 82 × 96、`JLCH101611Y1-2116`、八个阻抗 netclass、LPDDR4 在 L5/L8、JESD 在 L3、风扇口袋 y 43.37–73.37、铺铜最小线宽仍是 0.25 mm（填铜前要改）。

## 改动

- 新文档，并登记 `docs/specs/README.md`、`docs/CATALOG.md`。
- `pascal-sdr-pcb` 的板框格子从过时的 86 × 93 改成 82 × 96，阅读列表加上手册。
- `pcb-layout-review`、`yibo-pcb-design-guide` 各加一句：本板数字看手册。
- 板框表里 `J1201` 的旋转从 90° 改成板上的 0°。坐标没动。

原理图未改，电源树与时钟树已查无需改。位号和坐标未改，位号对照图未重出。

## 未决

- 手册不替代板厂回签（Dk、coupon）和连接器正式图。
- 铺铜参数和扇出仍按手册 §11 的顺序，这次没有开始画铜。
