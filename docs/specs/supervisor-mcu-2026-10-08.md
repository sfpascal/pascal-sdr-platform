# 监管 MCU 选型与接法（2026-10-08）

> **10-08 接口审计更正（[`io-interface-audit-2026-10-08.md`](io-interface-audit-2026-10-08.md) §3 #2、§4）**：
> - `MCU_INT`（PA8 → MIO26）**改开漏、低有效**：10 kΩ 上拉到 **1.8V_DIG**，取消 4.7 kΩ 下拉。原推挽方案在 PS 断电时由常电 1V8_AON 推高 MIO26，违反 DS925 V<sub>IN</sub> ≤ VCCO + 0.55 V。PMU 唤醒极性改低有效。
> - `VIN_SENSE`：**2.00 MΩ / 200 kΩ + 100 nF**（16.4 V → 1.49 V，常耗 7 µA）。
> - PS I2C0 上拉在 1.8V_DIG；`PS_PG` 低时 MCU 固件关闭 I2C1 从机，不把总线低电平当故障。
> - 风扇 TACH 若风扇内部有 5 V 上拉，经 PA15（FT）不损坏 MCU 但会向 1V8_AON 灌电流——首板测量，必要时串 10 kΩ。

> **状态：用户 10-08 确认增加 MCU 作为监管者，并确认型号锁定为 `STM32G071EBY6TR`（不用库存 F411 打样）；LDO `TPS70918DBVR` 随之采用（10-08 查：JLC C779346 357 片，10+ 约 1.04 美元）。10-08 完成引脚核验，§3 改了 3 处（`PWR_KEY` / `MCU_LED` 互换、`PS_POR_B` 改为驱动监控器 MR、`PS_PG` 改为 1.8V_DIG 检测），`PS_POR_B` 监控器锁 `TPS3808G01DBVR`（§5）。** 要求是尽可能小，优先 WLCSP。定位与边界见 [`external-mcu-eval-2026-10-08.md`](external-mcu-eval-2026-10-08.md) §5a：硬件 EN / PG 链保留，MCU 不驱动各路电源 EN。

## 1. 选型结论

| 项 | 选择 | 依据 |
|---|---|---|
| MCU | **ST `STM32G071EBY6TR`** | WLCSP-25，**2.30 × 2.48 mm**，0.4 mm 节距；1.7–3.6 V；22 GPIO + NRST；**2 路硬件 I²C**（FM+）、4 USART、12 位 ADC、RTC、IWDG；128 KB Flash / 36 KB RAM；−40–85 °C。LCSC **C529344**（10-08 查：LCSC 70 片，JLC 129 片，10+ 约 4.5 美元） |
| 1.8 V 常电 LDO | **TI `TPS70918DBVR`** | 与已锁 `TPS70933` / `TPS70930` 同系列；I<sub>Q</sub> 1 µA，150 mA，SOT-23-5；LCSC **C779346** |
| `PS_POR_B` 监控器 | **TI `TPS3808G01DBVR`** | SOT-23-6，可调门限 0.405 V（±2 %），MR 输入，开漏 RESET；LCSC **C19653**（10-08 查：JLC 14 990 片，1+ 约 0.28 美元）；接法见 §5 |
| 编程口 | Tag-Connect **TC2030-NL**（6 脚）：SWDIO / SWCLK / NRST / 1V8_AON / GND | 库存 C1-0014 已有 TC2030 夹具；正面保留仿 TC2050 的闭合丝印围栏与 1 脚标记，围栏在 courtyard 内 |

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

10-08 核验：KiCad 10 自带符号 `MCU_ST_STM32G0:STM32G071EBYx` 与封装 `Package_CSP:ST_WLCSP-25_2.3x2.48mm_Layout5x5_P0.4mm` 的 25 个球与本表逐一一致；I/O 类型按 DS12232 Rev 4 Table 12。

