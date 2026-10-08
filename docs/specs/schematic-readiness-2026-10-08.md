# 原理图就绪度复评（2026-10-08）

> **10-09 复查**：结论与门禁由 [`schematic-readiness-2026-10-09.md`](schematic-readiness-2026-10-09.md) 取代（覆盖 `NCV59744`、VIN MLCC、Option A 三处变更；锁料表引脚核验回填 49 / 49）。

> 取代 [`schematic-readiness-2026-10-01.md`](schematic-readiness-2026-10-01.md) 的结论部分；未闭合项总表仍以 [`unlocked-items-audit-2026-10-07.md`](unlocked-items-audit-2026-10-07.md) 为准，本页新增的 3 个电气缺陷和 5 个定义缺口已回填过去。
>
> 方法：不以汇总文档的“✅”为准，逐项回到器件手册、逐球表 `hardware/pinout/pascal_pl_pins.csv` 和 KiCad 库核对。脚本：`D:\pascal-build\bom_cover.py`（BOM × 符号 × 手册 × 锁料）、`D:\pascal-build\g071_pins.py`（G071 球位）。

## 1. 结论

**资料总体支持开画，但有 3 处电气缺陷必须先改文档再画对应页**（都在时钟 / 9009 控制链上，改法明确、不需要换主料），另有 5 处定义缺口可以边画边补。

> **10-08 第二轮更新**：D2、D3 已闭合（D3 用户选差分 + 巴伦，`ADT1-1+`），§3.1 `ADS7953` 基准锁 `REF3425IDBVR`、通道表重排。现在只剩 **D1** 挡 09 页；04 页可开画。下表已按此更新。
>
> **10-08 第三轮（全芯片接口审计）**：D1 闭合（`SN74AXC4T774RSVR` ×2 + `74LVC1G125GW,125`，`small-parts-lock` §4.1）。逐信号复查全部芯片 I/O 后另发现 3 项整机上不了电的缺陷和 14 项接法缺陷，改法与默认处理见 [`io-interface-audit-2026-10-08.md`](io-interface-audit-2026-10-08.md)，已回写源文档。其中 `STM6601` 订货码（P1）10-08 用户定 **`STM6601CM2DDM6F`**。

| 页 | 判定 | 卡点 |
|---|---|---|
| 01 电源入口 / PD / MCU | **可画** | `STM6601CM2DDM6F`（P1 已定）；PGTH、PG 线与、`MCU_INT` 已改（P2 / P3 / §3） |
| 02 数字电源 | **可画** | ~~`ADS7953` 外部基准未选；通道表过时~~ 10-08 闭合（§3.1） |
| 03 射频 / 时钟电源 | **可画** | 反馈电阻现算（§3.5） |
| 04 时钟 | **可画**（10-08 第二轮） | ~~D2、D3~~ 已闭合；`AD9528` 输出分配表边画边定（§3.2） |
| 05 MPSoC 电源球 / 配置 | **可画** | 去耦照 UG583 表抄（已入库） |
| 06 PS MIO | **可画** | I2C0 挂载表漏 MCU（§3.4，文字修正） |
| 07 LPDDR4 | **可画** | — |
| 08 GTH / GTR | **可画** | 按逐球表收发各 4 lane（§3.3） |
| 09 ADRV9009 数字 | **可画**（10-08 第三轮） | ~~D1~~ 已闭合；`RF_EN` 前三态 / CS 上拉轨按 `io-interface-audit` §3 #12 |
| 10 ADRV9009 射频 | **可画** | π 匹配按 DNP 占位；天线频段仍待用户（不影响原理图） |
| 11 GNSS | **可画** | PPS 进 `AD9545` 一路按 D2 分压（已写入锁料） |
| 12 HMI | **可画**（10-08 QSPI 脚位闭合） | 按 `amoled-power-sgm3833` §3.1 接（§3.6） |
| 13 存储 / M.2 / B2B | **可画** | B2B 精确脚号画时排（连接器文档 §2.1 已授权） |
| 14 机械 | **可画** | 壳体 RF 口坐标、板框仍待用户（影响 PCB，不影响原理图） |

## 2. 电气缺陷（画图前必须改）

### D1 `AD9528` SPI / 控制脚 3.3 V 直连 1.8 V HP bank 65

