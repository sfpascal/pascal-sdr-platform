# 启动模式拨码 Nidec CVS-04TB、启动方式支持度与 bank 503 电压（2026-10-06）

> 用户指定：启动模式拨码改用 **Nidec `CVS-04TB`**（4 位，1 mm 节距，贴片），替代原库存件 TE `GDH04S04`。同时评估 MPSoC 能否从 JTAG、SD、NOR Flash 等方式启动，以及 bank 503（`VCCO_PSIO3`）用哪种电压更合适，参考 Trenz `TE0820-05-4DI81MA`。
> 资料：Nidec CVS 目录 [`docs/datasheet/CVS-04TB/nidec-cvs.pdf`](../datasheet/CVS-04TB/nidec-cvs.pdf)；UG1085（TRM）Table 11-1 / 11-2 / 11-3 与 SD 启动说明；UG583 v1.29 第 5 章 p207–210；DS925 v1.17；TE0820 原理图 `hardware/imports/trenz-te0820-05-4di81ma/Documents/SCH-TE0820-05-4DI81MA.PDF` p5–7、p12。

> **2026-10-08 更新：拨码开关取消，`PS_MODE[3:0]` 改由监管 MCU 控制**（用户确认）。默认用电阻固定 QSPI32；MCU 按键组合或 PS 命令切换模式。新接法见 §2；§1 与结论第 1 条仅作历史记录。MCU 见 [`supervisor-mcu-2026-10-08.md`](supervisor-mcu-2026-10-08.md)。

## 0. 结论

1. ~~**拨码锁 `CVS-04TB`**~~（**10-08 取消**，改 MCU 控制，见 §2）（2000 片/卷；500 片/卷为 `CVS-04TB-1`）。4 位刚好对应 `PS_MODE[3:0]`；1.45 mm 高，−40~85 °C，触点 DC 6 V / 100 mA，最小 DC 20 mV / 1 µA，适合 4.7 kΩ 上拉的逻辑电平。库已建封装 `pascal:SW_DIP_SPSTx04_Nidec_CVS-04TB_5.0x6.1mm_P1.0mm`，符号沿用 KiCad 自带 `Switch:SW_DIP_x04`。`GDH04S04` 封装已从库删除。
2. **启动方式**（以本板现有硬件为准）：

| 方式 | `PS_MODE[3:0]` | 本板是否支持 | 条件 |
|------|---------------|-------------|------|
| **PS JTAG** | 0000 | **支持** | **TC2050**（10-07 改，与 UART0 合一；`PS_JTAG_*`，bank 503）；下载器需支持 1.8 V VREF |
| **QSPI NOR（QSPI32）** | 0010 | **支持，出厂默认** | `MT25QU01GBBB8E12-0AUT` ×2 dual-parallel x8，MIO0–12（bank 500，1.8 V）；ROM 支持 x8 双片、32 位地址，镜像搜索上限 512 MB |
| **SD 卡（SD1-LS）** | 1110 | **有条件支持** | MIO 是 1.8 V，ROM 的 SD0/SD1（2.0）模式只支持 3.3 V I/O，所以必须走 SD1-LS 模式，并在 MIO 与 TF 座之间加 **SD 3.0 兼容电平转换器**；占 MIO39–51 共 13 根（原规划 7 根） |
| USB0 DFU | 0111 | 可支持（附加） | USB0 ULPI（`USB3320C`）必须放在 MIO52–63；作为恢复手段，不需要额外器件 |
| QSPI24 | 0001 | 不用 | 1 Gb 片子用 QSPI32（UG1085 推荐 > 16 MB 用 32 位） |
| SD0（2.0） | 0011 | 不支持 | SD0 不接卡；且只支持 3.3 V |
| SD1（2.0） | 0101 | 不支持 | 需 bank 501 = 3.3 V（TE0820 做法），本板 MIO 统一 1.8 V |
| eMMC（1.8 V） | 0110 | 不支持 | 本板无 eMMC |
| NAND | 0100 | 不支持 | 本板无 NAND |
| 并行 NOR | — | **MPSoC 不支持** | Zynq UltraScale+ 没有并行 NOR 启动；“NOR 启动”即 QSPI NOR |
| PJTAG0 / PJTAG1 | 1000 / 1001 | 不用 | 占 MIO26–29 / MIO12–15，与 QSPI 冲突或无必要 |

3. **bank 503 推荐 1.8 V**，与 TE0820 相同，与 `VCC_PSAUX` 及三个 MIO bank 共用 1.8 V 轨。理由与对比见 §4。现有 `PS_REF_CLK` 振荡器 `VCC1-H3D-33M3333000`（1.8 V）不用换。（10-10 Y0404 改 YXC `OT201633.3333MJBA4SL`，1.8–3.3 V 宽压，bank 503 电压不再约束该料。）