| 球 | 引脚 | 网络 | 类型 / 说明 |
|---|---|---|---|
| A1 | PA15 | `FAN_TACH` | FT；TIM2_CH1 输入捕获；10 kΩ 上拉 1V8_AON |
| A2 | PA14-BOOT0 | `MCU_SWCLK` | 到 TC2030。**10-09**：应用固件启动后复用为 `USART2_TX`（AF1，只发不收）输出状态日志，见 §3.1 |
| A3 | PB5 | `PD2_SDA` | FT；C2 口 PD，软件 I²C；2.2 kΩ 上拉 1V8_AON |
| A4 | PB7 | `PS_I2C0_SDA` | I2C1_SDA；MCU 作为从机挂在 PS 的 I2C0 上 |
| A5 | PC14 | `EN_SYS_N` | FT，开漏；与 `STM6601` EN 线与，拉低即禁止 `TPS259474L`。PC14 经内部电源开关供电，只能灌 3 mA、不能作电流源；此处最大灌 16.4 V / 1 MΩ ≈ 16 µA，满足 |
| B1 | PA12 | `PD1_SDA` | I2C2_SDA（AF6）；C1 口 PD。该球默认即 PA12（SYSCFG 重映射后才是 PA10），固件不要置 `PA12_RMP` |
| B2 | PA13 | `MCU_SWDIO` | 到 TC2030 |
| B3 | PB6 | `PS_I2C0_SCL` | I2C1_SCL |
| B4 | PB8 | `PD2_SCL` | 软件 I²C |
| B5 | PC15 | `PWR_KEY` | **10-08 由 PA0 移来**：纯输入，EXTI 唤醒 Stop；与 `STM6601` `PB` 共用按键（PB 内部上拉到 3.3V_ALWAYS，PC15 为 FT） |
| C1 | PA11 | `PD1_SCL` | I2C2_SCL（AF6）；默认即 PA11，不置 `PA11_RMP` |
| C2 | PA6 | `FAN_PWM` | TIM3_CH1，驱动 `Si2302CDS` 栅极，100 kΩ 下拉（MCU 高阻 = MOSFET 关 = 风扇全速） |
| C3 | PA3 | `VIN_SENSE` | ADC_IN3；VIN 分压，15 V 输入时 ≤ 1.5 V |
| C4 | PA0 | `MCU_LED_R` | **10-08 由 PC15 移来**（PC14/PC15 不能作电流源）：开漏灌电流，LED 阳极接 3.3V_ALWAYS、阴极经限流电阻接本脚（1.8 V 不够红灯压降）；PA0 为 FT，熄灭时承受 3.3 V 无碍。**10-09** 单色灯改红 / 绿双色共阳灯的红色阴极，见 §3.1 |
| C5 | VDD/VDDA | 1V8_AON | |
| D1 | PA8 | `MCU_INT` | 到 PS **MIO26**（PMU GPI0，可唤醒）；**开漏、低有效**，10 kΩ 上拉到 1.8V_DIG，无下拉（见文首 10-08 更正）。复位时 PA8 可能带 UCPD 死电池 R<sub>d</sub>（5.1 kΩ 下拉），会把线拉成有效低，固件启动后须先置 `UCPD1_STROBE`，PMU 在 MCU 启动前应忽略 GPI0 |
| D2 | PA7 | `PS_MODE3` | 见 §4 |
| D3 | PA4 | `PS_MODE2` | TT 脚（≤ 3.6 V），1.8 V 域可用 |
| D4 | PA1 | `POR_MR_N` | **10-08 改**：开漏，接 `TPS3808G01` 的 `MR`（内部 90 kΩ 上拉到 3.3V_ALWAYS，PA1 为 FT）。拉低即强制 `PS_POR_B`，释放后由监控器再保持 20 ms |
| D5 | VSS | GND | |
| E1 | PB1 | `PS_MODE1` | |
| E2 | PB0 | `PS_MODE0` | |
| E3 | PA5 | `PS_PG` | TT（≤ 3.6 V）；**10-08 改**：1.8V_DIG（= `VCCO_PSIO3`、bank 503 供电）经 10 kΩ 串阻接入。为高才允许 MODE 驱动高电平 |
| E4 | PA2 | `MCU_LED_G` | **10-09 由 `FAN_EN` 改**：双色灯绿色阴极，开漏灌电流（PA2 为 FT）。风扇开关 `TPS22918` ON 改接 `SYS_PG`，见 §3.1 |
| E5 | PF2-NRST | `MCU_NRST` | 到 TC2030 |

