# 原理图复审与 PCB 开工准入（2026-10-12）

> **2026-10-14 RF 更新：** RF 不再限高 2.7 mm。TX/GNSS 已冻结 `TCCH-80+`，ORX 首板全装，GU1604 局部排布和 TCCH + TCM1-83X+ + Murata 100 pF 复数组件模型已完成。RF 最终铜的 `NO-GO` 仍不变，剩余阻断为 PCB/GPPO、温度/偏置角和首板 VNA/EVM，而非器件未选。

- 审计基线：提交 `1b43987`；RF/M.2/netclass 落地基线 `ef8dacd`
- 审计对象：`pascal-sdr-min` 原理图、现有 PCB 起点、现行规格、锁料表与已归档原厂资料
- 2026-10-14 复确认（提交后）：`selftest` 242 跨页网 0 问题，`conncheck` 4125 脚、0 短路/开路；锁料 215 行（209 PASS、6 USER_REVIEW、0 BLOCKED，含 GPPO 整组）；PCB 仍是 1154 封装、1325 网、0 走线、0 过孔。未重跑 ERC、DRC 和 `sourcing_lock.py` reconcile。
- 2026-10-14 归位：Y0402 已收到 U0401 背面约 7.07 mm；C4901–C4934、R0730–R0738、C0569/C0570、Y0404 已退出射频岛或贴锚点。
- 2026-10-14 续：Y0401 已出岛至 (161.38, 181.50) F，距 U0402 约 28 mm；FID1–3 正面全局保留，新增 FID4–6 背面全局与 FID7–10 局部（U0501/U0901）。
- 2026-10-14 扇出/采样：三颗 BGA 电源/地 VIP+埋孔已落板（约 1144 过孔）；冲突的 L9–L10 微孔已按背面异网焊盘清除。`R0110` 已归位 (114, 180) F，距 U0101 ≈8.5 mm，与 J0102 PTH 无碰。普通低速布线仍 NO-GO（未连接 499、DRC 仍有几何 error）。
- 2026-10-15 布线评估：信号走线仍 0；1144 扇出过孔保留；三颗 BGA 全部电源/地球近旁同网过孔覆盖 100%。ratsnest 未连边 API≈3005。LPDDR/JESD 走廊中心距约 20.3 / 26.6 mm，走廊±4 mm 内器件约 50 / 83。详见 [`docs/sessions/2026-10-15-routing-eval.md`](../sessions/2026-10-15-routing-eval.md)。
- 2026-10-15 netclass 修复：新增 `RF_DIFF`；巴伦差分 24 网已离 Default；座侧 18 网仍 `RF_50`；`JSYNC.*SYNC*` 8 网入 `JESD_100`；`SYSREF_REQ*` 未误收。见 [`docs/sessions/2026-10-15-netclass-rf-diff.md`](../sessions/2026-10-15-netclass-rf-diff.md)。
- 2026-10-15 PDN/DRC：全量 netclass 清单已导出；L9–L10 异网微孔短路 9→0；DRC 763→729；边带 GND 缝合 +33 孔；信号铜仍 0。见 [`docs/sessions/2026-10-15-netclass-pdn-drc.md`](../sessions/2026-10-15-netclass-pdn-drc.md)。
- 2026-10-15 短路清理：`shorting_items` 65→**0**；DRC 729→591；挪 34 个软件/小 IC 避开 PTH/热焊盘；位号图已重出。见 [`docs/sessions/2026-10-15-shorting-clear.md`](../sessions/2026-10-15-shorting-clear.md)。
- 2026-10-15 布线进度再评估：信号铜仍 0；过孔 1153；DRC 591（短路 0）；`RF_DIFF` 24；BGA P/G 近旁过孔仍 100%。低速/关键布线仍 NO-GO。见 [`docs/sessions/2026-10-15-routing-progress.md`](../sessions/2026-10-15-routing-progress.md)。
- 2026-10-15 摊 courtyard / 分类悬空孔 / 低速准入：courtyard 63→25（余量大件软叠，自动摊不开）；L10 孤儿孔清 31；`via_dangling` 89 全部 `expected_fanout_stack`；DRC **533**（短路 0）。普通低速升为 **CONDITIONAL GO（受限试布）**；关键仍 NO-GO。见 [`docs/sessions/2026-10-15-lowspeed-admission.md`](../sessions/2026-10-15-lowspeed-admission.md)。
- 总结论：**准备工作没有全部就绪。** A 机械/功能布局与 B BGA 电源地扇出仍是 CONDITIONAL GO；C 普通低速为 **CONDITIONAL GO（受限试布）**；D 全部关键布线仍 NO-GO；F27 已修，F28/F29 的器件级条件已关闭但板级条件仍阻断射频铜冻结；placement freeze 与发板 NO-GO。
- 适用边界：本结论允许在冻结约束内继续布局与受限低速试布，不表示电气、SI、热或制造释放已经通过。