- 手册 Rev. G Table 16/17：`AD9528` 由 3.3 V 供电，**SDO / SDIO 输出高 3.11 V、STATUS0/1 输出高 3 V**；SCLK / SDIO 输入 VIH **1.76 V**（Table 15：RESET / REF_SEL / SYSREF_REQ VIH 1.3 V）。
- 逐球表：`spi_clk` / `spi_mosi` / `spi_miso` 为 9009 与 `AD9528` **共享**，`spi_csn_ad9528`、`ad9528_reset_b`、`ad9528_sysref_req`、`ad9528_status0/1` 全部 LVCMOS18 直连 bank 65。
- 后果：3 V 输出进 HP bank（输入上限 VCCO + 0.55 V ≈ 2.35 V）**超额定**，并经共享 MISO 顶到 9009 的 1.8 V SDO；1.8 V 驱动 SCLK 对 1.76 V 门限几乎没有余量。
- ADI 样板做法（`adrv9009-w-pcbz-sample-circuit-analysis` §8）：`ADG3304` 1.8 ↔ 3.3 V 电平转换 + `NC7WV125` 三态缓冲合并 `SPI_DOUT_DUT` / `SPI_DOUT_9528`。
- **✅ 10-08 第三轮闭合**：`SN74AXC4T774RSVR` ×2（VCCA 1.8V_DIG / VCCB 3P3V_CLK1，逐位 DIR，OE̅ 接地）+ `74LVC1G125GW,125`（OE̅ = `spi_csn_ad9528`，SDO 不选中时高阻）合并到共享 `spi_miso`；SP0 / SP1 在 3.3 V 侧 10 kΩ 下拉（SPI 模式）。详见 `small-parts-lock` §4.1。
- **改法（原文）**：在 `AD9528` 侧加 8 位电平转换。FPGA → 9528：SCLK、MOSI、CS、RESET_B、SYSREF_REQ（5 根）；9528 → FPGA：SDO、STATUS0、STATUS1（3 根）。SDO 两种处理任选：(a) 给 `AD9528` 单独一根 MISO（bank 65 尚空 7 根），(b) 转换器 OE 跟 CS，保证不选中时高阻。候选（待 `$qualify-pcba-sourcing` 锁）：TI `SN74AXC4T774` ×2（逐位方向 + OE，0.65–3.6 V）。STATUS0/SP0、STATUS1/SP1 的上电 strap 电阻放 3.3 V 侧。

### D2 GNSS PPS 3.3 V 直进 `AD9545` 参考输入

- `small-parts-lock` §5：`SN74LVC2G17DCKR` VCC = 3.3V_DIG，输出同时进 HD 44 和 `AD9545`。
- `AD9545` Rev. C Table 32：REFA / REFAA / REFB / REFBB 绝对最大 **VDD + 0.5 V = 2.3 V**（VDD 1.8 V）；Table 6 单端 1.8 V CMOS 模式 VIH **1.17–2.07 V**。
- **改法**：`AD9545` 支路加电阻分压，例如 1.00 kΩ 串联 + 820 Ω 到地 → 3.3 × 820 / 1820 ≈ **1.49 V**（输入阻抗 30 kΩ 可忽略），寄存器设 1.8 V CMOS 单端；HD 44 支路不变。戴维南源阻约 450 Ω，对 1 PPS 边沿（要求 > 8 V/µs）无影响。
- **✅ 10-08 闭合**：写入 `small-parts-lock` §4。分压后接 **REFB（脚 38）**，REFBB（脚 39）悬空——手册脚功能表：单端输入时不用的互补脚无需连接。REFA / REFAA 留给铷钟差分（D3）。

### D3 铷钟 10 MHz 输入幅度超 `AD9545` 工作范围