- 两颗 PD 地址都是 0x21：C1 走硬件 I2C2，C2 走软件 I²C，互不冲突。
- PS I2C0 上的地址：**应用固件 0x30**；系统 bootloader 固定 **0x51**（AN2606 Rev 66 Table 98：G07x 的 I2C1 = PB6/PB7，7 位地址 0b1010001）。两者都不与 SHT40 0x44、AD9545 / TMP1075 0x48–0x4F、RV-3028 0x52 冲突。注：有用户反馈 G03x 实测 bootloader 地址为 0x56，首板上用 `i2cdetect` 确认。
- 20 个 GPIO 全部用完。~~若以后要加功能，可把 `MCU_LED` 或 `FAN_EN` 让出来。~~ 10-09 已让出 `FAN_EN` 给双色灯（§3.1），再加功能只能换 UFQFPN-28 / 32 封装。

### 3.1 状态灯与状态串口（10-09，用户选定）

保持 WLCSP-25，不加料，不换封装：

- **红 / 绿双色 LED**：两个阳极接 3.3V_ALWAYS，红色阴极经限流电阻接 PA0（`MCU_LED_R`），绿色阴极经限流电阻接 PA2（`MCU_LED_G`），低电平点亮，两路同时亮显示黄色，可以显示红、绿、黄三种状态并配合闪码。**每个阴极各串一个电阻**，不能共用阳极电阻（同时亮时红色 V<sub>F</sub> 低，会把电流抢走）。
  - 两脚都是 FT，熄灭时承受 3.3 V 没问题。G0 每脚灌电流额定 ±8 mA，指示灯取 1–2 mA。
  - **10-09 选型（用户要求尽可能小）：`Kingbright APHB1608CGKSURKC`**，1.6 × 0.8 × 0.5 mm，JLC C6506245（10-09 库存 966）。红（Hyper Red）和绿（570 nm 黄绿）都是 AlGaInP，20 mA 时 V<sub>F</sub> 典型 1.95 / 2.1 V、最大 2.5 V，TC<sub>V</sub> −1.9 mV/°C，工作温度 −40～+85 °C。两颗管芯独立四脚：绿 K/A = 1/2，红 K/A = 3/4，正好对应 KiCad `Device:LED_Dual_KAKA`；封装为项目库 `pascal:LED_Kingbright_APHB1608_1.6x0.8mm`（按手册推荐焊盘 0.5 × 0.4 mm，外廓 1.7 × 1.1 mm，KiCad 自带库没有）。
  - 限流电阻初值：绿 680 Ω（约 1.9 mA，约 5 mcd），红 1.5 kΩ（约 0.9 mA）。红色光效约为绿色的 5 倍，阻值取大一些让两色亮度接近，首板目视再调。
  - 没选更小的 1.0 × 1.0 mm RGB（ROHM `SMLP34RGBN1W3` 厚 0.2 mm、NationStar `FC-B1010RGBT-HG` C158099）的原因：它们的绿色是 InGaN，ROHM 手册写 5 mA 时 V<sub>F</sub> 最大 3.3 V，曲线上 1 mA 时典型约 2.7 V，−40 °C 再升约 0.13 V；3.3V_ALWAYS（±2 %，最低约 3.23 V）减去 MCU 输出低电平后，最差批次绿灯可能不亮。NationStar 工作温度只到 −30 °C。面积上 1608 只比 1010 大 0.28 mm²。
  - 备选：`Lite-On LTST-C195KGJRKT`（C125104，库存约 6.4 万，1.6 × 1.5 mm，红 / 黄绿 AlGaInP，−55～+85 °C）。焊盘和引脚定义不同，换料要改封装。丝印 / 导光柱位置随结构定。
  - 建议闪码：绿常亮 = 运行；绿闪 = 等待 PS 启动；黄 = 功率受限档（12 V / 9 V）；红闪 = 功率不足，保持关断；红常亮 = 故障（eFuse / 过温）。最终定义写进 MCU 固件文档。