## 1. 分阶段准入结论

| 阶段 | 结论 | 现在允许做的工作 | 进入下一阶段前必须闭合 |
|---|---|---|---|
| 机械锚点、功能分区、粗布局 | **CONDITIONAL GO** | 固定板边接口、大芯片、安装孔、射频岛、风扇/屏/扩展口禁布区；继续器件可布性检查 | J1201/J1202 正式客户图、壳体开孔/叠高、射频跳线弯折半径；禁止移动已冻结锚点而不回写机械文档 |
| 去耦与局部电源器件精排 | **CONDITIONAL GO** | MPSoC/ADRV9009/时钟去耦、已冻结拓扑的局部布局；保留 F05/F06/F24/F25 可能新增或替换器件空间 | 有效电容、环路补偿、热耗散、入口保护器件耐压/钳位方案闭合 |
| BGA 电源/地逃逸与参考地规划 | **CONDITIONAL GO** | 按 `JLCH101611Y1-2116`、0.125/0.275 mm 激光孔、0.15/0.30 mm 埋孔做受控试扇出；保持 L2/L4/L7/L9 连续地 | 对照板厂已确认的叠孔与 0.17 mm 线到孔边规则复核；完整 PL 后用 PDM/XPE 复算只影响删减，不得改变电源拓扑 |
| 普通低速控制线 | **CONDITIONAL GO** | 仅 Default 类、非阻抗网，在数字岛内且避开 LPDDR4/JESD/RF/电源走廊试布；铜不冻结；不占 VIP 扇出叠孔待平面连接路径 | 余 25 courtyard 标 USER_REVIEW 或继续摊开；走廊±4 mm 密度再降；F12/F14/F15 使用约束关闭前不得宣称低速冻结 |
| LPDDR4 / JESD / SYSREF / GTH / USB3 / PCIe | **NO-GO** | 只允许做走廊和长度预算，不冻结铜 | F27 脚映射已修；F30 的 XDC 端接尚待综合报告；再关闭 F05/F06，并取得最终叠层与阻抗回签 |
| 射频 50 Ω 与匹配网络 | **NO-GO** | GU1604、巴伦和匹配位可按已冻器件继续精排；最终 RF 铜不得冻结 | 完成 PCB/GPPO 2.5D/3D、温度/偏置角及首板 VNA/EVM；π 终值由成板测量确定 |
| 输入保护及大电流电源铜 | **NO-GO** | 可保留区域，不冻结器件和铜宽 | 关闭 F24；按最终 BOM、线束和布局闭合热插拔/浪涌；关闭 F25 的环路、有效电容和热 |
| Placement freeze | **NO-GO** | — | 上述会改变封装、器件数量或位置的项目全部关闭；机械 2D/叠高签字 |
| 发板/PCBA | **NO-GO** | — | 全部连接完成、0 未连接、DRC 分类关闭、SI/PI/热/DFM/装配资料和采购豁免通过 |

## 2. 自动检查与实物状态

