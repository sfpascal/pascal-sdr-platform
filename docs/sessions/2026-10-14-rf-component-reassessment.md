# 2026-10-14 射频组件冻结与落地

- 日期：2026-10-14
- 标题：解除 RF 限高后的射频组件冻结
- 目标：完成 TX/GNSS 宽带扼流、ORX 装料、RF 隔直、GU1604 排布、锁料和 KiCad 同步，同时保留必须由首板关闭的物理门禁。

## 决定和约束

- 射频器件不再受 2.7 mm 限高；普通器件区原限高不变。
- 自动切换否决。TX1/TX2 四条差分腿统一使用 `TCCH-80+`；GNSS Bias-T 也用一颗 `TCCH-80+`，旧 `BLM18KG471SN1D` 退出 GNSS。
- `TCCH-80+` 连续工作按 200 mA 电气上限，300 mA 只作绝对最大值；GNSS TPS2552 限流最坏值必须低于 200 mA。
- `TCM1-83X+` 六路首板全装。ORX1/2 差分侧装 C1152–C1155 100 pF，并联 0 Ω直通位 DNP；无反馈调试时接 50 Ω。external LOL、TX LOL tracking 与 DPD 的 PA 反馈必须经定向耦合、衰减和限幅。
- RF 100 pF 锁 Murata `GRM1555C1H101JA01D`。TCCH + TCM1-83X+ + 100 pF 复数组件模型最大插损 1.87 dB、最小回损 12.28 dB，组件门禁 PASS；75 MHz 电容模型外推、PCB/GPPO、温度和成板性能仍未关闭。
- GU1604 footprint 按原厂 PL-147 修正：KiCad 顶视图 pin 3 在右下、pin 4 在左下；完整 3.81 mm × 3.81 mm 安装面禁止走线、过孔和覆铜，允许焊盘。TX 四颗置于 U0901 背面：L1001/L1002 为 `(161.50, 117.50)` / `(161.50, 123.00)`，L1004/L1003 为 `(132.75, 117.50)` / `(132.75, 123.00)`；GNSS L1101 置于正面 `(108.75, 110.75)`、270°。为东侧两颗移动 C0439、R0426、R0430、TP1446、TP1448、TP1450、TP1452。
- 锁料已覆盖 `TCCH-80+ ×5`、`TCM1-83X+ ×6` 和 Murata 100 pF；Mini-Circuits direct 与 LCSC C77177 的库存/价格已核。三行 ghost RF 电容和旧 43 nH 锁料已删除。

## 文件创建或修改

- 仿真/库：`hardware/si/rf_frontend_mixedmode.py`、`hardware/si/README.md`、`hardware/kicad/lib/src/pins/TCCH-80+.csv`、`hardware/kicad/lib/tools/gen_pascal_lib.py`、`hardware/kicad/lib/tools/gen_box_step.py`、生成的 symbol/footprint/STEP。
- 原理图/PCB：`hardware/kicad/tools/pages/p10.py`、`p11.py`、`sync_pcb_from_schematic.py`、生成的页 10/11 与 `pascal-sdr-min.kicad_pcb`。
- 资料/锁料：`docs/datasheet/TCCH-80/`、`.pcba-workflow/sourcing-lock.csv`。
- 规格同步：RF 组件复核、RF 仿真、巴伦、原理图审计、PCB 准入、整改方案、布局手册、系统框架、手持终端、BOM、ORX/连接器相关规格、`docs/specs/README.md` 与 `docs/CATALOG.md`。
- 位号对照图已在最终 footprint 与坐标修正后重出：`assembly/refdes-top.pdf`、`assembly/refdes-bottom.pdf`；导出脚本确认无可见丝印位号，新增五颗 GU1604 和局部移动器件已反映。
- 已检查最新 `power-tree-and-sequence-2026-10-08.html` 与 `clock-tree-2026-10-10.html`：电源轨、电压、时序、时钟频率和分配路径未改变，无需修改 HTML。

## 验证

- `gen_frame.py --force --selftest`：25 sheets。
- `selftest.py`：242 个跨页网，0 问题。
- `conncheck.py`：4125 个意图脚，missing/conflict/short/open 全 0。
- PCB 核对：L1001–L1004 pin 1 分别接 TX1/2 P/N、pin 3 接 `1.8V_TX`；L1101 pin 1 接 `GNSS_RF`、pin 3 接 `ANT_BIAS`；五颗 pin 3/4 几何位置及完整安装面 keepout 均正确；ORX 巴伦/座/100 pF 为 FIT、并联 0 Ω为 DNP。
- DRC 报告未出现 L1001–L1004、L1101、C0439、R0426、R0430、TP1446/TP1448/TP1450/TP1452 或 courtyard 新违规；现有未布线板仍有预期 `unconnected_items` 和既有 GPPO/padstack 警告。
- ERC 的 408 条 error 来自生成器 `RTxx` 测试符号悬空脚，另有 4 条既有 pin-type warning；页 10/11 新器件无 ERC 项。正式电气连通性以 selftest/conncheck 的 0 问题结果为准。
- 3D 检查 89 种封装中 87 verified；仅既有 J1201/J1202 缺正式模型，TCCH 新封装通过。
- 锁料校验的新 RF 行通过；全表仍受既有 J1201/J1202、LPDDR4 EOL、历史成本字段及 GPPO 库存 60 < 80 等问题阻断。
- `git diff --check` 通过。

## 未决 / 下一步

1. 将 PCB、π 空焊盘和 GPPO launch 加入 2.5D/3D 模型，覆盖温度、偏置和器差。
2. 首板做去嵌 VNA；最大 TX 输出下测 EVM、ACLR、谐波、杂散、压缩和 choke 温升，再填 π 终值。
3. GNSS 在 110/150 mA 下测 L5/L2/L1 插损、回损、DC 端泄漏，并做最大发射下去敏/阻塞。
4. 以实际 Talise profile 验证 ORX QEC、tracking 调度和外部反馈映射。
5. 补购至少 20 只 GPPO，关闭锁料表现有库存缺口；J1201/J1202 正式模型及其它既有 sourcing blocker 另行关闭。