- **风扇开关**：`TPS22918` ON 由 `FAN_EN` 改接 `SYS_PG`（3.3 V，ON 的 V<sub>IH</sub> ≥ 1.0 V）。系统一上电风扇就供电，转速仍由 `FAN_PWM`（PA6）控制。代价是 MCU 不能单独断开风扇电源：需要停转时把 PWM 设为 0 %，四线风扇在 0 % 下是停转还是低速转取决于型号，选风扇时确认。原 100 kΩ 下拉和 DNP 10 kΩ 上拉取消。
- **状态串口**：应用固件初始化后把 PA14 切到 AF1 = `USART2_TX`，只发不收，电平 1.8 V，经 TC2030 的 SWCLK 焊盘引出（用 1.8 V 电平的 USB 转串口查看，开壳使用）。
  - 烧录 / 调试用 "connect under reset"：复位期间 PA14 回到 SWCLK。需要在线调试时用固件编译开关关闭串口。
  - PA14 兼 BOOT0，选项字节须保持 `nBOOT_SEL` = 1（出厂默认），否则 TX 空闲高电平会在复位时选到 bootloader。首板确认。
  - 开机后的状态 PS 仍通过 I2C0（0x30）读取，串口只用于 PS 启动之前和调试。
- 风扇 TACH 上拉改到 1V8_AON（原接 3.3 V、进 HD bank 44）。

## 4. `PS_MODE`（10-08 用户确认：MCU 取代拨码）

- **已确认取消 `CVS-04TB` 拨码**（本体 5.0 × 6.1 mm，比 MCU 还大）。编码与进入方式见 `boot-mode-bank503` §2。
- 4 根 MODE 线用电阻固定默认 **QSPI32（0010）**：MODE1 接 4.7 kΩ 上拉到 `VCCO_PSIO3`，MODE0 / 2 / 3 接 4.7 kΩ 下拉。MCU 不动作时引脚高阻，以电阻默认值启动。
- 需要时 MCU 推挽覆盖：
  - **SD1-LS（1110）救砖**：插电时按住电源键超过 5 s；
  - **JTAG（0000）**：PS 通过 I²C 下发"下次启动模式"。
- MCU 只在 `PS_PG` 为高（PS 轨已上电）时才把 MODE 驱动为高，避免向未上电的 bank 503 倒灌。
- 另有 USB0 DFU（0111）：插电时按住电源键超过 10 s 进入。

## 5. `PS_POR_B` 与上电流程

### 5.1 监控器接法（10-08 锁定）

```
3.3V_ALWAYS ─ VDD   TPS3808G01DBVR   RESET ─┬─ 10 kΩ ─ 1.8V_DIG
1.1V ─ 140 kΩ ─┬─ SENSE                     └─ PS_POR_B（bank 503）
               100 kΩ ─ GND
MCU PA1 (POR_MR_N, 开漏) ─ MR（内部 90 kΩ 上拉到 VDD）
CT 悬空 = 20 ms（典型）
```

- **监测 1.1 V**：它是 PS 链最后一级（`power-sequence` ⑥，晚于 PSINTLP / PSINTFP / PS_MGTRAVCC / 1.8V_DIG），它好即代表全部 PS 轨已好；20 ms 延时同时覆盖 `PS_REF_CLK`（1.8V_DIG 供电）的起振。
- **门限**：V<sub>IT</sub> = 0.405 × (1 + 140/100) = **0.972 V**（1.1 V 的 88 %）。计入 ±2 % 门限、1 % 电阻与最大 3 % 迟滞，最坏释放点约 1.03 V，低于 1.1 V 轨 −1 % 的 1.089 V；最坏触发点约 0.94 V。
- **VDD 接 3.3V_ALWAYS**：常电，1.8V_DIG / 1.1V 未起时 RESET 已确定为低（V<sub>DD</sub> ≥ 0.8 V 即有效）。
- **上拉 10 kΩ 到 1.8V_DIG**（手册要求 10 kΩ–1 MΩ；原文档写的 4.7 kΩ 改为 10 kΩ）。RESET 开漏可高于 VDD 无关，此处 1.8 V 低于 VDD。
- **MCU 只接 `MR`，不直接接 `PS_POR_B`**：MCU 拉低 MR 即复位 PS，释放后监控器再保持 20 ms，复位脉宽由监控器保证；MCU 空片时 MR 由内部上拉保持高，行为等同无 MCU。

