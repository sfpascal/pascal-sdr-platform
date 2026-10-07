# 2026-10-07 扩展 B2B 引出 PS-GTR 高速口 + 铜柱防呆

**目标**：用户确认"孔位做成不对称来防呆，中间再加一颗铜柱"，并要求"扩展口引出高速口"；中途答复了"原理图设计还差什么确认点"。

## 决策与约束

- **高速口**：PS-GTR **Lane3**（TX3 B23/B24、RX3 A25/A26、REFCLK3 A21/A22）引到 **J1302**。GTH 224 全给 9009，不引出；PCIe 不可用（唯一 PCIe 控制器已给 NVMe ×2）。
- 在现有 PS8 配置上逐项 `validate_bd_design`（脚本 `D:\pascal-build\gtr3\`）：
  - ✅ SATA1 → Lane3；
  - ✅ DisplayPort 单 lane（`Single Higher`，DP Lane0 = GT Lane3；`Single Lower` 与 PCIe Lane1 冲突）；
  - ✅ SGMII（GEM3 → Lane3，RGMII 需改挂 GEM0–2 EMIO，只改固件）；
  - ✅ USB3_1（需 MIO64–75 ULPI + 外加 PHY，不推荐）。
- PS8 默认不使能 Lane3；参考钟由扩展板经 J1302 送入（主板 `9FGV0241` 已满）。TX 主板侧 0.1 µF，REFCLK 主板侧 0.01 µF。
- FX23L 在 12 mm 堆叠实测 100 Ω ± 10 Ω、支持 PCIe Gen4 16 Gbps；按目录 p8 推荐 G-SS-G 排布：J1302 1–7 = GND/TX/TX/GND/RX/RX/GND，31–34 = GND/REFCLK/REFCLK/GND。
- J1302 重新分配：GTR 6 + 高速区 GND 5 + bank 45 24 + bank 46 L1–L6 12 + VCCO 1 + GND 12 = 60。扩展 PL I/O 由 86 → **78**（仍在 60–80 目标内）。
- 引脚规划 v3：166 个 PL 端口，Vivado `report_drc` 0、`report_ssn` 132/132。
- **铜柱**：5 × M2，高 12 ± 0.127 mm（设计指南 §5-2）；四角 + 两座之间（靠两座连线，防下垂插不到位）；J1301 1 号脚侧角孔沿 x 内偏 3 mm 防呆；先插合、两板平行再拧铜柱。
- 确认点答复（未改文件）：`PS_POR_B` 监控器型号、触摸、调试串口座形式待用户定；`TPS25730D` 范围模式行为待我核手册。

- **触摸（同日后续）**：用户确认本版不加，设备由主机上位机软件控制。不留触摸 FPC 座与 I²C / INT / RST 引脚；已改 `handheld-terminal-min-system.md`（§0 不做清单、§7、§13 待决 #6）与 `unlocked-items-audit` §5 #5。

## 文件

- `hardware/pinout/gen_io_plan.py`、`pascal_pl_pins.xdc`、`pascal_pl_pins.csv`
- `docs/specs/connectors-fpc-b2b-fan-2026-10-07.md`（§2.1 J1302 表与排布、新增 §2.4 高速口、§2.3 铜柱、门禁）
- `docs/specs/pl-bank-plan-2026-10-07.md`、`ps-mio-plan-2026-10-07.md`（§5 Lane3）、`handheld-terminal-min-system.md`（§3.1 GTR3、§10 注）、`unlocked-items-audit-2026-10-07.md`（1b / 1c 改为已闭合）、`docs/specs/README.md`、`docs/CATALOG.md`

## 待办

1. 用户定：`PS_POR_B` 监控器、调试串口座（触摸已定不加）。
2. 核 `TPS25730D` 范围模式是否取最高功率 PDO。
3. 扩展板外形定后给铜柱与两座的绝对坐标；布局时 J1302 高速区放靠 MPSoC bank 505 一端，连接器下反焊盘仿真确定。
