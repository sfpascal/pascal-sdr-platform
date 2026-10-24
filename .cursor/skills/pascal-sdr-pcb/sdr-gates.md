# Pascal SDR extra gates

Keitark `stage-gates.md` 的通用门禁仍然有效。本板在 `routing` 与 `manufacturing_release` 之间（以及部分电路审查）增加下列门禁。任一未过，不得对产品板 `PASS`。

状态同样只允许 `PASS` / `BLOCKED` / `USER_REVIEW`。

## `stackup_10l`

- 层数冻结为 10。不要为了报价改成 8 层单板集成。
- 层功能按可行性 §6.2；叠层 **`JLCH101611Y1-2116`**（HDI 一阶，成品 1.55 mm ±10 %，内外 1 oz），逐层厚度见 [`jlcpcb-fab-reply-2026-09-23.md`](../../../docs/specs/jlcpcb-fab-reply-2026-09-23.md) §2.2，工艺见 [`jlcpcb-hdi-prototype-process.md`](../../../docs/specs/jlcpcb-hdi-prototype-process.md)。KiCad 板文件的叠层与 netclass 由 `hardware/kicad/tools/pcb_rules.py` 写入。
- 对称叠层；高速邻地；电源用完整平面。L2/L4 在 SoC–DRAM–GTH 区禁止分割。
- 100 Ω 差分（JESD、LVDS、LPDDR4）与 50 Ω 单端 RF 的线宽/间距来自**该叠层的板厂阻抗表**，不是 KiCad 默认 netclass。
- 记录叠层代号、介质、铜厚、阻抗 coupon 位置。改铜厚或关阻抗即作废本门。

## `hdi_bga_fanout`

- `XAZU4EV-SFVC784` 与 `ADRV9009BBCZ` 0.8 mm 球：打样锁定 **一阶盲孔 + 盘中孔 + 塞树脂**。不要改成通孔狗骨应付。
- 工艺单 0.25/0.3 mm 是机械通孔外径配套；激光微孔直径必须另查嘉立创 HDI 表后写入证据，再布 BGA。
- 每个电源/地球有合法 escape，再布信号。
- 封装来自 `hardware/kicad/lib/`，与订货号一致；禁止临时焊盘。
- GTH 只用 Quad 224；MGT 电源滤波独立。

## `fab_jlc_hdi_proto`

第一版空板打样对照 `docs/manuals/嘉立创PCB工艺信息.txt` 与上列工艺说明。

- 下单勾选必须与工艺单一致：HDI 一阶、10 层、自定义阻抗、沉金 1 µin、盘中孔、塞树脂、绿阻焊白字符、AOI+飞针、钢网。
- `$operate-jlcpcb-order` 只允许填这些选项。国际站/国内站默认 4 层无 HDI → `BLOCKED`。
- 70 mm × 50 mm **不是**整机轮廓；整机尺寸 layout 冻结后回填。70×50 仅 coupon / 书面试验条。
- 生产稿多次确认；`manufacturing_release` 在板厂回签前保持 `USER_REVIEW`。
- 本门是光板。贴装、替代、付款仍走 Keitark 分开批准。

## `lpddr4`

- **1 × D9WRW**，×32 单 rank，2 GB（2026-09-21 改定）。不要抄 TE0820 的 DDR4 VTT。
- 地址/控制/时钟按 PS DDR 控制器拓扑；禁止跨分割、禁止换层不补回流。
- 1.1 V VDD2/VDDQ 与 1.8 V VDD1 去耦在 escape 路径上。

## `jesd_gth`

- 收发各 4 通道全部接上（2026-10-10 更正）：RX L=2 × 9.8304 Gb/s、TX L=4 × 4.9152 Gb/s、ORx L=2 × 4.9152 Gb/s（ORx 可与 RX 并发）。
- `-1` 档 >6.25 Gb/s 必须 **32/40-bit 内部数据路径**，VCCINT 0.85 V（禁 -1LI/0.72 V）；三条链路全部 **QPLL0**（VCO 9.8304 GHz；CPLL 跑不到 9.8304 Gb/s），见 `firmware/no-OS-pascal/README.md`。
- 差分走 L3（`JESD_100` 3.7 / 10 / 3.7 mil），参考 L2 / L4 完整地；过孔成对；AC 电容靠近接收端。
- 原理图 **08 页**（`08_gth_gtr`）必须有 GTH lane ↔ 9009 SERDOUT/SERDIN 表。
- 禁止 PS-GTR 代替 GTH。

## `clock_sysref`

- AD9528 四路：9009 DEV_CLK、9009 SYSREF、GTH MGTREFCLK、PL SYSREF。
- VCXO 贴近 AD9528；四对 LVDS 等长；SYSREF 相对 DEV_CLK 的 skew 按 UG-1295 / 9009 手册窗口。
- 上电：时钟电源 → VCXO → PS 启动 → SPI 配 AD9528 锁相 → 再释放 9009 `RESETB`。

