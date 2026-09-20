# Pascal SDR extra gates

Keitark `stage-gates.md` 的通用门禁仍然有效。本板在 `routing` 与 `manufacturing_release` 之间（以及部分电路审查）增加下列门禁。任一未过，不得对产品板 `PASS`。

状态同样只允许 `PASS` / `BLOCKED` / `USER_REVIEW`。

## `stackup_10l`

- 层数冻结为 10。不要为了报价改成 8 层单板集成。
- 层功能按可行性 §6.2；打样介质 **生益 S1000-2M / TG170 / 1.6 mm / 内外 1 oz**，见 [`jlcpcb-hdi-prototype-process.md`](../../../docs/specs/jlcpcb-hdi-prototype-process.md)。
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

- 2 × D9WQZ，×32 双 rank，2 GB。不要抄 TE0820 的 DDR4 VTT。
- 地址/控制/时钟按 PS DDR 控制器拓扑；禁止跨分割、禁止换层不补回流。
- 1.1 V VDD2/VDDQ 与 1.8 V VDD1 去耦在 escape 路径上。

## `jesd_gth`

- 4 lane：TX L=2、RX L=2，约 9.83 Gb/s。ORx 独立 lane = 0。
- 差分走内层，参考完整地；过孔成对；AC 电容靠近接收端。
- 原理图 07 页必须有 GTH lane ↔ 9009 SERDOUT/SERDIN 表。
- 禁止 PS-GTR 代替 GTH。

## `clock_sysref`

- AD9528 四路：9009 DEV_CLK、9009 SYSREF、GTH MGTREFCLK、PL SYSREF。
- VCXO 贴近 AD9528；四对 LVDS 等长；SYSREF 相对 DEV_CLK 的 skew 按 UG-1295 / 9009 手册窗口。
- 上电：时钟电源 → VCXO → PS 启动 → SPI 配 AD9528 锁相 → 再释放 9009 `RESETB`。

## `rf_match`

- TX1/TX2/RX1/RX2：巴伦 + 一阶匹配 + SMA。ORx SMA 打盘可 DNP。
- 封面写死第一版频段。RF 区无开关电源；SMA 外壳就近多过孔。
- 数字地与射频地不分割成孤岛；一颗星形连接点加密过孔。

## `pdn_sequence`

- 12 V 入；数字与射频转换器分组；9009 的 1.3 V / 1.8 V 分轨 LDO，不与 MPSoC 核电共用大电流开关电源直喂模拟脚。
- `VCCINT_VCU` 必须接。GTH `MGTAVCC` / `MGTAVTT` / `MGTVCCAUX` 独立滤波。
- `POR_B` 与 9009 `RESETB` 时序可测；预留电流感测或电源测试座。

## `firmware_pin_contract`

- SPI 控制器/片选、AD9528 OUT 号、GTH lane、`RESETB`/UART/PHY 复位的 MIO、DEV_CLK 频率写入框架 §14。
- 与 `firmware/no-OS` Talise + AD9528 驱动一致。改硬件必须改表。

## `bringup_seq`

发板资料包含框架 §13 的跳步禁令与示波器点位。审查 PASS 不表示可以跳过：空板电源 → MPSoC+闪存 → LPDDR4 → AD9528 → 9009 → GTH → RF。

## 作废关系（补丁）

在 Keitark 作废图之上：

- 改 DEV_CLK / SYSREF / lane 映射：作废 `clock_sysref`、`jesd_gth`、`firmware_pin_contract` 及下游。
- 改叠层、铜厚、孔类型、或关掉阻抗/HDI：作废 `stackup_10l`、`hdi_bga_fanout`、`fab_jlc_hdi_proto`、`lpddr4`、`jesd_gth`、`rf_match` 及发板。
- 改 9009 匹配网络或 SMA：作废 `rf_match` 与 RF 验收，不自动作废数字岛。
- 改 LPDDR4 拓扑或颗粒：作废 `lpddr4` 与内存验收。
