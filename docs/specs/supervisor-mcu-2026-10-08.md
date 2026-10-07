# 监管 MCU 选型与接法（2026-10-08）

> **状态：用户 10-08 确认增加 MCU 作为监管者，并确认型号锁定为 `STM32G071EBY6TR`（不用库存 F411 打样）；LDO `TPS70918DBVR` 随之采用，库存/价格待查。** 要求是尽可能小，优先 WLCSP。定位与边界见 [`external-mcu-eval-2026-10-08.md`](external-mcu-eval-2026-10-08.md) §5a：硬件 EN / PG 链保留，MCU 不驱动各路电源 EN。

## 1. 选型结论

| 项 | 选择 | 依据 |
|---|---|---|
| MCU | **ST `STM32G071EBY6TR`** | WLCSP-25，**2.30 × 2.48 mm**，0.4 mm 节距；1.7–3.6 V；22 GPIO + NRST；**2 路硬件 I²C**（FM+）、4 USART、12 位 ADC、RTC、IWDG；128 KB Flash / 36 KB RAM；−40–85 °C。LCSC **C529344**（10-08 查：LCSC 70 片，JLC 129 片，10+ 约 4.5 美元） |
| 1.8 V 常电 LDO | **TI `TPS70918DBVR`** | 与已锁 `TPS70933` / `TPS70930` 同系列；I<sub>Q</sub> 1 µA，150 mA，SOT-23-5；LCSC **C779346** |
| 编程口 | Tag-Connect **TC2030-NL**（6 脚）：SWDIO / SWCLK / NRST / 1V8_AON / GND | 库存 C1-0014 已有 TC2030 夹具；正面无元件、无丝印 |

### 1.1 落选候选

| 型号 | 原因 |
|---|---|
| TI `MSPM0C1104`（WCSP-8，1.38 mm²） | 只有 6 个 GPIO、1 路 I²C，不够 |
| ST `STM32C011` / `STM32C031`（WLCSP12–24） | 最低供电 2.0 V，不能跑 1.8 V；只有 1 路 I²C |
| ST `STM32G031`（WLCSP18） | I/O 不足 20 个 |
| ST `STM32L031`（WLCSP25） | 只有 1 路 I²C，另一颗 PD 需软件模拟；G071 同尺寸且多一路硬件 I²C |

### 1.2 为什么用 1.8 V 供电

- 要驱动或读取的 `PS_POR_B`、`PS_MODE[3:0]`、PS 的 I2C0 都在 1.8 V 域。若 MCU 用 3.3 V 供电，I²C 输入高门限 0.7 × V<sub>DD</sub> ≈ 2.3 V，读不到 1.8 V 信号。
- PD 芯片的 I²C 高门限为 1.3 V（`TPS25730` 手册），1.8 V 上拉即可。
- 需要更高电压的节点（总开关 EN）用 FT 脚开漏连接。

## 2. 供电

```
VIN ─ TPS70933 ─ 3.3V_ALWAYS ─ TPS70918 ─ 1V8_AON ─ STM32G071（VDD/VDDA）
```

- 只要有任何一路输入（含 PD 隐式 5 V），MCU 就有电。所以插上 5 V-only 或弱适配器时，MCU 也能点灯提示。
- 去耦：VDD/VDDA 球就近放 100 nF + 1 µF（按 ST 手册复核）。

## 3. 引脚分配（WLCSP-25）