## `rf_match`

- TX1/TX2/RX1/RX2：巴伦 + 一阶匹配 + **`GPPO-JHD12`**（第二货源 `JL-SSMP-JHD02B` 同外形）。ORx1/2 座保留，可 DNP。GNSS 与铷钟各 1 座，共 8。板边开槽嵌入 + 槽壁镀覆；板上**无 SMA**。
- 通用 SDR 全频段，巴伦/匹配按宽带。RF 区无开关电源；GPPO 座槽壁与外壳就近多过孔。
- 数字地与射频地不分割成孤岛；一颗星形连接点加密过孔。
- **射频走线（`RF_50` 及 GPPO 推出段）不覆盖阻焊**（开窗到铜），降低介质损耗；焊盘与防护仍按封装。发板前在阻焊层目视核对开窗连续。

## `mech_clearance`

布局/细排门禁（2026-10-14 起）。未过不得标 placement 相关 `PASS`。

1. **安装孔与穿板件**：`MH*`、M.2 螺柱、连接器 PTH/屏蔽焊盘在**两面**做禁布。螺丝孔以孔心半径 ≥ **3.2 mm**（M2 头/螺母）清背面贴片；不得为清孔移动三颗 BGA、八 GPPO、Type-C、`J1303`/`J0601` 等冻结锚点。正面 BGA/DRAM 与螺柱投影相交时只清**背面**贴片，正面锚点不动。
2. **可插拔路径**：TF（`J0601` 卡向 +y 板边）、M.2 卡体、Type-C/按键行程内禁止器件本体。TF 出口走廊按 Fab 卡轮廓外扩，同面清空。**插卡后 Fab 外沿须与人机边齐平**（锚点局部 y=82.25；不得探出板外）。
3. **散热焊盘投影**：电源/热焊盘 IC（如 `U0101`）背面投影下禁止贴片；需要背面散热铜时见下条。
4. **竖直板边 1.5 mm**（左/右 Edge.Cuts 内 1.5 mm）：禁止**一般信号布线**；必须铺 **GND/电源铜**并**均匀缝合过孔**（沉金表面）。过孔 **正反面均不得阻焊包覆**（`TENTING_MODE_NOT_TENTED`）；整条 1.5 mm 边带在 **F.Mask / B.Mask** 上开窗露铜。例外：板边连接器/GPPO 推出与必要 escape。不等于旧的「板边 5 mm 整机禁布」。
5. **器件离竖直边 ≥ 1.0 mm**（以 courtyard 到 Edge.Cuts 计）。板边连接器（`J1301`/`J1302`、GPPO、Type-C 等冻结锚点）除外。脚本：`fix_edge_band_mask_clearance.py`。
6. **电源背面散热铜**：功率器件背面铺铜散热区 **阻焊开窗**（不盖绿油），露出沉金铜；与邻居焊盘保持阻焊桥规则。
7. 审查脚本/手检：所有 `MH*`、卡槽出口、GPPO 背面、电源热焊盘投影、左右 1.5 mm 边带开窗与离边 1 mm。

## `pdn_sequence`

- **双 Type-C PD 9–15 V** 入（`TPS25730D`，无 12 V 桶座）；数字与射频转换器分组；9009 的 1.3 V / 1.8 V 分轨 LDO，不与 MPSoC 核电共用大电流开关电源直喂模拟脚。
- `VCCINT_VCU` 必须接。GTH `MGTAVCC` / `MGTAVTT` / `MGTVCCAUX` 独立滤波。
- `POR_B` 与 9009 `RESETB` 时序可测；预留电流感测或电源测试座。

## `firmware_pin_contract`

- SPI 控制器/片选、AD9528 OUT 号、GTH lane、`RESETB`/UART 的 MIO（**无网口 PHY**）、DEV_CLK 频率写入框架 §14。
- 与 `firmware/no-OS` Talise + AD9528 驱动一致。改硬件必须改表。

## `bringup_seq`

发板资料包含框架 §13 的跳步禁令与示波器点位。审查 PASS 不表示可以跳过：空板电源 → MPSoC+闪存 → LPDDR4 → AD9528 → 9009 → GTH → RF。

## 作废关系（补丁）

在 Keitark 作废图之上：

- 改 DEV_CLK / SYSREF / lane 映射：作废 `clock_sysref`、`jesd_gth`、`firmware_pin_contract` 及下游。
- 改叠层、铜厚、孔类型、或关掉阻抗/HDI：作废 `stackup_10l`、`hdi_bga_fanout`、`fab_jlc_hdi_proto`、`lpddr4`、`jesd_gth`、`rf_match` 及发板。
- 改 9009 匹配网络或射频座：作废 `rf_match` 与 RF 验收，不自动作废数字岛。
- 改 LPDDR4 拓扑或颗粒：作废 `lpddr4` 与内存验收。