## 1. CVS-04TB 关键参数（Nidec CVS 目录 p1–p4）

| 项 | 值 |
|----|-----|
| 位数 / 节距 | 4 位 / 1.0 mm |
| 外形 | L = 5.0 mm（4 位），宽 6.1 mm（含引脚，本体 4.7 mm），高 1.45 mm；拨杆凸出 0.2 mm，行程 0.6 mm |
| 引脚 | 鸥翼贴片；另有 4 个金属盖接地脚（Earth terminal） |
| 触点 | 额定 DC 6 V 100 mA / DC 24 V 25 mA（切换），DC 50 V 100 mA（不切换）；最小 DC 20 mV 1 µA；接触电阻 ≤ 200 mΩ |
| 温度 | −40~85 °C（工作、存储） |
| 操作力 | ≤ 3 N |
| 寿命 | 1000 次（DC 6 V 100 mA） |
| 回流 | 峰值 255 °C，最多 2 次；不可水洗（Non-washable） |
| 包装 | `CVS-04TB` 2000 片/卷；`CVS-04TB-1` 500 片/卷；`CVS-04B` 散装 100 片/袋 |

**推荐焊盘（目录 p3 CVS-04B，已用 PDF 矢量坐标核对）**：信号焊盘 0.5 × 1.2 mm，节距 1.0，两排内缘相距 4.7 mm（中心 ±2.95 mm）；接地脚焊盘 0.7 × 0.7 mm，左右内缘相距 4.2、上下内缘相距 3.6（中心 ±2.45, ±2.15 mm）。

**脚号约定（库）**：俯视、数字一侧在下：下排左→右为 1–4，上排（`ON` 标记一侧）左→右为 8–5；第 n 位开关接通脚 n 与 9−n，与 `Switch:SW_DIP_x04` 一致；拨向 `ON` 一侧为接通。4 个接地脚编号 `MP`，布线时接 GND（金属盖接地，利于 ESD），符号里不出现。

手持装配提示：拨杆只凸出 0.2 mm，需用镊子/细笔拨动；只在维修窗口或工装状态可见，不对用户开放。

## 2. 模式电路与编码（10-08 改：MCU 控制，无拨码）

- 默认电阻（MCU 空片、复位或高阻时生效）= **QSPI32（0010）**：
  - `PS_MODE1`：4.7 kΩ 上拉到 `VCCO_PSIO3`；
  - `PS_MODE0` / `PS_MODE2` / `PS_MODE3`：各 4.7 kΩ 下拉到 GND。
- MCU（1V8_AON 供电）推挽直接覆盖：MODE0 = PB0，MODE1 = PB1，MODE2 = PA4，MODE3 = PA7（球位见 `supervisor-mcu` §3）。
- **防倒灌**：MCU 只在 `PS_PG` 为高（PS 轨已上电）时才把 MODE 驱动为高，其余时间高阻或驱动低。
- 模式脚只在 `PS_POR_B` 释放时采样。MCU 先设好 MODE，再拉一次 `PS_POR_B`（MCU 与监控器线与），新模式即生效，不需要重新上电。
- 不会出现 1111（保留编码）：固件只允许下表四种值。

| 模式 | `PS_MODE[3:0]` | 进入方式 |
|------|---------------|---------|
| **QSPI32（出厂）** | 0010 | 默认电阻；MCU 不动作 |
| SD1-LS（救砖） | 1110 | 插电时按住电源键 > 5 s；或 PS 经 I²C 下发"下次 SD 启动" |
| USB0 DFU | 0111 | 插电时按住电源键 > 10 s；或 PS 命令 |
| JTAG | 0000 | PS 命令；空片首烧不需要（非安全启动下任何模式 JTAG 都可连） |

- `MCU_LED` 闪码显示当前选择的模式（同 TE0820 CPLD 的做法）。10-09 改红 / 绿双色灯（`MCU_LED_R` / `MCU_LED_G`），见 `supervisor-mcu` §3.1。
- 每次启动后 MCU 恢复为 QSPI32，除非 PS 写入"保持"标志。

## 3. 各启动方式的硬件要点

### 3.1 JTAG

- 专用脚 `PS_JTAG_TCK/TMS/TDI/TDO`（bank 503）→ **TC2050**（10-07 改：与 UART0 合用，ARM 10 针兼容脚位，见 `handheld-terminal-min-system` §4.7；原 FTSH-105 取消）。UG583 p207：TMS、TCK、TDI 各 4.7 kΩ 上拉。VREF 脚接 `VCCO_PSIO3`。
- 非安全启动时，不论拨码在哪个模式，JTAG 都能连接调试；JTAG 启动模式（0000）用于空片首次烧写或救砖。
- 下载器要能工作在 1.8 V：AMD Platform Cable USB II、SmartLynq、Digilent JTAG-HS2/HS3 都按 VREF 自适应；只支持 3.3 V 的廉价适配器不能用。

