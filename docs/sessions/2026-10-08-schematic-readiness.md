# 2026-10-08 原理图就绪度复评

- **会话**：重新进行完整评估现有资料是否支持原理图设计
- **目标**：不以汇总文档的 ✅ 为准，回到器件手册、逐球表和 KiCad 库，独立判断现有资料能否支撑 01–14 页原理图。

## 做了什么

1. **BOM 覆盖检查**：写脚本 `D:\pascal-build\bom_cover.py`，把 75 项 BOM 逐项对照项目库 / KiCad 官方符号、`docs/datasheet/` 和 `sourcing-lock.csv`。
   - 符号全有：脚本报缺的 3 颗，实际是官方库名带后缀，或可用通用 `D_TVS`。
   - 手册缺 10 项。其中只有监管 MCU 的手册是关键缺口，本次已补入库。
2. **监管 MCU 手册**：下载 DS12232 Rev 5 入 `docs/datasheet/STM32G071/`。用 `D:\pascal-build\g071_pins.py` 把 WLCSP-25 的 25 个球与 KiCad `STM32G071EBYx` 逐一比对，全部一致。Rev 5 的替代引脚排列只涉及 28 / 32 脚封装。
3. **跨电压域接口核对**，每条都回手册的绝对最大额定值和输入规格表，发现 3 个缺陷：
   - **D1**：`AD9528` 由 3.3 V 供电，SDO / STATUS 输出约 3 V，直连 HP bank 65（1.8 V），并经共享 MISO 顶到 9009。ADI 样板在这里用 `ADG3304` 做电平转换。
   - **D2**：`SN74LVC2G17` 输出 3.3 V 的 PPS 进 `AD9545` REF，而 REF 脚绝对最大只有 VDD + 0.5 = 2.3 V。
   - **D3**：铷钟 +13 dBm（2.83 V p-p）超出 `AD9545` 单端交流耦合的 360–1200 mV p-p / 瞬时 ≤ 1.3 V；`BAT54S` 钳位只保住绝对最大。
4. **引脚级定义核对**，发现 5 个定义缺口：
   - `ADS7953` 无内部基准，2.5 V 基准未选；通道表还写着已取消的 `5V_RF` / `5V_CLK`，3.3 V 通道在 Range 1 下须分压。
   - `AD9528` 的 OUTn 分配、`AD9545` 到 REFA 的接口、REFB 端接、`AD9545` M4–M6 strap 阻值都没定。
   - lane 数文档冲突：旧文档写 2TX + 2RX，逐球表 v3 是收发各 4 对。以逐球表为准，一个 GTH Quad 本来就是 4 发 4 收。
   - 21 路稳压器的反馈电阻未算。
   - 屏 QSPI 脚位：`RM67162` 手册没有 QSPI 模式，模组规格书也没有 QSPI 脚表。
5. **抽查已闭合项**：OCXO 衰减、ADS7953 ch15 `ILM`、`TPS65400` PMBus 不接、I²C 地址无冲突、`SWIRE` 门限、电源时序。

## 决策与约束

- 结论：**01–03、05–08、10–14 页可开画；04（时钟）、09（9009 数字）页须先把 D1–D3 的改法写进文档再画。**
- 给出的改法（**未锁料**，待 `$qualify-pcba-sourcing`）：
  - D1：在 `AD9528` 侧加 8 位电平转换，候选 `SN74AXC4T774` ×2。SDO 单独占一根空脚，或让转换器 OE 跟随 CS。
  - D2：`AD9545` 支路加 1.00 kΩ / 820 Ω 分压，得到约 1.49 V，用 1.8 V CMOS 模式。
  - D3：推荐改差分交流耦合 + 1:1 巴伦 + 约 3 dB π 衰减，钳位保留作误插保护。
- 屏 QSPI 脚位须向模组厂索取。在此之前按 4 线 SPI 接线，DB0–DB3 经 0 Ω 预留。

## 文件

- 新建：
  - `docs/specs/schematic-readiness-2026-10-08.md`
  - `docs/datasheet/STM32G071/stm32g071eb.pdf`（LFS）
  - `docs/datasheet/STM32G071/README.md`
  - 本记录
- 修改：
  - `unlocked-items-audit-2026-10-07.md`：顶部加复评摘要；铷钟、TIMEPULSE 两行降级。
  - `small-parts-lock-2026-10-07.md`：TIMEPULSE 和铷钟两处加 ⚠。
  - `pl-bank-plan-2026-10-07.md`：§7.1 加 `AD9528` 电平转换要求。
  - `power-architecture-2026-09-22.md`：§4 加 ADS7953 基准与通道表过时说明。
  - `ps-mio-plan-2026-10-07.md`：I2C0 挂载表补监管 MCU。
  - `handheld-terminal-min-system.md`：§2.1 lane 描述订正。
  - `schematic-readiness-2026-10-01.md`：标注已被取代。
  - `docs/specs/README.md`、`docs/CATALOG.md`、`docs/datasheet/README.md`：更新索引。
- 本机脚本（不入库）：`D:\pascal-build\bom_cover.py`、`D:\pascal-build\g071_pins.py`

## 未决 / 下一步

1. D1–D3 选定方案并锁料：电平转换器、巴伦、π 衰减阻值。然后改写 `small-parts-lock` §5 和规格书 §4.16.2。
2. `ADS7953` 2.5 V 基准选型，按现行电源树重排 16 路通道表。
3. 画 04 页前出 `AD9528` OUTn / `AD9545` OUT 分配表，并定 REFB 端接和 M4–M6 strap。
4. 向屏模组厂索取 QSPI 接线表。
5. 建议补入 UG1085。
6. 仍待用户：壳体 RF 口坐标与板框、天线频段、GNSS 天线型号。
