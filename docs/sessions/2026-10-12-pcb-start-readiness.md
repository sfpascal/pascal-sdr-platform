# 2026-10-12 原理图复审与 PCB 开工准入

目标：在提交 `1b43987` 上再次全面复审原理图及 PCB 起点，并给出分阶段、可执行的 PCB 开工结论。

## 决策与约束

- 自动连接一致性检查通过：`selftest.py` 25 sheets / 242 nets；`conncheck.py` 4125 intent pins，missing/conflict/short/open 均为 0。但后续语义/模拟复核发现 F27–F30，现行原理图总判为 `BLOCKED`。
- KiCad ERC 原始 408 error 全部来自 `RT*` 生成器路由令牌的故意悬空脚，另有 4 条既有 pin-type warning；释放前仍应改为显式豁免或 NC，避免真实错误被噪声淹没。
- A 机械/功能细排和 B 受控 BGA 电源/地 escape 为 `CONDITIONAL GO`。
- C 普通低速布线以及 D LPDDR4/JESD/SYSREF/GTH/USB3/PCIe、RF、电源关键布线、placement freeze 和发板均为 `NO-GO`。
- 关键阻断项：F27 M.2 方向、F28/F29 RF 低频网络、F30 PL LVDS 端接、F05 显示 VIH、F06 JESD SYNCIN 共模、F24 入口钳位裕量、F25 电源环路/有效电容/热/SI，以及机械/叠层回签。
- 板厂 HDI 能力已有证据：`JLCH101611Y1-2116`、0.125/0.275 mm 激光孔、0.15/0.30 mm 埋孔、叠孔和 0.17 mm 内层线到孔边可做；因此允许受控试扇出，但不允许冻结关键阻抗铜。
- 锁料表 217 行：212 `PASS`、5 `USER_REVIEW`、0 `BLOCKED`；本批可继续工程试制准备，量产释放不得据此标 PASS。
- 本轮没有修改原理图生成器、符号库、生成原理图或 PCB，不需要重出位号对照图。已查电源树、时钟树及相关 specs：电源/时钟 HTML 无新电路变化无需改；修正 PCB 手册中铷钟旧巴伦描述和铜区“未填充”旧状态。

## 验证结果

- KiCad PCB DRC：78 warning、0 几何 error、499 未连接。
- warning 分类：`silk_overlap` 34、`padstack` 30、`silk_over_copper` 9、`isolated_copper` 2、`silk_edge_clearance` 2、`lib_footprint_mismatch` 1。
- PCB 实际状态：10 层、1154 footprints、1314 nets、0 tracks、0 vias；7 个已填充电源/地铜区和 1 个 `MPSOC_DECAP` 规则区。
- `sourcing_lock.py reconcile --dry-run`：更新 0 行、未解析 0。
- `git diff --check` 通过。

## 文件创建或修改

- 新建 `docs/specs/pcb-start-readiness-2026-10-12.md`
- 新建 `docs/specs/pcb-remediation-plan-2026-10-12.md`：把全部开放项转换为分批电路动作、验证方法、影响文件和验收条件
- 修改 `docs/specs/pcb-layout-handbook-2026-10-11.md`
- 修改 `docs/specs/board-outline-floorplan-2026-10-10.md`
- 修改 `docs/specs/README.md`
- 修改 `docs/CATALOG.md`
- 更新本地工作流门禁 `.pcba-workflow/circuit-review.md` 的基线、状态和验证计数（该文件不在 Git 跟踪列表）
- 新建本会话记录
- 新建 Cursor Canvas：`pcb-start-readiness.canvas.tsx`（仓库外的 Cursor 管理目录）

## 开放问题 / 下一步

1. 以 IBIS、器件输入模型或台架测量关闭 F05/F06；若需新增接口器件，先改原理图再同步 PCB。
2. 以最终线束、TVS、FET 和布局关闭 F24；按最终 MLCC 料号和 DC bias 关闭 F25 的环路、有效电容与热。
3. 归档 J1201/J1202 官方客户图，完成壳体开孔、叠高、风道及射频跳线弯折复核。
4. 取得最终介质、Dk/tanδ、阻抗几何和 coupon 回签并写回 KiCad。
5. 冻结 RF 工作频段及 F12/F14/F15 的固件和接口契约后，再申请关键布线与 placement freeze 准入。

