# specs

产品规格、接口定义、器件选型备忘。规格冻结后再往这里放版本化文档。

**全仓库文档目录（含 datasheet / sessions / SI / 技能）：** [`docs/CATALOG.md`](../CATALOG.md)。

| 文档 | 内容 |
|------|------|
| [xazu4ev-min-system-feasibility.md](xazu4ev-min-system-feasibility.md) | **冻结；10-10 勘误：GTH 收发各 4 lane**：XAZU4EV + 4 GTH + 1×D9WRW + 10 层可行性分析 |
| [minimum-system-hardware-framework.md](minimum-system-hardware-framework.md) | 最小系统硬件设计框架（原理图分页、电源/时钟/JESD）；**部分被取代**（分页、电源链、连接器以 `schematic-hierarchy-2026-10-09` 与原理图脚本为准） |
| [current-bom-min-system-map.md](current-bom-min-system-map.md) | 库存 `current_bom.xlsx` 抽料：采用 / 实验室 / 禁用 / 外购 |
| [current_bom.xlsx](current_bom.xlsx) | 货架库存原表（非贴片 BOM） |
| [adrv9009-full-duplex-200mhz-mpsoc.md](adrv9009-full-duplex-200mhz-mpsoc.md) | 满配 200 MHz 双工的 MPSoC / GTH |
| [mpsoc-memory-selection-2026-09-16.md](mpsoc-memory-selection-2026-09-16.md) | XA 封装与内存 BOM |
| [xazu3eg-vs-xazu4ev-sfvc784.md](xazu3eg-vs-xazu4ev-sfvc784.md) | SFVC784 上 3EG/4EV 引脚差；LPDDR4 不能 ×64 |
| [te0820-xazu4ev-lpddr4-reference.md](te0820-xazu4ev-lpddr4-reference.md) | 以 TE0820-05-4DI81MA 为 XAZU4EV 数字岛参考，DDR4 换成 1×D9WRW |
| [design-review-2026-09-22.md](design-review-2026-09-22.md) | **整体设计评审 + 当日处置**：A 级矛盾（PD 峰值/12 V 档/雷电口 15 W/NOR 容量）、B 级风险、C 级缺口与决策顺序 |
| [schematic-hierarchy-2026-10-09.md](schematic-hierarchy-2026-10-09.md) | **原理图层次与模块接口约定（现行）**：总图 → 6 个模块（M1–M6）→ 18 张页图（01 / 01b / 01c / 02 / 02b / 03 / 04 / 05 / 05b / 06–14，合计 25 个 `.kicad_sch`）；跨页总线表、命名规则、生成 / 自检工具；`RF_EN` 定为 W12（HD 44，原 `pwr_status0`） |
| [board-outline-floorplan-2026-10-10.md](board-outline-floorplan-2026-10-10.md) | **板框（现行）**：10-11 缩板 **82 × 96 mm**（~~100 × 98~~、~~86 × 93~~，−19.7 %）；中尺寸 IC / 电感也可下背面；FX23L ×2、M.2（横放）、TF、F9P 在背面，阻容优先背面；安装孔 / 7+1 GPPO / Type-C / 键 / FPC / FX23L / XAZU / 9009 / M.2 / F9P / TF 坐标；HDI 板级规则与 DRC 例外；DRC 0 错误 |
| [pcb-layout-handbook-2026-10-11.md](pcb-layout-handbook-2026-10-11.md) | **画 PCB 入口**：skill 优先级、冻结板框与坐标、叠层 / netclass / 走线 / 铺铜、一博 overlay 取舍、布线前还没做的 |
| [pcb-start-readiness-2026-10-12.md](pcb-start-readiness-2026-10-12.md) | **PCB 开工准入（现行）**：A 机械/功能细排、B BGA 电源地扇出 `CONDITIONAL GO`；C 普通低速与 D LPDDR4/JESD/RF/电源关键布线 `NO-GO`；F27 已修，F30 待综合报告，F28/F29 实测模型判定失败 |
| [pcb-remediation-plan-2026-10-12.md](pcb-remediation-plan-2026-10-12.md) | **整改执行方案（现行）**：覆盖 F27–F30、电气门禁、VCXO/去耦/ULPI/体电容归位、BGA 扇出、netclass、机械/叠层、ERC/DRC 和采购验收 |
| [rf-frontend-simulation-2026-10-12.md](rf-frontend-simulation-2026-10-12.md) | **F28/F29 仿真**：旧 43 nH 失败；`TCCH-80+` + `TCM1-83X+` + Murata 100 pF 复数组件模型 PASS，PCB/GPPO 与成板门禁未关 |
| [rf-component-reassessment-2026-10-14.md](rf-component-reassessment-2026-10-14.md) | **全部 RF 组件复核（现行）**：TX/GNSS 冻结 `TCCH-80+`，自动切换否决；ORX 六路首板全装；GU1604 排布与锁料已同步 |
| [interface-margin-simulation-2026-10-12.md](interface-margin-simulation-2026-10-12.md) | **F05/F06 静态仿真**：RM67162 共轨 DC 裕量通过、不加转换器，XDC 已写 DRIVE 12；SYNCIN 有内部 100 Ω且预加重已关，典型通过但独立最坏低脚仍 −52 mV |
| [simulation-results-archive-2026-10-12.md](simulation-results-archive-2026-10-12.md) | **仿真结果回溯总表**：F28/F29/F05/F06 输入、复现命令、数值、门禁、原始产物路径与未做项一览 |
| [schematic-readiness-2026-10-09.md](schematic-readiness-2026-10-09.md) | **原理图开画历史记录**：01–14 页已画完；现行电气结论以 [schematic-audit-2026-10-12.md](schematic-audit-2026-10-12.md) 为准（F28/F29 仍阻断射频冻结）；板框 82 × 96 |
| [schematic-audit-2026-10-12.md](schematic-audit-2026-10-12.md) | **原理图电气审计明细（现行）**：7 类 46 项；F27 已修，F30 端接在 XDC；F28/F29 仍使射频冻结 `BLOCKED` |
| [schematic-readiness-2026-10-08.md](schematic-readiness-2026-10-08.md) | ~~现行~~ **10-09 结论被取代**（缺陷闭合记录仍有效）：逐项回手册核对；3 个跨电压域缺陷（`AD9528` SPI 3.3 V 直连 HP 1.8 V、PPS 3.3 V 进 `AD9545` REF、铷钟幅度超范围）+ 5 个定义缺口（`ADS7953` 基准 / 通道表、时钟 OUTn 分配、lane 数文档冲突、反馈电阻、屏 QSPI 脚位）。**10-08 第二轮**：D2、D3 闭合（铷钟改差分 + `ADT1-1+` 巴伦），`ADS7953` 基准锁 `REF3425IDBVR`；只剩 D1 挡 09 页，其余可开画 |
| [io-interface-audit-2026-10-08.md](io-interface-audit-2026-10-08.md) | **全芯片接口审计（10-08）**：逐信号核对电平 / 绝对最大 / 上下拉域 / 断电倒灌 / strap。3 项整机上不了电（`STM6601` 订货码错——10-08 已改 `CM2D`；ENSW3 PG 线与死锁；eFuse PGTH 未接）+ 14 项接法缺陷（TF 卡 BootROM 无电、M.2 卡侧缺 REFCLK、F9P `VCC_RF` 超 50 mA、`MCU_INT` / `ADS7953` / VCXO 倒灌等），改法已回写；约 30 项未用脚默认处理 |
| [schematic-readiness-2026-10-01.md](schematic-readiness-2026-10-01.md) | ~~现行~~ **10-08 被取代**：P0 = MPSoC 引脚 / bank 规划、上电时序（核电 OTP 问题已闭合）；小器件与连接器缺口；15 页分页与每页就绪度 |
| [kicad-library-readiness-2026-10-01.md](kicad-library-readiness-2026-10-01.md) | **符号 / 封装就绪度**：全部上板器件对照 KiCad 10 自带库与手册机械图，A–E 五档；三处自带默认封装与手册冲突；D9WRW / MT25QU 焊盘须改；建库顺序。**§8 建库结果**：`hardware/kicad/lib/` 项目库 25 符号 / 16 封装（脚本从手册数据生成；ADRV9009 / A0145 焊盘取自 ADI 评估板 Gerber）、校验结果、未决项（Type-C 座、SSMP） |
| [mpsoc-core-power-2026-10-01.md](mpsoc-core-power-2026-10-01.md) | **MPSoC 核电改定**：`LP87524-Q1` 各 OTP 变体无 0.85 V 默认 → 撤；照 TE0820 改 `MPM3860GQW-Z`（VCCINT）+ `TPS82085` ×3（PSINTFP / PSINTLP / VCCINT_IO+BRAM），分压值、预算影响、时序接口 |
| [amoled-power-sgm3833-2026-09-25.md](amoled-power-sgm3833-2026-09-25.md) | **AMOLED 电源**：`SGM3833` 参考电路（QT18 p.10）与本板改法；B 版（NRND 锁货）；屏 FPC 无 MIPI → 改 QSPI、33P 直连 |
| [power-budget-2026-09-25.md](power-budget-2026-09-25.md) | **各轨最坏电流预算**：手册值逐轨汇总（9009 Table 2、AD9528/AD9545、DS925、LPDDR4 IDD、F9P、屏）→ `TPS65400` 四路占用、核电（10-01 改 `MPM3860` + `TPS82085`）、`NCV59748` ×6（10-08 换 `NCV59744`）与 2.1/3.6 V 预轨、M.2 独立 3.3 V、PD 三档功率 |
| [design-review-2026-09-25.md](design-review-2026-09-25.md) | **第二轮复盘**：冻结基线表漂移（技能/闸门/固件 README 已改）、主文档旧值速查表、电气边界 C1–C8、原理图前 10 步 |
| [power-architecture-2026-09-22.md](power-architecture-2026-09-22.md) | **电源架构定案稿**：PD 9–15 V 智能协商、双 Type-C 对称供电、保护前端（10-08 起：TPS25730D 内置通路 + Nano-Fit LTC4368-2/LM74700）、两级三域分区供电、ADS7953-Q1 全轨监测、NOR×2 与传感器 |
| [stackup-impedance-10l-2026-09-22.md](stackup-impedance-10l-2026-09-22.md) | **叠层与阻抗实算**：嘉立创计算器算出的 16 套 10 层结构、逐层介质、39/76/100/50 Ω 线宽与选型权衡 |
| [qspi-nor-selection-2026-09-23.md](qspi-nor-selection-2026-09-23.md) | **QSPI NOR 定案**：`RW320`（`MT25QU01GBBB8E12-0AUT`）×2 = 256 MB（用户有料）；同焊盘替代原 `RW299` |
| [sensor-selection-2026-09-23.md](sensor-selection-2026-09-23.md) | **传感器定案**：温湿度 `SHT40-AD1F-R2`、板级温感 `TMP1075DSGR` ×3；否决 TMP12x/TMP117 的理由、AD9545 地址冲突、I²C 地址表 |
| [imu-selection-2026-09-23.md](imu-selection-2026-09-23.md) | **IMU 定案**：`ISM330DHCXTR` 6 轴 + `LIS2MDLTR` 9 轴扩展（DNP）；单片 9 轴全部否决（ICM-20948 已 EOL）；SPI 进 PL 的带宽理由 |
| [bom-audit-2026-09-23.md](bom-audit-2026-09-23.md) | **BOM 审计**：22 项已锁 MPN、BOM 映射表与定案冲突 7 处、10 个真缺口（含 5V_RF/5V_CLK 两颗 buck 与 122.88 VCXO）、文档矛盾与器件级风险、处置顺序 |
| [schematic-readiness-2026-09-24.md](schematic-readiness-2026-09-24.md) | **原理图开工就绪度**：器件分档、分页能否开画、**结论 BLOCKED**、最短闭合顺序 |
| [si-free-tools-2026-09-24.md](si-free-tools-2026-09-24.md) | **免费 SI 工具对照**：PipBERT 眼图、QucsStudio/Qucs-S、FEMM DC-IR、Saturn、Sonnet Lite；对本板能做/不能做 |
| [rf-clk-buck-vcxo-2026-09-24.md](rf-clk-buck-vcxo-2026-09-24.md) | **射频 / 时钟预轨 + 1P3_RF / VCXO**：现行 `TPS62913` ×3（`2V1_PRE` / `3V6_PRE` / `3V3_SSD`）+ `TPS62916-Q1`；文中 5V_RF / 5V_CLK 两轨已废弃；VCXO 10-06 改 Crystek `CVHD-950X-122.880`（原 A0145 + MABA、VTEM 均取消） |
| [vcxo-taitien-vtem-2026-10-06.md](vcxo-taitien-vtem-2026-10-06.md) | **VCXO 替代评估**：`VTEMALJANF-122.880000` 有条件满足（倍频型，相噪差 A0145 约 18 dB @1 kHz，只作功能备份）；`VTEMDLJANF` 第 5 位 `D` 查不到 → BLOCKED；~~10-06 上午改锁 `VTEMALJANF`~~，**当日下午作废**，改 `CVHD-950X-122.880` |
| [vcxo-crystek-cdi-2026-10-06.md](vcxo-crystek-cdi-2026-10-06.md) | **122.88 MHz VCXO 选型（CDI 页面 + Crystek）**：CDI 页面无 Crystek；推荐首选 Crystek `CVHD-950X-122.880`（AD9528 手册基准件，相噪优于 A0145，Digi-Key 有现货，CMOS 接法不变，9×14 高 5.3 mm）；备选 Taitien `VLEUWLJTNF-122.880000`（牵引余量待确认）、`CVPD-922X-122.880`（LVPECL）；**10-06 用户改锁 `CVHD-950X-122.880`，库已改** |
| [boot-mode-bank503-2026-10-06.md](boot-mode-bank503-2026-10-06.md) | **启动模式与 bank 503**：~~拨码 `CVS-04TB`~~ **10-08 改由监管 MCU 控制 `PS_MODE`**（默认电阻 QSPI32）；JTAG / QSPI32 双片支持，SD 须 SD1-LS + SD 3.0 电平转换器（MIO +6），USB0 DFU 附加；并行 NOR 不支持；**bank 503 = 1.8 V**（同 TE0820） |
| [ps-mio-plan-2026-10-07.md](ps-mio-plan-2026-10-07.md) | **PS 侧引脚规划**：MIO 逐脚（外设组照 ZCU102 / ZCU106；SD1 39–51 已锁；用户键 13、`PSHOLD` 22、`PB_INT_N` 23、`PERST#` 31、USB PHY 复位 38），bank 503 复位键 / 拨码，GTR lane；MIO 约 52/78。**10-07 Vivado PS8 validate 通过**（SD 3.0 槽型、LPDDR4-2133、MIO43 下拉改 4.7 kΩ），脚本见 [`firmware/hdl/ps8/`](../../firmware/hdl/ps8/README.md) |
| [ddr-tf-headroom-2026-10-07.md](ddr-tf-headroom-2026-10-07.md) | **LPDDR4 速率与 TF 扩展性**：DS925 限 SFVC784 单 rank 2400 Mb/s（颗粒 3733 用不满），PCB 按 2400、首板 2133；TF = SDR104（保底 SDR50）够启动 / 系统 / 窄带录制，UHS-II / microSD Express / eMMC 启动均不可行或不采用 |
| [m2-socket-2026-10-07.md](m2-socket-2026-10-07.md) | **M.2 座锁定**：主选 TE `1-2199230-5`（C590854，M 键 4.2 mm，模组底面 2.48 mm），二供 Foxconn `AS0BC21-S40BM-7H`；支持双面 SSD；共用封装、螺柱 2.48 mm、模组下禁布、总高 4.8 mm、3.3 V 9 脚载流 |
| [passive-cap-policy-2026-10-07.md](passive-cap-policy-2026-10-07.md) | **阻容 / 电容规则**：最小 0402、主电源 1210 MLCC 并联不用电解、核心电源用库存聚合物钽（分配表 + `TPS82085` ≤ 150 µF 约束）；全板未选型 / 未锁定器件复核 |
| [pl-build-power-2026-10-07.md](pl-build-power-2026-10-07.md) | **PL 验证工程 + 功耗复核**：PS8 + 164 个 PL IO + GEM3 RGMII（PL1 375 MHz）+ GTH ×4 @ 9.8304 G 布线通过（DRC 0、WNS +0.52 ns）；Vivado `report_power` 片上 4.15 / 4.78 W，PSINTFP + DDR 1.97 A → `TPS82085` #5 锁定；VCU 0.30 A、MGTAVTT 0.45 A、PSPLL 0.10 A 上调 |
| [pl-bank-plan-2026-10-07.md](pl-bank-plan-2026-10-07.md) | **PL bank 电压与引脚规划**：HD 43–46 = 3.3 V（已锁）、HP 64–66 = 1.8 V；bank 65 放 9009/AD9528（照 ADI zcu102）、64 放屏 QSPI/IMU/AD9545、66（含 RGMII）→ J1301、45 + 46 + PS-GTR Lane3 → J1302（10-07 改 2 × FX23L 60 芯，共 78 根 + 1 高速 lane）、44 放风扇/GNSS 状态/ADS7953/PG；`VCCO_HD` 负载开关与配置期安全态 |
| [unlocked-items-audit-2026-10-07.md](unlocked-items-audit-2026-10-07.md) | **全板未锁定项总表**：P0 设计输入（Vivado 引脚规划 / 上电时序 + POR 监控器 / XPE）、约 20 项无料号小器件、M.2 / 33P / DF40（后改 FX23L）连接器、订货待确认、8 项用户决策、建议闭合顺序。**10-07 第二轮**：小器件 / 连接器 / 时序闭合；`PS_POR_B` 监控器 10-08 已锁 `TPS3808G01DBVR` |
| [small-parts-lock-2026-10-07.md](small-parts-lock-2026-10-07.md) | **小器件全部锁定**：01 页改用 `TPS259474L` OVLO / UVLO / ILM（取消比较器与分流放大器）；三颗 LDO；全部电感（`TPS65400` 400 kHz、2V1 预轨 1 MHz）；电平转换 / 缓冲 / MOSFET；晶体与 USB3320 有源晶振；OCXO 衰减与铷钟输入；9009 七子域铁氧体；GNSS 馈电与备份电芯；ESD |
| [pcb-readiness-audit-2026-10-08.md](pcb-readiness-audit-2026-10-08.md) | **PCB 布线就绪度审计**（"原理图全空"一项 **10-09 后已过时**：18 张页图已由脚本生成，见 `schematic-readiness-2026-10-09`）：结论 BLOCKED（当时原理图全空、无 PCB 文件、壳体射频口 / 板框未定）；分层状态、符号缺口、`sdr-gates` 逐项、建议顺序 |
| [footprint-audit-2026-10-08.md](footprint-audit-2026-10-08.md) | **封装 / 焊盘全量审计**：82 个器件逐项对照外形 / 推荐焊盘 / 钢网页；`TPS82085`、`TPD4E02B04`、DRV0006A 等 FAIL 与全部有手册焊盘的 MINOR 已改为 `pascal:` 封装并同步 sourcing-lock；保留项与未闭合项 |
| [supervisor-mcu-2026-10-08.md](supervisor-mcu-2026-10-08.md) | **监管 MCU**（10-08 已锁；`PS_POR_B` 监控器 `TPS3808G01DBVR`）：`STM32G071EBY6TR` WLCSP-25 2.3×2.5 mm，1.8 V 常电（`TPS70918DBVR`）；引脚表；PD 预判、`EN_SYS`、`PS_POR_B` 线与、`PS_MODE` 救砖、风扇；TC2030 编程。**10-09**：§3.1 红 / 绿双色状态灯 `APHB1608CGKSURKC`（1.6 × 0.8 mm，PA0 / PA2，风扇 ON 改 `SYS_PG`）+ PA14 启动后复用 `USART2_TX` |
| [external-mcu-eval-2026-10-08.md](external-mcu-eval-2026-10-08.md) | **外部 MCU 评估**（10-08 改为加 MCU 做监管者）：原建议不加；时序维持 EN/PG 链；`PS_POR_B` 用单路监控器测 1.1 V；PD 判档由 FSBL 读 I²C 合约，SSD / OCXO 改 GPIO 门控（防 18 W 充电器重启循环） |
| [tps25730-strap-eval-2026-10-07.md](tps25730-strap-eval-2026-10-07.md) | **PD strap 评估**：`TPS25730D` 9–15 V 范围取共同最高功率合约，MPN 不换；ADCIN 1/5/3/1 分压值；VIN + `CAP_MIS` 定档；`TPS25730A` 兼容（27 脚接 GND） |
| [connectors-fpc-b2b-fan-2026-10-07.md](connectors-fpc-b2b-fan-2026-10-07.md) | **连接器**：屏 33P 立式顶插 JST `33FXZT-SM1-GAN-TF`（10-11；原 Hirose `FH26W` 卧式作废，焊盘按目录参考图，待客户 2D 复核）；扩展 B2B 由 DF40 改 Hirose FX23L 浮动 0.5 mm（`FX23L-60S-0.5SV` / `-60P-0.5SV12` ×2，板宽边左右各一：120 信号 + 8 × 3 A 电源触点，12 mm 堆叠，引脚分配，`pascal` 封装）；风扇 4 个 Ø1 mm 测试点 |
| [power-sequence-2026-10-07.md](power-sequence-2026-10-07.md) | **上电 / 掉电时序**：硬件 EN / PG 链满足 DS925 LPD → FPD、PL、GTH 与 LPDDR4、ADRV9009 顺序；`TPS65400` 不用 PMBus；PG 上拉统一 `PG_PU` 3.0 V（`MPM3860` PG ≤ 4 V、ENSW ≤ VDDD）；`PS_POR_B` 监控器已锁 `TPS3808G01DBVR`（10-08） |
| [power-tree-and-sequence-2026-10-08.html](power-tree-and-sequence-2026-10-08.html) | **电源路径与上电时序总图（现行，HTML）**：电源树、电源芯片详表、精度对照、上电时序、EN / PG 硬连线链、掉电、PD 档位与可用功能、待首板实测项；10-10 按最新手册与 10-09 审计后原理图更新 |
| [clock-tree-2026-10-10.html](clock-tree-2026-10-10.html) | **时钟信号树（现行，HTML）**：4 个时钟域、AD9528 / AD9545 / VCXO / OCXO 树、JESD204B 频率规划（DEV_CLK 245.76 MHz、GTH 收发各 4 lane）、信号详表、波形、精度链、起钟顺序、布局约束、待定项 |
| [mpsoc-decoupling-2026-10-10.md](mpsoc-decoupling-2026-10-10.md) | **MPSoC 去耦核实（10-10）**：按 AR39033 / UG583 满载表逐轨对照原理图网表，全部满足（补 PS_MGTRAVTT 4.7 µF）；`TPS82085` 输出电容超 150 µF 的启动核算；布局距离约束；PDM 复算待完整 HDL + `.kicad_pcb` |
| [mpsoc-pdn-layout-2026-10-10.md](mpsoc-pdn-layout-2026-10-10.md) | **MPSoC 电源分配布局（10-10，已落 PCB）**：U0501 0° → 270°（GTH 朝 9009、DDR 朝 LPDDR4）；L2/L4/L7/L9 地、L6 电源分割（VCCINT、1.1V）；47 颗 0402 逐球放在 BGA 背面；VCCINT 压降预算，远端采样已做（`VCCINT_SNS`，R0517 / R0354）；稳压器挪近建议 |
| [ncv59744-eval-2026-10-08.md](ncv59744-eval-2026-10-08.md) | **已定**：库存 `NCV59744`（QFN20 5×5）替换 `NCV59748` ×6；顺带修正 3.3 V 三路 VBIAS 改接 5V_DIG；符号 / 封装 / 锁料已同步 |
| [surge-protection-review-2026-10-08.md](surge-protection-review-2026-10-08.md) | **PASS（方案级）**：Type-C / Nano-Fit 入口到 SYS 的过压、热插振铃、反冲、反接与出壳接口 ESD 审查；Nano-Fit 支路后续改 `LTC4368-2` + `LM74700` 方案；待按网表复查 |
| [vin-protection-stock-eval-2026-10-08.md](vin-protection-stock-eval-2026-10-08.md) | **已定 A**：库存 `LTC4368-2` + `LM74700` + `SQJQ900E` + `WSL2726` 只用于 Nano-Fit 实验室口（替换 `V15P8HM3`，耐压上限 24 V）；`SH8K26GZ0TB` 因 V<sub>GSS</sub> ±12 V 不可用 |
| [sd-levelshift-gbe-2026-10-06.md](sd-levelshift-gbe-2026-10-06.md) | **TF 卡电平转换 + 扩展板网口路径**：推荐 Nexperia `NXS0506GU`（自动方向、SDR104、内置 ESD/上拉/串阻），VCCB 选择器推荐 `TPS2116DRLR`（PR1 = MIO39 sel）、卡 VDD 开关推荐 `TPS22918DBVR`（ON = MIO43 bus_pow）；SD1-LS 后 MIO ~77/78，网口改 EMIO + PL GMII-to-RGMII（回收 14 根）；**10-06 用户确认锁 `NXS0506GU` + G2** |
| [mpsoc-te0820-tps82085-2026-09-24.md](mpsoc-te0820-tps82085-2026-09-24.md) | **MPSoC 点负载**：对 TE0820，`TPS82085SILR` ×5（VCU / MGTAVCC / MGTAVTT / PS GTR）；~~核电仍 `LP87524`~~ 10-01 起核电 `MPM3860` + `TPS82085` 共 ×7 |
| [usb-ulpi-ss-protect-2026-09-24.md](usb-ulpi-ss-protect-2026-09-24.md) | **USB**：`USB3320C` 评估 ULPI；C1 SS = `HD3SS3212` + `TPD4E02B04`（不与 PD 抢 CC） |
| [rtc-rv3028-2026-09-24.md](rtc-rv3028-2026-09-24.md) | **RTC**：`RV-3028-C7` + `ML414H IV01E`；VDD 须 3.0–3.1 V，禁止 3.3 V 直灌涓流 |
| [pwr-stm6601-tps25947-2026-09-24.md](pwr-stm6601-tps25947-2026-09-24.md) | **开关机**：`STM6601CM2D` + `TPS259474L` + 常电 `TPS70933DBVR` |
| [gtr-refclk-9fgv0241-2026-09-24.md](gtr-refclk-9fgv0241-2026-09-24.md) | **GTR 钟**：USB3+PCIe 共 100 MHz，`9FGV0241AKILFT` |
| [tps65400-mpsoc-feasibility-2026-09-24.md](tps65400-mpsoc-feasibility-2026-09-24.md) | **`TPS65400Q`**：可作数字第一级，不能单独喂核电 |
| [rf-balun-tcm1-83x-2026-09-24.md](rf-balun-tcm1-83x-2026-09-24.md) | **巴伦**：全频谱 `TCM1-83X+`（TX/RX/ORx 同焊盘） |
| [port-tvs-2026-09-24.md](port-tvs-2026-09-24.md) | **口级 TVS**：`TVS2200` + `TPD2S300` + `TPD2E2U06`（C1/C2） |
| [typec-foxconn-ut12113-2026-09-24.md](typec-foxconn-ut12113-2026-09-24.md) | **Type-C 座**：FIT `UT12113-1240H-7H` ×2（客户图；不是 `1250C`） |
| [ocxo-rom1490x-2026-09-24.md](ocxo-rom1490x-2026-09-24.md) | **OCXO**：`ROM1490X` @ 38.88 MHz / 3.3 V CMOS / 6.5 mm；工厂订货号询 Rakon |
| [enclosure-rf-ports-eval-2026-09-24.md](enclosure-rf-ports-eval-2026-09-24.md) | **壳体射频口草图**：如何评分、过布局门的最低内容 |
| [rf-connector-jlink-ssmp-2026-09-25.md](rf-connector-jlink-ssmp-2026-09-25.md) | **板端射频座**：09-25 锁 `JL-SSMP-JHD02B`（10-05 降为第二货源）；否决 SMP `JL-SMP-JHD01B-L` |
| [rf-connector-gppo-jhd-eval-2026-10-05.md](rf-connector-gppo-jhd-eval-2026-10-05.md) | **板端座三选一 → 已锁 `GPPO-JHD12` ×8**（与 JHD02B 同外形）；封装 `pascal:RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm` 已建（§6）；更正 JHD02B 为板边开槽式；擒纵与槽壁金属化待确认 |
| [rf-ssmp-edge-assignment-2026-09-25.md](rf-ssmp-edge-assignment-2026-09-25.md) | **边位冻结**：放弃直拧 SMA；8×SSMP；射频短边 7 口、人机边铷钟 |
| [rf-edge-sma-square-layout-2026-09-25.md](rf-edge-sma-square-layout-2026-09-25.md) | **已关闭**：板端直拧天线 `2.4-KHD46S` / `2.92-KHD46S` 与近正方形板框评估；09-25 决定放弃直拧 SMA，改 8 × 板边座（现行 `GPPO-JHD12`） |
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
| [compact-parts-eval-2026-10-10.md](compact-parts-eval-2026-10-10.md) | **电感与大体积器件缩小评估（10-10，已落地 A 档全部 + C0290）**：A 档直接可换（SW3/4 电感、3 颗 TPS62913 电感改 DFE322520FD、L1203、FB1201、VCCINT 钽改 B 壳、PS_REF_CLK 改 2016、SS34 改 SOD-123W）；B 档只做 5V 钽（SW1 C<sub>Roll</sub> 33 → 18 pF），ADS7953 QFN / TC1-1T+ 巴伦 / TPS7A94 不做；保持项理由；§12 落地记录 |
| [system-doc-audit-2026-10-10.md](system-doc-audit-2026-10-10.md) | **系统文档审计（10-10）**：handheld / framework / feasibility 三份系统文档与索引对照原理图脚本，约 180 处过时 / 不一致 / 技术错误逐条列出，供当日修订 |
| [handheld-terminal-min-system.md](handheld-terminal-min-system.md) | **活规格（总规格）**：手持终端定位、接口、资源预算、硬件验证点、§13 已决表；10-10 按原理图定稿同步修订为 v1 |