- 现接法：SSMP → 49.9 Ω 端接 → 0.1 µF → 100 Ω → `BAT54S` 钳到 1.8 V / GND → REF（单端交流耦合）。
- `AD9545` Table 6 单端交流耦合：幅度 **360–1200 mV p-p**，任一脚瞬时 ≤ **1.3 V**。规格书写的输入范围 0 ～ +13 dBm 对应 0.63–2.83 V p-p；`BAT54S` 钳位只保住绝对最大（约 2.1 V，+20 dBm 误插时接近 2.3 V 上限），**工作规格仍超**。
- **改法（二选一，画 04 页前定）**：(a) 改差分交流耦合模式（350–2100 mV p-p，15.6 dB 窗口）：1:1 巴伦 + 约 3 dB π 衰减，0 dBm → 0.45 V p-p、+13 dBm → 2.0 V p-p，均在窗口内，钳位保留作误插保护；(b) 保持单端：固定约 6 dB 衰减 + 钳位改到约 1.2 V 偏置点，并把壳体口的标称输入改为 +3 ～ +13 dBm。推荐 (a)。
- **✅ 10-08 闭合（用户选 (a)）**：
  - 链路：SSMP → π 衰减 **294 Ω / 17.4 Ω / 294 Ω**（3.0 dB）→ Mini-Circuits **`ADT1-1+`**（1:1，50 Ω，0.15–400 MHz；初级脚 3 带点 / 脚 1 地，次级脚 4 带点 / 脚 6）→ **49.9 Ω 0603** 跨接次级 → 每腿 0.1 µF + 100 Ω + `BAT54S`（钳 1.8 V / GND，数量 1 → 2）→ **REFA（47）/ REFAA（46）**，寄存器设差分交流耦合。
  - 电平：0 dBm → 引脚约 0.43 V p-p，+13 dBm → 约 1.94 V p-p（巴伦 10 MHz 插损约 0.3 dB 已计），在 350–2100 mV p-p 内；0 dBm 时压摆率约 13.5 V/µs > 4.1 V/µs。
  - +20 dBm 误插：端接电阻约 50 mW（所以用 0603），巴伦额定 0.25 W，单脚 ±1.1 V 由 `BAT54S` 钳在绝对最大之内。
  - 货源：`ADT1-1+` 嘉立创 C2683432 仅 129 片（样机够，量产要备货）；同封装备选 `ADT1-1WT+`（C6835853，75 Ω，次级脚位不同，换料要改阻值与次级接法）。符号用 KiCad 官方 `Transformer:ADT1-1`，封装 `RF_Mini-Circuits:Mini-Circuits_CD542_H2.84mm`，已对手册焊盘图核过。

## 3. 定义缺口（可边画边补）

### 3.1 `ADS7953` 外部基准与通道表

- 手册：`ADS7953` **无内部基准**，REFP 必须外接；+VA = 3.3 V 时 Range 2（0–2×Vref）要求 2×Vref ≤ +VA，2.5 V 基准下只能用 **Range 1（0–2.5 V）**。
- 文档里**没有选基准源**（候选：TI `REF5025`、`REF3025` 一类 2.5 V 串联基准，待锁）。
- `power-architecture` §4 通道表过时：ch2 `5V_RF`、ch3 `5V_CLK` 已不存在（改 `2V1_PRE` / `3V6_PRE`，见 `power-budget` §5.2），`3V3_SSD` 未列；ch8 3.3 V 写“直连”，在 Range 1 下须分压。ch15 已改 `ILM`（0.121 V/A），正确。
- **✅ 10-08 闭合**：
  - 基准锁 TI **`REF3425IDBVR`**（C187836，25 608 库存，2.5 V ±0.05 %，6 ppm/°C，SOT-23-6）。选它不选 `REF5025`：精度高一倍、封装小；`ADS7953` 要求 REFP 处 10 µF，`REF3425` 稳定负载电容 0.1–10 µF，手册曲线就在 10 µF 下测。`REF5025AIDR`（C11341）作缺货备选。
  - 接法：IN 由 3.3V_DIG 经 10 Ω + 1 µF 滤波，EN 接 IN，OUT_F / OUT_S 在 REFP 汇合、GND_F / GND_S 在 REFM 汇合；REFP 10 µF 0603 + 0.1 µF。
  - 通道表按现行电源树重排，固定 Range 1：VIN 100 k / 14.3 k，5V_DIG 15.0 k / 10.0 k，3V6_PRE 与三条 3.3 V 轨 10.0 k / 10.0 k，其余直连（串 1.00 kΩ）+ 每路 100 nF。完整表见 `power-architecture` §4。
  - 项目库新增符号 `pascal:REF3425IDBVR`（手册 Table 5-1 p4），库内符号 33 → 34。

### 3.2 时钟芯片引脚级分配