| 球 | 引脚 | 网络 | 类型 / 说明 |
|---|---|---|---|
| A1 | PA15 | `FAN_TACH` | FT；TIM2_CH1 输入捕获；10 kΩ 上拉 1V8_AON |
| A2 | PA14-BOOT0 | `MCU_SWCLK` | 到 TC2030 |
| A3 | PB5 | `PD2_SDA` | FT；C2 口 PD，软件 I²C；2.2 kΩ 上拉 1V8_AON |
| A4 | PB7 | `PS_I2C0_SDA` | I2C1_SDA；MCU 作为从机挂在 PS 的 I2C0 上 |
| A5 | PC14 | `EN_SYS_N` | FT，开漏；与 `STM6601` EN 线与，拉低即禁止 `TPS259474L` |
| B1 | PA12 | `PD1_SDA` | I2C2_SDA；C1 口 PD |
| B2 | PA13 | `MCU_SWDIO` | 到 TC2030 |
| B3 | PB6 | `PS_I2C0_SCL` | I2C1_SCL |
| B4 | PB8 | `PD2_SCL` | 软件 I²C |
| B5 | PC15 | `MCU_LED` | 状态灯（适配器不足 / 故障闪码） |
| C1 | PA11 | `PD1_SCL` | I2C2_SCL |
| C2 | PA6 | `FAN_PWM` | TIM3_CH1，驱动 `Si2302CDS` 栅极（见 §6） |
| C3 | PA3 | `VIN_SENSE` | ADC_IN3；VIN 分压，15 V 输入时 ≤ 1.5 V |
| C4 | PA0 | `PWR_KEY` | WKUP1；与 `STM6601` 共用按键 |
| C5 | VDD/VDDA | 1V8_AON | |
| D1 | PA8 | `MCU_INT` | 到 PS GPIO（MIO / PL 待分配）；复位时带 UCPD 弱下拉，无影响 |
| D2 | PA7 | `PS_MODE3` | 见 §4 |
| D3 | PA4 | `PS_MODE2` | TT 脚（≤ 3.6 V），1.8 V 域可用 |
| D4 | PA1 | `PS_POR_B` | 开漏，与电压监控器线与 |
| D5 | VSS | GND | |
| E1 | PB1 | `PS_MODE1` | |
| E2 | PB0 | `PS_MODE0` | |
| E3 | PA5 | `PS_PG` | TT；监控器输出（PS 侧全部轨好）作输入 |
| E4 | PA2 | `FAN_EN` | 接 `TPS22918` ON |
| E5 | PF2-NRST | `MCU_NRST` | 到 TC2030 |

- 两颗 PD 地址都是 0x21：C1 走硬件 I2C2，C2 走软件 I²C，互不冲突。
- MCU 在 PS I2C0 上的从机地址待定，要避开 SHT40 0x44、TMP1075 / AD9545 所在的 0x48–0x4F 段、RV-3028 0x52（画图时按实际地址表复核）。
- 20 个 GPIO 全部用完。若以后要加功能，可把 `MCU_LED` 或 `FAN_EN` 让出来。

## 4. `PS_MODE`（10-08 用户确认：MCU 取代拨码）

- **已确认取消 `CVS-04TB` 拨码**（本体 5.0 × 6.1 mm，比 MCU 还大）。编码与进入方式见 `boot-mode-bank503` §2。
- 4 根 MODE 线用电阻固定默认 **QSPI32（0010）**：MODE1 接 4.7 kΩ 上拉到 `VCCO_PSIO3`，MODE0 / 2 / 3 接 4.7 kΩ 下拉。MCU 不动作时引脚高阻，以电阻默认值启动。
- 需要时 MCU 推挽覆盖：
  - **SD1-LS（1110）救砖**：插电时按住电源键超过 5 s；
  - **JTAG（0000）**：PS 通过 I²C 下发"下次启动模式"。
- MCU 只在 `PS_PG` 为高（PS 轨已上电）时才把 MODE 驱动为高，避免向未上电的 bank 503 倒灌。
- 另有 USB0 DFU（0111）：插电时按住电源键超过 10 s 进入。

## 5. `PS_POR_B` 与上电流程

1. VIN 到来，MCU 上电后立即拉低 `EN_SYS_N`。
2. MCU 读 PD1 / PD2 的 0x34 / 0x35（合约电压、电流、Mismatch 位），并读 `VIN_SENSE`。
   - 功率足够：释放 `EN_SYS_N`，交给 `STM6601` 按键开机。
   - 功率不足：保持关断，`MCU_LED` 闪码提示。