### 5.2 流程

1. VIN 到来，MCU 上电后立即拉低 `EN_SYS_N`。
2. MCU 读 PD1 / PD2 的 0x34 / 0x35（合约电压、电流、Mismatch 位），并读 `VIN_SENSE`。
   - 功率足够：释放 `EN_SYS_N`，交给 `STM6601` 按键开机。
   - 功率不足：保持关断，双色灯红闪提示（10-09 由单色 `MCU_LED` 改，§3.1）。
3. 硬件 EN / PG 链按 `power-sequence` 顺序上电。
4. 监控器检测 1.1 V 并延时 20 ms 后释放 `PS_POR_B`。需要非默认启动模式时，MCU 先在 `PS_PG`（1.8V_DIG）为高后驱动 MODE，再拉低并释放 `POR_MR_N`，让 PS 按新模式重新采样。PS 看门狗超时同样走 `POR_MR_N`。
5. PS 启动后通过 I²C（地址 0x30）读取 MCU 记录的合约与档位，作为 FSBL 判档依据；不再需要 PS 自己读 PD。FSBL 按档位再拉 `SSD_PWR_EN`（MIO27）、`OCXO_EN`（MIO28），见 `power-sequence` §3。
6. MCU 固件升级：PS 经 I2C0 发命令让应用跳转到系统 bootloader（或空片时 Pattern 11 自动进入），再按 AN3155 协议在 0x51 写 Flash；砖了用 TC2030。
7. **MCU 空片或固件失效时**，所有输出高阻：`EN_SYS_N` 不拉、MODE 取电阻默认、`PS_POR_B` 由监控器决定，行为等同无 MCU 方案。首板 bring-up 不依赖 MCU 固件。

## 6. 待核 / 待定

- [x] `Si2302CDS` 1.8 V 栅驱（10-08）：手册 R<sub>DS(on)</sub> 只标到 2.5 V（75 mΩ max），但 V<sub>GS(th)</sub> 最大 0.85 V，1.8 V 有 ≥ 0.95 V 过驱；全板 4 处用途（F9P `RESET_N` / `SAFEBOOT_N`、风扇 PWM 线、`SGM3833` Q2）负载均为 µA–mA 级，传输特性曲线在 V<sub>GS</sub> 1.5 V 时已到安培级。**够用，不换型**。不要拿它在 1.8 V 栅驱下做功率开关。
- [x] WLCSP-25 封装 / 引脚（10-08）：KiCad 库与本表一致；发现并修正 PC15 不能驱动 LED、`PS_POR_B` / `PS_PG` 接法（§3、§5）。
- [x] `TPS259474L` EN 节点：分压 1.00 MΩ / 174 kΩ，15 V 输入时为 2.22 V，16.4 V（OVLO）时为 2.43 V。PC14 为 FT 脚，且 MCU 与 VIN 同时有电，可承受。
- [x] AN2606（10-08）：G07x bootloader 支持 I2C1 = PB6/PB7（地址 0x51）与 I2C2 = PB10/PB11（WLCSP-25 无此脚）。PS 可经 I2C0 在线升级（§5.2 第 6 条）。
- [x] PD `VIN_3V3` 接 3.3V_ALWAYS（10-08）：TPS25730 手册允许 3.0–3.6 V 可选供电；未插线那一口的 PD 也有电，I²C 不拖总线，MCU 可读到"无合约"。`TPD2S300` 的 `VPWR` 仍接本口 `LDO_3V3`（随 VIN_3V3 同步有电，不违反 `port-tvs` 的同步上电要求）。
- [x] `PS_POR_B` 监控器（10-08）：`TPS3808G01DBVR`（§1、§5.1）。
- [ ] 固件：PD 读取、档位判断、MODE / POR 控制、风扇闭环、I²C 从机寄存器表、bootloader 跳转。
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
- [x] 风扇由 HD bank 44 改到 MCU（10-08）：`connectors-fpc-b2b-fan` §3 与 `pl-bank-plan` 已同步，释放 3 根 HD 脚。
