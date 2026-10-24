# Pascal SDR 固件 / bring-up 契约草稿（F12，2026-10-23）

> 状态：**契约基线已审签（2026-10-23 Fei，F12=SIGN）**；§3 实现/示波证据仍 OPEN。I1–I3 与 F13–F15 同向，产品冻结仍见 [`f13-f15-contract-review-packet-2026-10-23.md`](f13-f15-contract-review-packet-2026-10-23.md)。  
> 汇总自：`minimum-system-hardware-framework.md` §4–6、`power-sequence-2026-10-07.md` §4、`supervisor-mcu-2026-10-08.md`、`m2-socket-2026-10-07.md`、`schematic-audit` P03、`circuit-review` F12–F15、`firmware/no-OS-pascal/src/app/app_clocking.c`。  
> 目标：首板上电前软件不得违反下列电气/时序硬约束。  
> F06 Path B 探点已进原理图（TP0962–65）；示波挂 §3。

### 审签摘要（≤8 条）

1. 总顺序：空载电源 → SoC+QSPI → DDR → **AD9545→AD9528 双环锁定** → 再释放 ADRV9009 `RESET_B` → Talise → JESD。  
2. AD9528：`osc_in_diff_en=0`、`osc_in_cmos_neg_inp_en=0`（HCMOS 进 VCXO_IN）。  
3. **未读到 AD9528 STATUS0（PLL1&PLL2 Locked）不得放 9009 RESET**。  
4. `RF_EN` 前：9009 SPI/RESET/TX·RX_ENABLE/SYSREF/SYNC 为低或高阻（板上下拉）。  
5. MCU `POR_MR_N`：**开漏**，禁止推挽 1.8 V。  
6. M.2：距 3V3_SSD 上电 **≥100 ms** 才释放 `PERST#`；OE 开钟后另满足 **≥100 µs**。  
7. B2B 仅冷插拔、扩展板不得反供；TC2050 专用转接；风扇不以 0% 作停转假设。  
8. 关闭 F12 另需：状态机/伪代码 + 寄存器读回 + 示波；本草稿审签 ≠ 证据闭环。

- [x] **已审签（2026-10-23 Fei，F12=SIGN）**：同意以上摘要与下文 §1–§2 硬约束作为首板固件契约基线（实现证据仍按 §3 跟踪）。

---
## 1. 总顺序（首板验收路径）

1. 空载电源 / `SYS_PG` / `PS_POR_B` 释放  
2. SoC + QSPI 启动（FSBL）  
3. DDR  
4. 时钟：AD9545 → AD9528 **双环锁定** → DEV_CLK 稳定  
5. 释放 ADRV9009 `RESET_B` → Talise CLKPLL  
6. JESD 三链（RF 单音可后贴）

违反第 4→5 顺序（未锁钟就放 9009 RESET）视为契约失败。

## 2. 硬约束清单

### 2.1 时钟 / ADRV9009（核心）

| # | 契约 | 已有证据 | 仍缺 |
|---|---|---|---|
| C1 | AD9528 `osc_in_diff_en = 0`，`osc_in_cmos_neg_inp_en = 0`（CVHD-950X 3.3 V HCMOS 进 VCXO_IN；差分接收器限 1.8 V/脚） | `no-OS-pascal/.../app_clocking.c` 已写 0 | 首板读回寄存器 |
| C2 | AD9545 配通并出 30.72 MHz → AD9528 REFA 后，再 SPI 配 AD9528 | 框架/时序文档 | 波形 + STATUS |
| C3 | **读 AD9528 STATUS0（PLL1&PLL2 Locked）为真后**，才允许拉低再释放 `adrv9009_reset_b`（T7） | 框架 §4；XDC 下拉保持复位 | 固件状态机 + 示波 |
| C4 | `RF_EN` 之前：9009 SPI / RESET / TX·RX_ENABLE / SYSREF / SYNC 为低或高阻（板上下拉） | `power-sequence` §4.3；XDC 下拉 | 上电毛刺抽查 |
| C5 | DEV_CLK=245.76 MHz；OUT6 FSYSREF / SYNCOUT 端接见 F30（内部 100 Ω，禁外部并联） | F30 io.rpt | 板级波形 |