## 后续整改方案补充

- 数字高速复核新增 **F27**：J1303 lane 0/1 的 PET/PER 方向整体接反，主机 TX 的 220 nF 因而落到插座 PER 方向。M.2 四对 PCIe 在修复前禁止布线；现行原理图状态由 `USER_REVIEW/CONDITIONAL PASS` 降为 `BLOCKED`。
- F27 修复应把 J1303 49/47、37/35（PET）接主机 TX 隔直后的 `M2_PET`，43/41、31/29（PER）直连主机 RX；修复后为生成器加入 M.2 脚号/方向语义断言。
- 同步修正 `usb-ulpi-ss-protect-2026-09-24.md` 的旧页眉：USB3320 `ID` 不是悬空，而是接 VDD33（现网 `3.3V_DIG`）。
- 时钟/RF 复核新增 **F28–F30**：L1001–L1004 的 43 nH 在 75 MHz 仅约 20 Ω，不满足 TX 低频扼流判据；四颗实贴 18 pF 串联隔直约形成 88 MHz 高通；PL `FSYSREF`、`TX_SYNC`、`TX_SYNC1` 既无外部 100 Ω，HDL 也禁用了内部差分端接。对应 RF 和 PL LVDS 区域在关闭前不得精排或布线。
- PCB 只读准入复核确认板框、三颗 BGA、八个 GPPO 冻结锚点和焊盘网络一致，允许继续细排与电源地扇出；但 Y0402–U0401 为 39.79 mm、时钟去耦/ULPI/体电容未归位、BGA 尚无过孔、fiducial 不完整，普通低速布线因此降为 `NO-GO`。
- netclass 发现两类问题：9009 侧 JESD/GTHREF、USB 座侧 SS、DDR_CKE/CS、部分 `_SE` 可能漏配；`M2_PERST_3V3`、`AD9528_SYSREF_REQ` 等被宽 wildcard 误配。关键布线前必须输出逐网 class 清单复核。
- 电源入口至复位复核没有新增 critical/major 接线缺陷，B01–B12 与 P01/P03/P04/P06 的既有定性保持。补充固件硬约束：`POR_MR_N` 对 TPS3808 MR 只能开漏拉低/高阻释放，禁止 MCU 推挽输出 1.8 V。
- 修正文档漂移：`EN_CORE` 正确公式为 `5V_DIG × 10.0/(24.9+10.0)`；台达风扇原厂只保证 25–100 % PWM，0 % 停转不得作为热设计假设。同步修改电源时序、连接器、系统框架审计与整改文档。
- 复证 10 MHz REFA 单端 AC、R0465、T0401 DNP、TCM1-83X+ 脚位与 TX 10 µF 储能连接正确；0 dBm 正弦压摆率只满足 >8 V/µs 硬下限，不足 35 V/µs 低抖动建议，转为首板测量门禁。
- 修正 `pascal_ad9545.c/.h` 和 `firmware/no-OS-pascal/README.md` 的契约文字：REFB 分压为 1.00 kΩ/1.21 kΩ（约 1.81 V），10 MHz REFA 为单端 AC、REFAA 不用；寄存器配置未改变。
- 以上跟进没有修改原理图、PCB 器件、位号、层或坐标，因此电源树/时钟树 HTML 与位号对照图均已查、无需重出。
- F05/F06 采用“先 IBIS/PVT 证明、失败后再加器件”的顺序，避免仅凭保守 DC 数值盲目加入电平转换或 AC 耦合。
- F24 的 Nano-Fit 24 V 方案若保留，背靠背 MOSFET 必须按约 59 V 叠加应力评估 80 V 档及整条控制链；备选是经用户确认降低端口规格后重选 TVS。
- F25 分成 TPS65400 四路环路、TPS62913/16 有效电容、VCCINT DC-IR/瞬态、ADP1763/ADM7154 热和高速 SI 五个证据包。
- 风扇若要求可靠停转，建议在保持默认上电全速安全态的前提下，为 U1203 ON 增加监管 MCU 开漏关断；否则固件只承诺原厂保证的 25–100% PWM。
- TC2050 推荐恢复标准 pin 9 GNDDetect，UART 改独立测试点；扩展口默认定义为冷插拔且禁止反供，除非产品需求明确要求热插拔。