- `AD9528` 14 路输出：本板只有框架级“4 路 LVDS”，没有落到 OUTn。参考 ADI 样板（OUT1/3 → DEV_CLK，OUT5/7/8 → SYSREF 系列，OUT12/13 → FPGA_REF_CLK）与 ZU11EG 参考表，画 04 页时定：DEV_CLK、9009 SYSREF、FPGA SYSREF（`adrv9009_sysref` L3/L2）、GTH `MGTREFCLK0`（Y6/Y5，AC 耦合），`MGTREFCLK1`（V6/V5）是否接第二路由 `pl-bank-plan` §8 第 2 条定。注意 OUT0–3、OUT12/13 才支持 1.25 GHz。
- `AD9545` 30.72 MHz 输出 → `AD9528` REFA：已知“差分”（`unlocked-items-audit` 第 48 行），哪一路 OUT、AC 耦合与偏置未写。
- `AD9528` REFB 旁路的不用时端接仍 `[待定]`（规格书 §4.16.2）。
- ~~`AD9545` M4–M6 上电 strap（I²C 模式 + 地址）未给阻值~~ ✅ 10-08：M0–M3、M5 100 kΩ 到地，M4 4.7 kΩ 到 1.8V_DIG，M6 不接（内部 10 kΩ 上拉）→ I²C 0x4A；VDDIO 接 1.8V_DIG 无先后要求（`io-interface-audit` §4）。

### 3.3 JESD lane 数文档冲突

- 旧文档（`minimum-system-hardware-framework` §5、`xazu4ev-min-system-feasibility` §4、规格书 §2.1）写“4 lane（2TX + 2RX）”。
- 逐球表 v3（10-07，Vivado DRC 0 违例）把 9009 `SERDOUTA–D` → GTH RX0–3、`SERDINA–D` ← TX0–3 **全部接上**，XDC 里也有 `rx_os_sync`。一个 GTH Quad 本来就是 4 发 4 收，旧文档的限制不成立。
- 原理图按逐球表 **收发各 4 对**连接；实际用几条由固件 JESD profile 决定。规格书 §2.1 已同步改写。

### 3.4 I²C 地址汇总（PS I2C0，1.8 V，2.2 kΩ 上拉）

| 器件 | 7 位地址 | 依据 |
|---|---|---|
| 监管 MCU `STM32G071` 应用 / 系统 bootloader | 0x30 / 0x51 | `supervisor-mcu` §3（`ps-mio-plan` §1 挂载表漏列，已补） |
| `SHT40-AD1F` | 0x44 | `sensor-selection` |
| `AD9545` | **0x4A**（M4 = 1 经 4.7 kΩ、M5 = 0 经 100 kΩ、M6 = 1 靠内部 10 kΩ；10-08 核定） | `sensor-selection` §3、`io-interface-audit` §4 |
| `TMP1075` ×3 | 0x4C–0x4F 中取 3 个 | 规格书 §13 |
| `RV-3028-C7`（经 `PCA9306` 到 3.0 V 域） | 0x52 | `rtc-rv3028` |

无冲突。`TPS65400` PMBus 不接（VIH 2.1 V，也接不了 1.8 V 总线），SDA / SCL / I2CADDR 按手册处理未用脚；两颗 `TPS25730D` 只挂 MCU 自己的总线。

### 3.5 稳压器反馈电阻

输出电压、电感、输出电容均已锁；分压电阻只有 `MPM3860`（10.0 k / 24.0 k）算过。其余 `TPS82085` ×7、`TPS62913` ×3、`TPS62916`、`TPS65400` ×4、`NCV59744` ×6（10-08 由 `NCV59748` 改）共 21 路在画 02 / 03 页时按手册公式算，E96 取值后回填 `power-budget` §6。

### 3.6 屏 QSPI 脚位

