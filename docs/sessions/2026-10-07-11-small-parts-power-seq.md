# 2026-10-07 小器件 / 连接器锁定 + 上电时序

- **日期**：2026-10-07
- **会话**：小器件、连接器与上电时序闭合
- **目标**：关闭 `unlocked-items-audit` §2（小器件）与 §3（连接器），写整板上电时序；`PS_POR_B` 监控器留空。

## 用户指令

> 继续解决上述电源、小器件、连接器与机械件问题，PS_POR_B 监控器先空出后续讨论，33P FPC 座参考 amoled 说明书；DF40 选用广濑浮动式（如 FX23L、FX18 等 0.5 间距接插件）；风扇还在选型中，先预留 4pin 测试点（test point 直径 1mm 焊盘）；屏蔽罩、导热垫、散热片暂不考虑

## 决策与约束

### 小器件（[`small-parts-lock-2026-10-07.md`](../specs/small-parts-lock-2026-10-07.md)）

- **01 页**：取消分立 OVP / UVLO / OCP 比较器和分流放大器，改用 `TPS259474L` 内置功能。
  - OVLO 分压 2.49 MΩ / 196 kΩ，16.4 V 动作。
  - EN/UVLO 分压 1.00 MΩ / 174 kΩ，8.1 V 开启；经 `BAT54J,115` 与 STM6601 的 EN 线与。
  - ILM 经 1 kΩ 进 ADS7953 ch15，0.121 V/A。
- **LDO**：
  - `VCC_PSPLL` 用 `TPS72012QDRVRQ1`，BIAS 必须接 5V_DIG（规则 VIN ≤ VBIAS）。
  - F9P 用 `LP5907MFX-3.0/NOPB`。
  - RTC 用 `TPS70930QDBVRQ1`，I²C 转换用 `PCA9306DCUR`。
- **电感与开关频率**：
  - `TPS65400` 的 f<sub>SW</sub> 由 500 kHz 改为 **400 kHz**（受 t<sub>ON(min)</sub> 150 ns 限制）。SW1/2 用 6.8 µH（用户库存 `IHLP2525CZER6R8M01`），SW3/4 用 10 µH。
  - `TPS62913` 用 `74438356022`；2V1 预轨改 1 MHz。
  - `TPS62916` 用 `XGL4020-102MEC`。
  - `SGM3833` 用 `DFE322520FD-4R7M` ×2 + `LQH3NPN100MMEL`。
- **电平转换与 MOSFET**：
  - `SN74LVC1T45DBVR` ×3（F9P UART 两向 + SK6805）。
  - `SN74LVC2G17DCKR`（TIMEPULSE 缓冲）。
  - `Si2302CDS` ×4 / `SI2301CDS` ×1。BSS138 不用（阈值太高）。
- **时钟**：
  - 9FGV0241 晶体 `S3225000081040`。
  - USB3320 改用 24 MHz 有源晶振 `OT322524MJBA4SL`。
  - AD9545 订货号 `AD9545BCPZ`。
  - OCXO 衰减 1.50 kΩ / 560 Ω。
  - 铷钟输入：49.9 Ω 端接 + `BAT54S` 钳位。
- **9009 铁氧体**（按 ADI 样板 BOM + IPC-356 网表映射）：
  - DIG / ANLG 用 `BLM31KN121SN1L`。样板 DIG 位的 470 Ω 磁珠 DCR 压降太大，弃用。
  - SER 用 `FBMJ2125HS420-T`，VDDA_3P3 用 `BLM18KG471SN1D`。
- **GNSS**：
  - 天线馈电 `TPS2552DBVR-1`（RILIM 210 kΩ）；射频座 ESD `PESD5V0F1BL`；SAW 位改为 π 型预留。
  - 备份电芯用第二颗 `ML414H`（客供）。
- **ESD**：按键 `TPD1E10B06DPYR` ×3。按键维持 3 颗：电源 / 用户 / 复位。TF 卡和主射频口不加 ESD。

### 连接器（[`connectors-fpc-b2b-fan-2026-10-07.md`](../specs/connectors-fpc-b2b-fan-2026-10-07.md)）

- **屏 33P 座**：Hirose `FH26W-33S-0.3SHW(60)`（C424654）。
  - 0.3 mm 交错双排，配 0.2 mm FPC。面板 FPC 宽 10.2 mm，与手册推荐值一致。
  - 每触点额定 0.2 A；ELVDD、ELVSS 各占 2 脚。
  - 用 KiCad 官方封装 + STEP。