| 检查 | 本轮结果 | 结论 |
|---|---|---|
| `selftest.py` | 25 sheets；242 个跨页网络全部通过；0 problem | 通过 |
| `conncheck.py` | 4125 个意图脚；missing/conflict/short/open 全为 0 | 通过 |
| KiCad ERC | 原始 408 error + 4 warning；408 项全部来自生成器 `RT*` 路由令牌的故意悬空脚，4 项为既有符号脚型 `pin_to_pin` | 电气连通无新增缺陷；原始 ERC 非零仍是流程债务，释放前应配置显式豁免或 NC，避免真实错误被噪声淹没 |
| 锁料 reconcile | 更新 0、未解析 0 | 覆盖完整 |
| 锁料状态 | 2026-10-14 计数 215 行：209 PASS、6 USER_REVIEW、0 BLOCKED | J1201、J1202、T0401、U0701、U1201、GPPO×8 仍需人工门禁；未重跑 reconcile |
| PCB DRC | 2026-10-14 扇出后：630 条（error 198 / warning 432）；未连接 499。`holes_co_located` 199 为叠孔预期 warning；`via_dangling` 91 待铺铜连接；短路 54（已无 L9–L10 微孔对背面异网短路；余量多为入口 VIN/GND 与局部焊盘）。`R0110` 相关 0 | 可继续细排与电源回流；不适合信号布线/发板 |
| PCB 规模 | 10 层；1161 footprints；1325 nets；0 tracks；≈1144 vias（电源/地扇出）；2026-10-15 复核 P/G 近旁过孔 0 缺失 | 布局+受控扇出阶段；信号铜未开始 |
| 布线进度 2026-10-15 晚 | 信号铜 0；过孔 1153；DRC 591；短路 0；`RF_DIFF` 24；BGA P/G 100%；courtyard 叠压 63；悬空孔 96 | 可继续摊叠压/悬空孔；低速与关键布线仍 NO-GO |
| 低速准入 2026-10-15h | 信号铜 0；DRC 533；短路 0；courtyard 25；`via_dangling` 89（全 expected_fanout_stack）；孤儿 L10 0；`RF_DIFF` 24；BGA P/G 100% | 普通低速 CONDITIONAL GO（受限试布）；关键仍 NO-GO |
| 器件分布 | 正面 508、背面 646；三颗 BGA 封装/焊盘网络与原理图差为 0 | 大器件基线可继续细排，不代表周边器件已归位 |
| 机械锚点 | 82 × 96 mm；8 个 GPPO 3.15 mm 槽口；冻结锚点 0 处偏差 | 不重跑 `floorplan_pcb.py --write`，细排不得移动三颗 BGA 与八个 GPPO |
| 铜区 | 7 个已填充电源/地铜区 + 1 个 `MPSOC_DECAP` 规则区 | 平面策略已落板，但孤立铜和最终回流仍须随布线复查 |
| 原理图一致性报告 | 199 个无封装 `test` 探针；83 个既有“从 BOM 排除”差异 | 均不是本轮漏件；继续保留分类证据 |

DRC 78 条分类：

| 类别 | 数量 | 处置 |
|---|---:|---|
| `silk_overlap` | 34 | 细排和制造释放前清零或逐项批准 |
| `padstack` | 30 | GPPO 板边开槽焊盘的局部 warning；逐项保留制造图证据，不可全局忽略 |
| `silk_over_copper` | 9 | 制造释放前修正 |
| `isolated_copper` | 2 | `PDN_1V1_L6`、`PDN_VCCINT_L6`；完成电源过孔后重填并确认不再孤立 |
| `silk_edge_clearance` | 2 | Type-C 板边封装；结合正式机械图处理 |
| `lib_footprint_mismatch` | 1 | J1102 GPPO；在库封装和板上实例之间择一同步，发板前关闭 |

## 3. 全面复审分类