3. 硬件 EN / PG 链按 `power-sequence` 顺序上电。
4. 电压监控器检测 1.1 V 并延时后释放；MCU 与之线与，可额外推迟 `PS_POR_B` 或在看门狗超时时拉低。
5. PS 启动后通过 I²C 读取 MCU 记录的合约与档位，作为 FSBL 判档依据；不再需要 PS 自己读 PD。
6. **MCU 空片或固件失效时**，所有输出高阻：`EN_SYS_N` 不拉、MODE 取电阻默认、`PS_POR_B` 由监控器决定，行为等同无 MCU 方案。首板 bring-up 不依赖 MCU 固件。

## 6. 待核 / 待定

- [ ] `Si2302CDS` 栅极由 1.8 V 驱动的导通电阻（手册按 2.5 V 标称）；不够就改为 1.8 V 下有标称值的 MOSFET。
- [x] `TPS259474L` EN 节点：分压 1.00 MΩ / 174 kΩ，15 V 输入时为 2.22 V，16.4 V（OVLO）时为 2.43 V。PC14 为 FT 脚，且 MCU 与 VIN 同时有电，可承受。
- [ ] ST AN2606：G07x 系统 bootloader 是否支持 I2C1（PB6/PB7）。若支持，PS 可经 I2C0 在线升级 MCU 固件。
- [ ] PD `VIN_3V3` 接 3.3V_ALWAYS（`external-mcu-eval` §4）。
- [ ] 电压监控器型号（`TPS3808G01` 一类）。
- [x] 用户 10-08 确认：MCU 取代拨码（§4）。

## 7. 替代型号评估（用户 10-08 提出）

| 项 | **`STM32G071EBY6TR`（10-08 锁定）** | `STM32F411CEY6TR` | `STM32L496VGY6TR` |
|---|---|---|---|
| 封装 | WLCSP-25，2.30 × 2.48 mm（5.7 mm²） | WLCSP-49，2.999 × 3.185 mm（9.6 mm²，1.7 倍） | WLCSP-100，4.62 × 4.14 mm（19.1 mm²，3.4 倍） |
| 内圈球数（0.4 mm 节距，需微孔扇出） | 9 | 25 | 64 |
| 供电下限 | 1.7 V，内部复位可用 | **内部复位只保证 1.8–3.6 V**，POR 上升门限最高 1.80 V；1.8 V ±2 % LDO 最低 1.764 V，**可能起不来**。要用 1.7 V 就得 `PDR_ON` 接地 + 外部电压监控器接 NRST（DS10314 §3.15） | 1.71 V |
| 其他外围 | 只要去耦 | 另需 `VCAP_1` 4.7 µF 低 ESR 电容；`VBAT` 接 VDD | 去耦较多（多组 VDD） |
| GPIO / 硬件 I²C | 22 / 2（C2 口 PD 用软件 I²C） | 36 / 3（两颗 PD 都能走硬件 I²C） | 83 / 4（远超需要） |
| 待机电流 | Stop 数 µA | Stop 9–42 µA（典型） | 极低 |
| 货源 | LCSC C529344：70 片；JLC 129 片 | **库存 C1-0093 有 10 片**（"进口原装"），LCSC 未查；WLCSP 交 JLC 代贴有损耗风险 | 库存无；LCSC 未见 |
| 结论 | **首选** | **可以替代，但有条件**：加外部监控器（或改 1.85 V 以上供电，但 1.8 V 域接口会失配），多一个 VCAP，面积大 70 %，扇出更难。适合用库存料打样 | **不建议**：面积 3.4 倍，100 球扇出成本高，性能远超需求，且无货 |

- F411 若用于打样：`PDR_ON` 接 GND，NRST 接一颗 1.7 V 门限的电压监控器（与 `PS_POR_B` 监控器同系列可共料）。其余引脚可按 §3 的信号清单重新分配，固件不通用（F4 与 G0 外设寄存器不同，HAL 层可移植）。
- 两颗都是 ST，所以 SWD / TC2030 编程口、1V8_AON 供电、对外信号定义不变。
- [ ] 风扇由 HD bank 44 改到 MCU 后，`connectors-fpc-b2b-fan` §3 与 `pl-bank-plan` 要释放 3 根 HD 脚。