### 3.2 QSPI NOR（主启动）

- UG1085：QSPI 启动支持单片 x1/x2/x4 和双片 x8；QSPI32 双片镜像搜索上限 512 MB；ROM 使用 4 字节读命令 0x13 / 0x3C / 0x6C，MT25QU 支持。256 MB 容量在上限内。
- UG583 p209：HOLD、WP、CS 各 4.7 kΩ 上拉；时钟、数据、CS 等长，偏斜 ±50 ps，走线延时 < 500 ps；**MIO6 悬空**（> 40 MHz 回环时钟要用）。
- 已有选型与 MIO 计数见 [`qspi-nor-selection-2026-09-23.md`](qspi-nor-selection-2026-09-23.md)。

### 3.3 SD 卡（SD1-LS）

- UG1085：SD0/SD1（2.0）启动“只支持 3.3 V I/O”；SD1-LS 是在此基础上加 SD 3.0 电平转换器支持。本板 MIO 统一 1.8 V，而 TF 卡上电初始化总是 3.3 V 信号，所以**必须加 SD 3.0 兼容电平转换器**，启动模式用 1110。
- 引脚：SD1-LS 占 MIO39–51（13 根，含电平转换器的方向/电压选择等控制脚；精确分配由 Vivado PS 配置定）。规格书 §3.3 原按 SD1 7 根计，现 **+6 根**，MIO 余量从约 7 根降到约 1 根，建议执行规格书里的泄压阀（放弃 GEM RGMII → B2B，回收 14 根）。
- UG583 p209–210：MIO 侧 CLK/CMD/DATA 各串 30 Ω；总延时 < 1.3 ns；电平转换器两侧各段 DATA/CMD 对 CLK 偏斜 ±25 ps；卡侧 DAT3 加 10 kΩ 上拉（器件内置则免）；CD 4.7 kΩ 上拉到 MIO 电压；无方向脚的转换器，MPSoC 的 DIR 脚悬空或 100 kΩ 下拉。
- 卡座供电已在 `3V3_SSD`（见 [`power-budget-2026-09-25.md`](power-budget-2026-09-25.md)）。~~电平转换器 MPN 未选~~ → **10-06 锁 `NXS0506GU`**，VCCB 切换 `TPS2116DRLR`、卡 VDD 开关 `TPS22918DBVR`，见 [`sd-levelshift-gbe-2026-10-06.md`](sd-levelshift-gbe-2026-10-06.md)。
- 好处：同一颗转换器还能让 TF 卡跑 UHS-I（1.8 V 信号），符合规格书“不为一张卡把整个 bank 拉到 3.3 V”的原则。

### 3.4 USB0 DFU（附加恢复手段）

- USB0 只能映射到 MIO52–63，ULPI PHY `USB3320C` 本来就必须放在这里，所以 USB 启动不额外花器件，只需在拨码表里给出 0111。
- 主机端用 AMD 工具通过 DFU 下载 FSBL/镜像（UG1209），不支持多重启动和回退。

## 4. bank 503（`VCCO_PSIO3`）电压

bank 503 只放 PS 专用脚：`PS_MODE[3:0]`、`PS_POR_B`、`PS_SRST_B`、`PS_PROG_B`、`PS_INIT_B`、`PS_DONE`、`PS_ERROR_OUT`、`PS_ERROR_STATUS`、`PS_REF_CLK`、`PS_JTAG_*`（另有 `PS_PADI/PADO` RTC 晶体）。UG1085 / DS925 允许 1.8、2.5、3.3 V（±5 %）。

### 4.1 TE0820-05-4DI81MA 实际做法（原理图 p5–7、p12）

| 项 | TE0820 |
|----|--------|
| `VCCO_PSIO3`（M17、P18） | **1.8 V**，与 `VCC_PSAUX` 同一路 1.8 V，2 × 10 µF |
| `PS_REF_CLK` | SiTime `SiT8008BI-71-18S-33.333333E`（**1.8 V**）经 33 Ω 串阻 |
| `PS_POR_B` / `PS_SRST_B` / `PS_PROG_B` | 4.7 kΩ 上拉到 1.8 V；`PS_POR_B` 由 CPLD（3.3 V 侧）经 `BSD840N` MOSFET 下拉 |
| `PS_MODE[3:0]`、JTAG | 经 CPLD（`LCMXO2-256HC`，bank 2 = 1.8 V，bank 0 = 3.3 V）转到 B2B，载板侧是 3.3 V |
| `PS_ERROR_OUT` / `PS_ERROR_STATUS` | 经 `BSD840N` 驱动 3.3 V 供电的 LED |
| `PS_DONE` | 100 Ω 串红色 LED 到 1.8 V |
| `PUDC_B` | 1 kΩ 到 1.8 V |
| 对照：MIO bank | 500 = 1.8 V（QSPI、eMMC），**501 = 3.3 V（SD 卡 MIO46–51、I²C）**，502 = 1.8 V（USB ULPI、以太网） |