| 类别 | 复审细项 | 观察与证据 | 结论 | 对 PCB 的影响 |
|---|---|---|---|---|
| 原理图源与层次 | 25 张图、242 个跨页网、4125 个意图脚 | 生成器、层次网和导出网表一致；M.2 PET/PER 语义断言已加入，conncheck 0 短路/开路 | **CONDITIONAL PASS** | 可继续粗布局；F28/F29 仍阻断对应射频区冻结 |
| 电源树与时序 | 双 Type-C/Nano-Fit、监管 MCU、PG 级联、MPSoC/RF 时序 | 已知接线缺陷已关闭；上电拓扑和网络名一致 | **CONDITIONAL PASS** | 可以按现拓扑分区；最终铜和器件精排受 F24/F25 阻断 |
| 入口保护 | TVS2200→TPS25730、SMAJ24CA→SQJQ900E | 28 V 对 28 V、38.9 V 对 40 V 的最坏裕量不足，且无最终线束/脉冲证据 | **OPEN / MAJOR** | 可能替换 TVS/FET，阻断入口区 placement freeze 和大电流布线 |
| 电源稳定性与热 | TPS65400、TPS62913/16、ADP1763、ADM7154 | 缺最终有效 C、环路/负载阶跃和热证据 | **OPEN / MAJOR** | 可能改变电容数量、封装和散热铜，阻断电源区 freeze |
| 时钟树 | AD9545、AD9528、VCXO/OCXO、DEV_CLK/SYSREF/PPS | 10 MHz 单端 AC 幅度合规，但低输入功率压摆率只过硬下限；PL FSYSREF 的 XDC 100 Ω端接待综合报告；PS_REF_CLK 最坏边沿待测 | **OPEN / MAJOR** | 时钟器件可布局；PL FSYSREF 铜和 PS_REF_CLK 方案不得冻结 |
| RF 信号链 | ADRV9009、TCM1-83X+、TX/RX/ORX、GPPO | TX/GNSS 用 `TCCH-80+`；六路巴伦与 ORX 全装；Murata 100 pF 已进入复数组件模型。PCB/GPPO 和成板证据缺失 | **OPEN / MAJOR** | 器件/装料可冻结；最终铜、π 值和性能签核不得冻结 |
| MPSoC 与 LPDDR4 | 球位、bank、电源、D9WRW x32、去耦、HDI 扇出 | 拓扑和工艺可行；最终 PDM、布线 SI 未完成 | **CONDITIONAL PASS** | 可做受控 escape 和去耦精排；关键布线等待 SI 门禁 |
| JESD / SYNC | 8 对 GTH、DEV_CLK/SYSREF、FPGA→ADRV9009 SYNC | lane 和方向正确；SYNCIN 共模最坏估算不足，XDC 已写 PRE_EMPHASIS FALSE；9009→FPGA 的 TX SYNC 两对及 FSYSREF 已由 XDC 启用内部 100 Ω，尚缺综合后 I/O 属性报告 | **OPEN / MAJOR** | 必须在 JESD 铜冻结前关闭 F06，并用综合报告最终关闭 F30；预留可能的接口器件位 |
| 屏接口 | RM67162 QSPI/控制 | 共轨静态 IBIS 已证明 DC 高低裕量约 +342 mV，TE 也通过；XDC 已写 DRIVE 12。面板无 IBIS/输入电容，40 MHz 动态证据仍缺 | **CONDITIONAL PASS** | 不加电平转换；在屏线冻结前按实际 FPC/走线做 lumped-C 边界扫并首板实测 |
| USB / SD / PCIe / M.2 | ULPI 串阻、SD 电平转换、USB3、PS-GTR | SD 0 Ω、ULPI 30 Ω、USB3320 ID 已复证；M.2 lane 0/1 已改为 PET 接主机 TX、PER 接主机 RX | **CONDITIONAL PASS** | 方向错误已关闭；关键布线仍等 SI 与叠层回签 |
| GNSS / RTC / 风扇 / 调试 | F9P-15B、RV-3028、KDB0305HA3-00、TC2050/TC2030 | 手册版本和已知接法闭合；风扇 0% 停转未获保证，调试脚复用仍有使用约束 | **CONDITIONAL PASS** | 布局可继续；热策略和接口标签须保留 |
| 连接器与机械 | J1201、J1202、FX23L、M.2、风扇口袋、屏孔 | 坐标与禁布区已定义；J1201/J1202 正式客户图、壳体 2D/叠高未归档 | **USER_REVIEW** | 阻断机械/placement freeze，不阻断粗布局 |
| 叠层与阻抗 | 10 层 `JLCH101611Y1-2116`、10 个 netclass、HDI 孔规则 | 已补 JESD/USB/PCIe/RF/LPDDR4 漏配，并去掉 `M2_PERST`、`SYSREF_REQ`、`GTR_RREF` 误配；Dk/tanδ 仍为占位值 | **CONDITIONAL PASS** | 可规划和试扇出；关键阻抗铜冻结前须取得最终回签 |
| 采购与生命周期 | 215 行 sourcing lock | 无 BLOCKED；J1201/J1202、D9WRW EOL、SGM3833B NRND、GPPO 库存/货源等 6 项 USER_REVIEW | **USER_REVIEW** | 本批手头料可支持试制；量产释放不得标 PASS |
| PCB 物理准入 | VCXO/去耦/ULPI/体电容位置、fiducial | Y0402–U0401 约 7.07 mm（背面）；Y0401 已出岛；全局 F×3+B×3 与 BGA 局部×4 已落；BGA 电源/地扇出已落约 1144 孔。netclass 已是 10 类 | **CONDITIONAL / MAJOR** | 扇出 CONDITIONAL GO 继续核对；普通布线仍等 DRC 短路/未连接与通道清理 |