### 2.2 监管 MCU / `POR_MR_N`

| # | 契约 | 已有证据 | 仍缺 |
|---|---|---|---|
| R1 | MCU `PA1`=`POR_MR_N`：**开漏**，只允许拉低或高阻释放；**禁止推挽 1.8 V**（MR 内部上拉到 3.3V_ALWAYS，VIH(min)≈2.31 V） | `supervisor-mcu` §5.1；`power-sequence` §4.1 | MCU 启动代码审核 |
| R2 | 需要强制 PS 复位时：拉低 `POR_MR_N` → 释放后依赖 TPS3808 CT≈20 ms 再放 `PS_POR_B` | 同上 | 示波 |

### 2.3 M.2 / PCIe

| # | 契约 | 已有证据 | 仍缺 |
|---|---|---|---|
| M1 | FSBL：`SSD_PWR_EN` → 3V3_SSD 稳定 → `M2_REFCLK_OE_N` 拉低开钟 → **≥100 µs** → 释放 `PERST#` | `m2-socket` 页眉；`ps-mio-plan` | 实测时序 |
| M2 | **距 3V3_SSD 上电 ≥100 ms** 才释放 `PERST#`（M.2 / 模组惯例） | 同上 | 示波标注 |
| M3 | `PERST#` 经 LVC1T45 到 3V3_SSD 域；板上下拉，FSBL 前保持复位 | 原理图/XDC | — |

### 2.4 接口使用约束（F14/F15，与固件同页）

| # | 契约 |
|---|---|
| I1 | B2B `J1301/J1302`：**仅冷插拔**；扩展板**不得**独立反供 SYS/5V/3.3V/VCCO |
| I2 | TC2050 `J0501` pin9 复用 `UART0.RX`：只用专用转接；禁止标准 Cortex GNDDetect 探针与外部 UART 同时接 |
| I3 | 风扇 PWM：原厂只保证 25–100%；**不得**以 0% 作为停转或热功耗假设（F13） |

### 2.5 其他固件依赖（F12 原文未尽项，本草稿纳入跟踪）

| # | 项 | 要点 |
|---|---|---|
| X1 | RV-3028 | BSM/TCE/TCR EEPROM 按应用手册配置后备 |
| X2 | SGM3833 | SWIRE 写入负压工作点后再开屏 |
| X3 | AD9545 | 10 MHz 单端 AC 模式与幅度窗口见 F17；与 `pascal_ad9545.c` 一致 |

## 3. 验收（关闭 F12 实现所需）

- [ ] 一张 bring-up 状态机图（或伪代码）覆盖 §1 顺序  
- [ ] AD9528：`osc_in_diff_en` 读回为 0；STATUS0 锁定后再放 9009 RESET 的示波/逻辑分析  
- [ ] `POR_MR_N` 开漏配置截图或寄存器  
- [ ] M.2：3V3→OE→PERST 时序 ≥100 ms / ≥100 µs 标注  
- [ ] 接口丝印/说明书写入 I1/I2（F14/F15 stub 已有，落地仍跟踪）  
- [ ] **F06 挂载：** RX_SYNC / ORX_SYNC 示波（`TP0962–65` / `JSYNC.RX_SYNC_*`·`JSYNC.ORX_SYNC_*`；清单 [f06-probe-checklist-2026-10-24.md](f06-probe-checklist-2026-10-24.md)；PCB 布局靠 SYNCIN 仍 OPEN）

契约基线已审签；未完成以上 §3 项前，**实现闭环**仍 OPEN。不阻塞低速试布，但阻塞「声称时钟/9009 bring-up 已闭环」。F13–F15 产品契约已冻（2026-10-24）。