- 库内 `RM67162.pdf`（Raydium v0.4，2015）IM[1:0] 只有 3 线 SPI / 4 线 SPI / 16-bit SPI / 8080，**没有 QSPI**；模组规格书 `QT18-1D91B-20P` 只写“支持 QSPI”，脚表只给 4 线 SPI 和 8080。
- 需向模组厂（深圳秦唐盛世）要 QSPI 接线表（D0–D3 落在 SDI / SDO / DB0–DB3 哪几脚，IM 取值）。
- ~~原理图先按手册完整描述的 4 线 SPI（IM = 01：CS、SCL、SDI、SDO、DCX）接，DB0–DB3 经 0 Ω 引到 bank 64 已留的 QSPI 脚~~（“D0–D3 = DB0–DB3”的设想不对）。
- **✅ 10-08 闭合**：模组规格书 `QT18-1D91B-20P` 给了 R6–R9 接口选择表（QSPI = IM1 1 / IM0 0），数据线脚位按同一面板的 LilyGO T-Display-S3 AMOLED 量产原理图定：**D0 = RD_SDI（14）、D1 = DCX_RS（15）、SCK = WRX_SCL（16）、CS（17）、D2 = DB0（18）、D3 = DB1（19）**，DB2–DB7 悬空。回退 4 线 SPI 只改 IM 电阻。RM67162 V0.0 手册 T<sub>SCYC</sub>(W) ≥ 20 ns → SCL ≤ 50 MHz，60 Hz 全屏需 31 MHz。详见 `amoled-power-sgm3833` §3.1。

## 4. 已复核为闭合（抽查）

- **符号 / 封装**：BOM 75 项全部有符号——项目库 33 个（10-08 第二轮后 34 个）+ KiCad 官方。脚本报“缺”的 3 颗是官方名带后缀（`TVS2200DRV`、`TPD2E2U06DRL`），`TPD1E10B06` 用 `Device:D_TVS`。
- **监管 MCU**：DS12232 本次入库（Rev 5，`docs/datasheet/STM32G071/`），WLCSP-25 的 25 个球与 KiCad `STM32G071EBYx` 逐一一致。替代引脚排列只涉及 28 / 32 脚封装。
- **备选 MCU 的 1.7 V 问题**只针对 F411，不影响 G071。
- **OCXO → XOA 衰减**：0.34–1.16 V，满足 Table 5 瞬时 ≤ 1.2 V。
- **电源时序**：`power-sequence` 的 EN / PG 链完整（**10-08 第三轮推翻**：ENSW3 线与死锁、eFuse PGTH 未接，已改，见 `io-interface-audit` P2 / P3）；`VCC_PSBATT` 规格书 §4.13 已定。
- **ADS7953 ch15**：`ILM` 直接进 ch15，取消分流放大器；`ADS7953` 在 HD 44（VBD 3.3 V），电平匹配。
- **其他接口**：屏 `SWIRE` 门限（CTRL VH 1.2 V）、F9P 接口、TF 电平转换、Type-C / PD strap、风扇 4 线均已闭合；B2B 分组表与 GTR3 引出已闭合。

## 5. 手册缺口

| 缺 | 影响 | 处置 |
|---|---|---|
| UG1085（ZU+ TRM） | `VCC_PSBATT`、`PS_MGTREFCLK` 耦合等条目引用它 | 建议入库 `docs/datasheet/MPSOC/` |
| `TC2050` 焊盘图、Molex `105314-1204` / `53261-0471` 图纸 | 10-08 全部入库并核对（`105314` 定位孔已修正，见 `footprint-audit-2026-10-08.md`） | 已闭合 |
| 晶体 `S3225000081040`、晶振 `OT322524MJBA4SL`、磁珠三款、`BAT54S` / `BAT54J` | 用官方封装，手册存档 | 可选 |
| `LIS2MDL`（DNP） | 首版不贴 | 可选 |
| ~~`RM67162` 新版 / 模组 QSPI 接线表~~ | §3.6 | ✅ 10-08 用 LilyGO 同面板原理图 + RM67162 V0.0 手册闭合（V0.0 带 Raydium 保密声明，不入库，只记链接） |

## 6. 门禁

| Gate | 状态 |
|---|---|
| BOM × 符号 × 手册覆盖 | PASS（手册缺口见 §5，均非阻塞） |
| 跨电压域接口逐项核对 | ~~FAIL → 3 项待改~~ ~~FAIL → 1 项待改~~ **PASS（改法已定）**：D1–D3 闭合；全芯片复查的 17 项缺陷已回写；`STM6601` 10-08 定 `CM2D` |
| 引脚级定义（MIO / PL 逐球 / B2B / MCU / FPC / TC2050） | PASS，例外 §3.2、§3.6 |
| 无源参数（分压、去耦、端接） | PARTIAL（§3.5，画图时补；§3.1 已闭合） |
| 原理图开画 | **01–14 页可开画**（`STM6601CM2DDM6F` 需代理采购客供） |