## 4. PCB 开工前后的硬边界

### 4.1 现在可以开始

1. 锁定板框、安装孔、GPPO、Type-C、按键、J1201/J1202、FX23L、M.2、TF、F9P 与调试口的机械走廊，但所有未归档客户图的连接器标记为“待签字”。
2. 按射频岛、数字岛、电源区、风扇口袋、屏孔、M.2 卡下限高做约束布局。
3. 2026-10-14 已完成：Y0402 背面约 7.07 mm；C4901–C4934、R0730–R0738、C0569/C0570、Y0404、Y0401 归位/出岛；FID4–10 已补。
4. 为 F05/F06 的电平转换或偏置备选、F24 的 TVS/FET 备选、F25 的附加输出电容保留明确空间。
5. 在不移动三颗 BGA 和八个 GPPO 的前提下，按规定激光孔/埋孔先做三颗 BGA 的电源球与地球扇出；信号线暂不开始。

### 4.2 现在不能开始

1. 不冻结 LPDDR4、JESD、SYSREF、DEV_CLK、GTH REFCLK、USB3、PCIe 和 RF 的最终铜。F27 的脚映射已修；RF 器件可按已冻 GU1604/巴伦/100 pF 精排，但铜和 π 终值仍等板级模型与首板测量。
2. 不冻结普通低速铜；仅允许按 §1 表做受限试布。禁止进入 LPDDR4/JESD/RF/电源走廊与 BGA 扇出待连平面区。
3. 不冻结入口保护区和大电流电源回路。
4. 不把现有 499 个未连接和 78 个 warning 当成可发板状态。
5. 不因 `conncheck` 通过而跳过 F05/F06/F24/F25；这些属于裕量和物理实现，不是网表连通问题。
6. 不在正式机械图、叠层回签和阻抗表签字前宣布 placement/routing freeze。

## 5. 进入关键布线的最短闭合顺序

1. **P0 接线与端接修复**：F27 已修。F30 的 XDC `DIFF_TERM_ADV TERM_100` 已写入，还差综合后 I/O 报告才能关闭。
2. **P0 RF 板级路径**：把现有复数组件模型扩展到 PCB、π 空焊盘和 GPPO launch，覆盖温度/偏置角；首板做去嵌 VNA、EVM/ACLR 与 choke 温升。
3. **P0 电路兼容性**：用器件输入模型/IBIS或台架实测关闭 F05、F06；若需电平转换、AC 耦合或偏置，先改原理图再同步 PCB。
4. **P0 电源与保护**：对最终 TVS、FET、线束寄生做钳位核算；按最终 MLCC 料号/偏压复核 TPS65400、TPS62913/16 环路和热。
5. **P0 机械**：归档 J1201/J1202 官方客户图，完成壳体 2D、叠高、风扇风道和射频跳线弯折复核。
6. **P0 制造参数**：让板厂对 `JLCH101611Y1-2116` 最终介质、Dk、阻抗线宽/线距、coupon 位置签字；回写 KiCad。
7. **P1 需求与固件**：冻结 RF 工作频段；关闭扩展口冷插拔/反供要求；落实 RTC、屏电源、M.2、AD9528/ADRV9009 时序契约。
8. **P0 PCB 归位与规则**：VCXO/去耦/ULPI/体电容/Y0401/fiducial 主项已关。10 类、48 条 netclass 已在工程里，布线前再导出清单复核。
9. **P1 布局复核**：清理会影响装配的 DRC warning，确认所有电源和高速器件的回流、散热、调试和探测空间。

## 6. 最终判断

**A 机械/功能细排和 B 三颗 BGA 的电源/地扇出可以按“CONDITIONAL GO”执行。** 板框、三颗 BGA 和冻结锚点已对齐，HDI 工艺有可行性证据；不得重跑整板自动布局，不得移动三颗 BGA和八个 GPPO。

**C 普通低速为 CONDITIONAL GO（受限试布）；D LPDDR4/JESD/RF/电源关键仍为 NO-GO。** §11 物理前置（§5.4 主归位、BGA P/G 扇出、netclass、fiducial）已基本满足；短路 0；余 25 courtyard 与走廊密度仍限制冻结。未连接 499 为尚未布线预期。placement freeze 与发板继续禁止。

逐项修复、验证和验收步骤见 [`pcb-remediation-plan-2026-10-12.md`](pcb-remediation-plan-2026-10-12.md)。