- **扩展 B2B**：DF40 改为 Hirose FX23L 浮动式。
  - 主板 `FX23L-100S-0.5SV`，扩展板 `FX23L-100P-0.5SV8`，堆叠 8 mm。
  - 浮动 ±0.6 mm；4 路电源触点，每路 3 A，分配为 SYS ×2、3.3V_DIG、5V_DIG。
  - 100 个信号触点 = 76 I/O + 2 VCCO + 22 GND。
  - 选 FX23L 而不选 FX18：FX18 没有独立电源触点。
  - 嘉立创无货；封装需自建。
- **风扇**：留 4 个 `TestPoint_Pad_D1.0mm`（GND / FAN_5V / TACH / PWM）。FAN_5V 由 `TPS22918` 开关，PWM 用 `Si2302CDS` 开漏驱动。
- **屏蔽罩、导热垫、散热片**：本轮不考虑。

### 上电时序（[`power-sequence-2026-10-07.md`](../specs/power-sequence-2026-10-07.md)）

- **纯硬件 EN / PG 链**，不改 `TPS65400` 的 PMBus 配置。
- **启动顺序**：
  1. SYS_PG 拉起 CE，SW1 输出 5V_DIG。
  2. 5V_DIG 起来后，PSINTLP 与 VCCINT 一起上电。
  3. 两路 PG 再分别拉起 FPD 和 PL 的各路电源。
  4. PG#6、PG#7、PG#4 三路线与，接 ENSW3，输出 1.8V_DIG。
  5. 1.8V_DIG 经分压同时接 ENSW2 和 ENSW4，输出 1.1 V 与 3.3 V。
  6. 预轨和 OCXO 由 SYS_PG 提前启动；RF 域由 `RF_EN` 控制，1P3 先上，其余轨跟随它的 PG。
- **查手册得到的硬约束**：
  - `TPS65400` 的 ENSWx 绝对最大值为 VDDD 与 3.6 V 中较低者；CE 为 3.6 V。
  - `MPM3860` 的 PG 绝对最大值 **4 V**。
  - `TPS82085` 在 VIN < UVLO 时 PG 主动拉低，VIN ≤ 0.5 V 时才高阻。
  - 因此所有 PG 统一上拉到 5V_DIG 分压出的 `PG_PU`（3.0 V）。
- **`PS_POR_B`**：监控器待议；原理图先留网络、上拉位和测试点。

## 文件

**新增**：
- `docs/specs/small-parts-lock-2026-10-07.md`
- `docs/specs/connectors-fpc-b2b-fan-2026-10-07.md`
- `docs/specs/power-sequence-2026-10-07.md`
- `docs/datasheet/` 下 12 个手册目录（PDF 走 LFS），各附 README：FX23L、FH26W、TPS72012、LP5907、PCA9306、SN74LVC1T45、SN74LVC2G17、TPS2552、TPD1E10B06、PESD5V0F1BL、Si2302CDS、SI2301CDS

**修改**：
- `unlocked-items-audit-2026-10-07.md`：§0 / §1 / §2 / §3 / §6 / §8
- `current-bom-min-system-map.md`
- `handheld-terminal-min-system.md`：现行值速查表加 6 行
- `power-budget-2026-09-25.md`：f<sub>SW</sub>、LDO 料号
- `passive-cap-policy-2026-10-07.md`：§4.1
- `amoled-power-sgm3833-2026-09-25.md`：§5
- `schematic-readiness-2026-10-01.md`
- `kicad-library-readiness-2026-10-01.md`：E 档
- `docs/specs/README.md`、`docs/CATALOG.md`、`docs/datasheet/README.md`

## 未决 / 下一步

1. `PS_POR_B` 监控器选型（输入为全部 PS 轨的 PG + `PS_REF_CLK` 稳定）。
2. `FX23L-100S-0.5SV` 封装：按目录推荐焊盘写进 `gen_pascal_lib.py`；3D 模型向 Hirose 申请，并确认授权。
3. FX23L 货源：嘉立创无货，走 Digi-Key / Mouser 或客供。
4. 风扇定型后，把测试点换成连接器；如果风扇内部上拉到 5 V，TACH 线要加钳位。
5. `$qualify-pcba-sourcing` 把本轮新料写进 `sourcing-lock.csv`。
6. 屏 FPC 座的接触面和翻盖方向，画 PCB 时对照 `QT17` Gerber 确认。