TE0820 把 SD 放在 3.3 V 的 bank 501，用 SD1（2.0）模式启动；本板 MIO 统一 1.8 V，所以 SD 改走 SD1-LS（§3.3）。

### 4.2 1.8 V 与 3.3 V 对比

| 项 | 1.8 V（推荐） | 3.3 V |
|----|--------------|-------|
| 参考设计 | 与 TE0820 一致 | — |
| 电源轨 / 时序 | 直接用 `VCC_PSAUX` 的 1.8 V，LPD 上电即有，不引入新的时序约束 | 需要 3.3 V 在 PS 上电序列里提前就绪，且与三个 1.8 V MIO bank 不统一 |
| `PS_REF_CLK` 振荡器 | 已锁 `VCC1-H3D-33M3333000`（1.8 V），不变 | 改 `VCC1-B3D-33M3330000`（3.3 V，焊盘相同） |
| JTAG 下载器 | 需支持 1.8 V VREF（主流 AMD / Digilent 下载器都支持） | 兼容只支持 3.3 V 的廉价适配器 |
| 拨码、POR/SRST/PROG/INIT/DONE 上拉 | 4.7 kΩ 到 1.8 V（UG583 p208） | 4.7 kΩ 到 3.3 V |
| `PS_POR_B` 监控器 | 开漏输出，上拉到 1.8 V；监控器 MPN 未锁，选开漏型即可 | 同 |
| 状态 LED（ERROR_OUT / STATUS / DONE） | 用 MOSFET 驱动（TE0820 同） | 1.8 V 与 3.3 V 都建议用 MOSFET，直驱电流有限 |
| 功耗 / 干扰 | 摆幅小 | 摆幅大，`PS_REF_CLK` 边沿更陡 |
| 2.5 V | 板上无 2.5 V 轨，不考虑 | — |

结论：**1.8 V**。唯一代价是 JTAG 下载器必须支持 1.8 V，这一点在调试说明里写明即可。

### 4.3 bank 503 外围清单（原理图用）

- `VCCO_PSIO3`：1.8 V，就近 10 µF ×2 + 每脚 0.1 µF（参照 TE0820 与 UG583 去耦表）。
- 4.7 kΩ 上拉到 `VCCO_PSIO3`：`PS_POR_B`、`PS_SRST_B`、`PS_PROG_B`、`PS_INIT_B`、`PS_DONE`、`PS_JTAG_TMS/TCK/TDI`、`PS_MODE0–3`（拨码）。
- `PS_PROG_B` 与 `PS_POR_B` 相互独立（UG583 p208）。
- `PS_POR_B`：开漏监控器下拉，**不挂按键**（规格书 §4.5）；`PS_SRST_B`：复位键 + JTAG 座。
- `PS_REF_CLK`：`VCC1-H3D-33M3333000` 源端串 22–33 Ω（TE0820 用 33 Ω）。
- `PS_ERROR_OUT`、`PS_ERROR_STATUS`、`PS_DONE`：MOSFET 驱动 LED，或只留测试点（手持板 LED 数量已定为 2 颗 SK6805，见规格书 §4.3）。
- `PS_PADI/PADO`：RTC 32.768 kHz 晶体（若不用 PS RTC：PADI 接地、PADO 悬空，UG583 p209）。

## 5. 门禁

| 门禁项 | 状态 | 说明 |
|--------|------|------|
| `CVS-04TB` 规格书入库 | PASS | `docs/datasheet/CVS-04TB/nidec-cvs.pdf` |
| `CVS-04TB` 封装 | PASS | 目录 p3 焊盘，矢量坐标核对；kicad-cli 加载通过 |
| 4 位覆盖 `PS_MODE[3:0]` | PASS | §2 编码表 |
| JTAG 启动 | PASS | 专用脚 + TC2050（10-07，与 UART0 合一） |
| QSPI32 双片启动 | PASS | UG1085 Table 11-1 / 11-2 / 11-3 |
| SD 启动 | **PASS（10-06）** | 转换器锁 `NXS0506GU`；MIO39 = sel、MIO43 = bus_pow；MIO +6 根由网口改 EMIO 抵消 |
| USB0 DFU | PASS（附加） | ULPI 放 MIO52–63 |
| bank 503 = 1.8 V | PASS（推荐） | 与 TE0820 一致；`PS_REF_CLK` 振荡器不变 |
| `CVS-04TB` 供货 | USER_REVIEW | Nidec 官网 Active，下单前查分销商库存 |
