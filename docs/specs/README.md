# specs

产品规格、接口定义、器件选型备忘。规格冻结后再往这里放版本化文档。

**全仓库文档目录（含 datasheet / sessions / SI / 技能）：** [`docs/CATALOG.md`](../CATALOG.md)。

| 文档 | 内容 |
|------|------|
| [xazu4ev-min-system-feasibility.md](xazu4ev-min-system-feasibility.md) | **冻结**：XAZU4EV + 4 GTH(2TX2RX) + 1×D9WRW + 10 层可行性分析 |
| [minimum-system-hardware-framework.md](minimum-system-hardware-framework.md) | 最小系统硬件设计框架（原理图分页、电源/时钟/JESD） |
| [current-bom-min-system-map.md](current-bom-min-system-map.md) | 库存 `current_bom.xlsx` 抽料：采用 / 实验室 / 禁用 / 外购 |
| [current_bom.xlsx](current_bom.xlsx) | 货架库存原表（非贴片 BOM） |
| [adrv9009-full-duplex-200mhz-mpsoc.md](adrv9009-full-duplex-200mhz-mpsoc.md) | 满配 200 MHz 双工的 MPSoC / GTH |
| [mpsoc-memory-selection-2026-09-16.md](mpsoc-memory-selection-2026-09-16.md) | XA 封装与内存 BOM |
| [xazu3eg-vs-xazu4ev-sfvc784.md](xazu3eg-vs-xazu4ev-sfvc784.md) | SFVC784 上 3EG/4EV 引脚差；LPDDR4 不能 ×64 |
| [te0820-xazu4ev-lpddr4-reference.md](te0820-xazu4ev-lpddr4-reference.md) | 以 TE0820-05-4DI81MA 为 XAZU4EV 数字岛参考，DDR4 换成 1×D9WRW |
| [design-review-2026-09-22.md](design-review-2026-09-22.md) | **整体设计评审 + 当日处置**：A 级矛盾（PD 峰值/12 V 档/雷电口 15 W/NOR 容量）、B 级风险、C 级缺口与决策顺序 |
| [power-architecture-2026-09-22.md](power-architecture-2026-09-22.md) | **电源架构定案稿**：PD 9–15 V 智能协商、双 Type-C 对称供电、保护前端（SQJ479EP/BZB84-B16/V15P8HM3）、两级三域分区供电、ADS7953-Q1 全轨监测、NOR×2 与传感器 |
| [stackup-impedance-10l-2026-09-22.md](stackup-impedance-10l-2026-09-22.md) | **叠层与阻抗实算**：嘉立创计算器算出的 16 套 10 层结构、逐层介质、39/76/100/50 Ω 线宽与选型权衡 |
| [qspi-nor-selection-2026-09-23.md](qspi-nor-selection-2026-09-23.md) | **QSPI NOR 定案**：`RW299`（`MT25QU512ABB8E12-0AUT`）×2 = 128 MB；FBGA 丝印码对照、1.0 mm 球距不吃 HDI、库存与采购路径 |
| [sensor-selection-2026-09-23.md](sensor-selection-2026-09-23.md) | **传感器定案**：温湿度 `SHT40-AD1F-R2`、板级温感 `TMP1075DSGR` ×3；否决 TMP12x/TMP117 的理由、AD9545 地址冲突、I²C 地址表 |
| [imu-selection-2026-09-23.md](imu-selection-2026-09-23.md) | **IMU 定案**：`ISM330DHCXTR` 6 轴 + `LIS2MDLTR` 9 轴扩展（DNP）；单片 9 轴全部否决（ICM-20948 已 EOL）；SPI 进 PL 的带宽理由 |
| [bom-audit-2026-09-23.md](bom-audit-2026-09-23.md) | **BOM 审计**：22 项已锁 MPN、BOM 映射表与定案冲突 7 处、10 个真缺口（含 5V_RF/5V_CLK 两颗 buck 与 122.88 VCXO）、文档矛盾与器件级风险、处置顺序 |
| [schematic-readiness-2026-09-24.md](schematic-readiness-2026-09-24.md) | **原理图开工就绪度**：器件分档、分页能否开画、**结论 BLOCKED**、最短闭合顺序 |
| [si-free-tools-2026-09-24.md](si-free-tools-2026-09-24.md) | **免费 SI 工具对照**：PipBERT 眼图、QucsStudio/Qucs-S、FEMM DC-IR、Saturn、Sonnet Lite；对本板能做/不能做 |
| [si-free-tools-2026-09-24.md](si-free-tools-2026-09-24.md) | **免费 SI 工具对照**：PipBERT 眼图、QucsStudio/Qucs-S、FEMM DC-IR、Saturn、Sonnet Lite；对本板能做/不能做 |
| [adrv9009-silk-verify.md](adrv9009-silk-verify.md) | **ADRV9009 库存丝印**：✅ 已确认为 `ADRV9009BBCZ`（2026-09-24） |
| [jlcpcb-fab-reply-2026-09-23.md](jlcpcb-fab-reply-2026-09-23.md) | **嘉立创答复分析**：一阶 10 片实报 ¥2857、二阶 +¥671；HDI 叠层须改 `JLCH101611Y1-2116` 并重算内层线宽；埋孔 0.15 mm 才够内层扇出；JESD 拉到 ≥3.5 mil；39 Ω 接受 ±5 Ω；**叠孔可做、内层线到孔边 6.7 mil 已确认**；含叠孔剖面图 |
| [jlcpcb-fab-inquiry-2026-09-22.md](jlcpcb-fab-inquiry-2026-09-22.md) | **向板厂询问的话术 v2**（可直接复制）：6 条确认项 + 每种回答的处置预案；附 v1 完整回填版 |
| [lpddr4-routing-rules-ug583.md](lpddr4-routing-rules-ug583.md) | UG583 v1.29 的 LPDDR4 走线规则摘录 + 本板冲突清单 + netclass 草案 |
| [adrv9009-w-pcbz-sample-circuit-analysis.md](adrv9009-w-pcbz-sample-circuit-analysis.md) | ADI ADRV9009-W/PCBZ 样板电路分析：电源树、去耦、时钟、JESD、RF 前端与取舍表 |
| [mpsoc-open-hardware-references.md](mpsoc-open-hardware-references.md) | ZU+ MPSoC 开源/公开 PCB 设计索引与许可边界 |
| [adrv9009-zu11eg-jesd-reference.md](adrv9009-zu11eg-jesd-reference.md) | ADRV9009-ZU11EG：GTH/JESD/SYSREF 电路对照（不要抄 FFVF1517 球位） |
| [adrv9009-clock-chip-selection.md](adrv9009-clock-chip-selection.md) | 板级时钟：AD9528 vs HMC7044 |
| [ad9528-vs-ad9250.md](ad9528-vs-ad9250.md) | AD9528 与 AD9250 不是同类器件 |
| [pcb-design-skills-comparison.md](pcb-design-skills-comparison.md) | MakerSkillTree vs Keitark PCBA skills：本仓库采用方式 |
| [jlcpcb-hdi-prototype-process.md](jlcpcb-hdi-prototype-process.md) | 嘉立创 10 层一阶 HDI 打样 DFM（源：`docs/manuals/嘉立创PCB工艺信息.txt`） |
| [handheld-terminal-min-system.md](handheld-terminal-min-system.md) | **草案**：手持终端定位、11 项新接口、资源预算、硬件验证点、未决决策 |
