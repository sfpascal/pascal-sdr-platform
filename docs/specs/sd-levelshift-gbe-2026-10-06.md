# TF 卡电平转换器评估 + 扩展板千兆网口的 MIO 路径（2026-10-06）

> **10-08 接口审计更正（[`io-interface-audit-2026-10-08.md`](io-interface-audit-2026-10-08.md) §3 #8）**：TF 卡 VDD（`TPS22918` VIN）与 `TPS2116` VIN2 **改接 3.3V_DIG**。原接 `3V3_SSD`，它要等 FSBL 经 MIO27 打开，BootROM 阶段卡无电，SD 启动与 SD1-LS 救砖全部失效。MIO43（`sdio1_bus_pow`）下拉改 **10 kΩ 上拉到 1.8V_DIG**（默认卡有电）。SW4 负载约 1.06 A / 2 A。

状态：**已锁（2026-10-06 用户确认）**：转换器 **`NXS0506GU`**；扩展板网口走 **G2（EMIO + PL GMII-to-RGMII → HP bank 1.8 V → B2B）**，GEM 不再占 MIO。

前提：开发板**必装 TF 卡**；扩展板（DF40 B2B）后续**可能加千兆网口**。MIO 三个 bank 统一 1.8 V，bank 503 = 1.8 V（[`boot-mode-bank503-2026-10-06.md`](boot-mode-bank503-2026-10-06.md)）。

## 1. 为什么必须加电平转换

- TF 卡上电初始化**总是 3.3 V 信号**；只有 CMD11 握手后才切到 1.8 V（UHS-I）。
- MIO 是 1.8 V，不能直接驱动 3.3 V 卡，也不能接收 3.3 V 卡输出。
- ROM 的 SD0/SD1（2.0）启动只支持 3.3 V I/O，所以本板 SD 启动必须用 **SD1-LS（`PS_MODE` = 1110）+ SD 3.0 电平转换器**（UG1085 Table 11-1）。
- 不把整个 bank 拉到 3.3 V（规格书 §3.3 约束）。

## 2. 候选对比

| 方案 | 器件 | 方向控制 | 速率 | 集成 | 结论 |
|---|---|---|---|---|---|
| **A（推荐）** | Nexperia **`NXS0506GU`**（XQFN16，0.4 mm，1.8×2.6 mm） | **自动** | SDR104 208 MHz，通道偏斜 < 200 ps | 70 kΩ 上拉、串阻（主机侧 22.5 Ω / 卡侧 15 Ω）、EMI 滤波、卡侧 IEC 61000-4-2 4 级 ESD | 单颗解决；专为 SD 3.0 设计 |
| A′ | `NXS0506UP`（WLCSP16，0.35 mm，1.455 mm 方） | 自动 | 同上 | 同上 | 0.35 mm 球距超出本板 HDI 常规能力，不选 |
| A″ | `NXS0506GU-Q100` | 自动 | 同上 | 同上 | −40~105 °C 车规版，**若整机要 AEC-Q100 则用它**（同封装同引脚） |
| B | TI `SN74AXC4T774` + `SN74AXC2T45` | MPSoC DIR 脚（MIO40–42）控制 | AXC 系列 ~190 MHz 级 | 无 ESD、无上拉、无串阻 | 2 颗 + 外加 ESD/上拉/串阻；ZCU102 式做法，料多面积大 |
| ✗ | TI `TXS0206A` | 自动 | **最高 60 MHz** | ESD | 不满足 SDR50/104，**排除** |
| ✗ | NXP `IP4856CX25`（ZCU102 所用） | DIR 脚 | SDR104 | — | **已停产**，排除 |

`NXS0506GU` 关键参数（Nexperia 规格书 Rev 4.1，2024-07-31）：

- VCCA（主机）1.1–1.95 V → 接 **1.8 V MIO 电源**；VCCB（卡侧）1.7–3.6 V，且 **VCCB ≥ VCCA**。
- **自动使能**：VCCB > 1.5 V 使能，< 0.65 V 关断；关断时主机侧（除 CLKA）为 70 kΩ 上拉输入。
- 传输延时（VCCA 1.8 V）：主机→卡 1.7 ns 典型 / 3.1 ns 最大（VCCB 3.3 V），2.7 / 4.8 ns（VCCB 1.8 V）。
- 静态电流 µA 级；GND 只有 pin 7，无裸焊盘。

XQFN16 引脚（规格书 Table 3）：

| 脚 | 名 | 脚 | 名 |
|---|---|---|---|
| 1 | DAT2A | 9 | DAT1B |
| 2 | DAT3A | 10 | DAT0B |
| 3 | DAT0A | 11 | DAT3B |
| 4 | DAT1A | 12 | DAT2B |
| 5 | CLKA | 13 | CMDB |
| 6 | CLKFB（可悬空） | 14 | VCCB |
| 7 | GND | 15 | VCCA |
| 8 | CLKB | 16 | CMDA |

## 3. 推荐电路（方案 A）

三条电源（Nexperia AN90037）：

| 轨 | 电压 | 来源 | 说明 |
|---|---|---|---|
| VCCA | 1.8 V 固定 | `VCCO_PSIO`（1.8 V） | 与 MIO bank 同源 |
| **VCCB** | **3.3 V / 1.8 V 可切** | **`TPS2116DRLR`** 电源多路器，PR1 接 **MIO39（`sdio1_sel`）** | 上电/复位默认必须是 **3.3 V**（卡初始化电平）；负载仅 µA–mA 级 |
| **VSD**（卡 VDD） | 3.3 V 固定 | `3V3_SSD` → **`TPS22918DBVR`** 负载开关，ON 接 **MIO43（`sdio1_bus_pow`）** | 规格 400/800 mA；**必须可断电** |

为什么卡 VDD 必须可断电：卡切到 1.8 V 信号后，只有掉电才回到 3.3 V。若 Linux 软重启而卡不掉电，ROM 再按 3.3 V 访问会失败 → **软重启无法从 TF 启动**。负载开关由 SD1 power 信号控制，复位期间被下拉关断，即可保证每次启动卡都重新上电。

信号连接：

- MIO CLK/CMD/DAT0–3 → NXS0506 A 侧 → B 侧 → TF 座。
- NXS0506 已集成串阻和 70 kΩ 上拉：UG583 要求的 MIO 侧 30 Ω 串阻**预留 0 Ω 位**（调试用），卡侧 DAT3 10 kΩ 上拉可省。
- **DIR 脚（SD1-LS 组 MIO40–42）**：本方案无方向脚，按 UG583 **悬空或 100 kΩ 下拉**，且**不能挪作他用**（SD1-LS 启动时 ROM 按 SD 3.0 槽型驱动它们）。
- **CD**（卡检测，MIO45）、**WP**（MIO44；microSD 无 WP）：CD 4.7 kΩ 上拉到 1.8 V，直接进 MIO（不经转换器）；卡座 CD 开关对地。WP 接 4.7 kΩ 下拉（`sdio1_wp` 低有效 = 写保护时为低；下拉 = 不保护，需在 bring-up 时与驱动 `wp-inverted` / `disable-wp` 一并确认，最省事是设备树写 `disable-wp`）。
- CLKFB 悬空。
- 布局：NXS0506 紧贴 TF 座（ESD 在卡侧）；UG583 的走线总延时 < 1.3 ns、各段 DATA/CMD 对 CLK ±25 ps 仍按原要求。

### 3.1 时序风险

- 转换器自身 1.7–4.8 ns 延时由 SD 控制器的 tap delay / SDR104 tuning 吸收；ZCU102 用 IP4856 同样有 ns 级延时。
- **首版策略**：先用 HS（50 MHz，3.3 V）启动与跑通；SDR50/SDR104 作为 bring-up 后验证项。若 SDR104 不稳，降到 SDR50 不影响启动。
- 设备树：不要写 `no-1-8-v`；SD1 的 tap delay 按 Vivado 导出值。

### 3.2 两颗小料（2026-10-06 推荐，手册已入库）

#### VCCB 选择器：TI `TPS2116DRLR`

手册 `docs/datasheet/TPS2116/tps2116.pdf`（Rev. A）。1.6–5.5 V、2.5 A、40 mΩ、Iq 1.32 µA，SOT-5X3-8（DRL，2.1×1.6 mm），−40~125 °C，TI 在产。

| 脚 | 名 | 接法 |
|---|---|---|
| 1 | GND | GND |
| 2, 7 | VOUT | → `SD_VCCB` → NXS0506 pin 14；**1 µF + 1 kΩ 泄放电阻到地**（见下） |
| 3 | VIN1 | **1.8 V**（`VCCO_PSIO` 同源，0.1 µF） |
| 4 | PR1 | **MIO39 `sdio1_sel`**，**4.7 kΩ 下拉** |
| 5 | MODE | 经 10 kΩ 上拉到 **3.3 V**（≠ VIN1 → 手动模式，VIH ≥ 1 V） |
| 6 | VIN2 | **3.3 V**（`3V3_SSD`，0.1 µF） |
| 8 | ST | 开漏，不用则悬空（或 10 kΩ 上拉到 1.8 V 接测试点） |

逻辑（手册 7.3.1 真值表，手动模式）：PR1 > VREF（1.0 V 典型）→ VIN1 = 1.8 V；PR1 < VREF → VIN2 = 3.3 V。MIO 1.8 V 高电平满足阈值。**复位/ROM 前 PR1 被下拉 → 3.3 V**，符合卡初始化要求。

**泄放电阻必须有**：TPS2116 有反向阻断——从 3.3 V 切到 1.8 V 时，要等 VOUT 降到 VIN1 + 17 mV 以下才接通 VIN1。NXS0506 静态电流只有 µA 级，没有泄放 VOUT 会长时间停在 3.3 V，超出 SD 规范 CMD11 后 5 ms 的切换窗口。1 µF ∥ 1 kΩ：τ = 1 ms，3.3 → 1.82 V 约 0.6 ms；代价 3.3 V 时 3.3 mA，可忽略。切换时为先断后通（tSW 约 6–18 µs），期间 SD 时钟已按规范停止，无影响。

#### 卡 VDD 负载开关：TI `TPS22918DBVR`

手册 `docs/datasheet/TPS22918/tps22918.pdf`（Rev. C）。1–5.5 V、2 A、53 mΩ（3.3 V），SOT-23-6，−40~105 °C，TI 在产；车规版 `TPS22918TDBVRQ1` 同脚。

| 脚 | 名 | 接法 |
|---|---|---|
| 1 | VIN | `3V3_SSD`，1 µF |
| 2 | GND | GND |
| 3 | ON | **MIO43 `sdio1_bus_pow`**，**4.7 kΩ 下拉**（10-07 由 10 kΩ 改：DS925 Table 5 MIO 上电内部上拉最大 65 µA，10 kΩ 时 ON 约 0.65 V，超过 VIL 上限 0.5 V；4.7 kΩ 时约 0.31 V。仍在 UG583 的 1–10 kΩ 范围内）；另**预留 DNP 10 kΩ 上拉到 1.8 V**（退路，见下） |
| 4 | CT | **1000 pF / ≥ 25 V** → tR ≈ 1.7 ms @3.3 V（SD 规范 0.1–35 ms） |
| 5 | QOD | **直连 VOUT**（用内部 RPD 快速放电，保证断电时卡 VDD < 0.5 V） |
| 6 | VOUT | → TF 座 VDD，10 µF + 0.1 µF |

ON 为高有效，VIH ≥ 1 V，1.8 V MIO 可直驱。`sdio1_bus_pow` = SDHCI 的 SD Bus Power 位，1 = 上电。

### 3.3 MIO 建议配置（Vivado PS：SD1 = MIO 39..51）

| MIO | 信号 | 方向 | 接到 | 复位/上电态 | 极性 |
|---|---|---|---|---|---|
| 39 | `sdio1_sel`（data_out[4]） | O | TPS2116 PR1 | 4.7 kΩ 下拉 → 3.3 V | **1 = 1.8 V 信号**（同 ZCU102 / IP4856） |
| 40 | `sdio1_dir_cmd` | O | **NC**（或 100 kΩ 下拉） | — | NXS0506 自动方向，不接 |
| 41 | `sdio1_dir_dat0` | O | **NC**（或 100 kΩ 下拉） | — | 同上 |
| 42 | `sdio1_dir_dat1` | O | **NC**（或 100 kΩ 下拉） | — | 同上 |
| 43 | `sdio1_bus_pow` | O | TPS22918 ON | 4.7 kΩ 下拉 → 卡断电 | **1 = 卡上电** |
| 44 | `sdio1_wp` | I | 4.7 kΩ 下拉（microSD 无 WP） | — | 驱动里 `disable-wp` |
| 45 | `sdio1_cd_n` | I | 卡座 CD，4.7 kΩ 上拉 1.8 V | — | 0 = 有卡 |
| 46–49 | DAT0–3 | IO | NXS0506 DAT0A–DAT3A | NXS0506 内部 70 kΩ 上拉 | — |
| 50 | CMD | IO | NXS0506 CMDA | 同上 | — |
| 51 | CLK | O | NXS0506 CLKA | — | — |

信号名与位置的依据：

- Vivado 2025.2 `zynq_ultra_ps_e_v3_5` 的升级脚本：SD1 用 `MIO 39 .. 51` 时，WP 只允许 MIO44、CD 只允许 MIO45、POW 只允许 MIO43。
- PG201 Table B-1：SD 3.0 槽型时 `data_out[4..7]` 依次为 sel / dir_cmd / dir_dat0 / dir_dat1；**SD 3.0 AutoDir** 槽型只用 sel，DIR 为 N.A.。
- 公开资料（PG201 端口表与 ZCU102 UG1182）一致把 MIO39–42 对应到 SEL / DIR_CMD / DIR_DAT0 / DIR_DAT1_3。

Vivado PS 配置建议：

- SD1：IO = `MIO 39 .. 51`，Slot Type = **SD 3.0**，Data Transfer Mode = **8Bit**，CD / WP / POW 全部使能。10-07 Vivado 2025.2 实测（[`firmware/hdl/ps8/`](../../firmware/hdl/ps8/README.md)）：
  - SD 3.0 槽型只接受 8Bit。这里的 8Bit 指把 `data_out[4..7]` 分给 sel / dir，卡侧仍是 4 bit。
  - **不选 "SD 3.0 AutoDir"**：选了以后 MIO39 变成 GPIO，ROM 就没有硬件 sel 可用。
- Bank 501 电压 = **LVCMOS18**。
- 设备树：不要写 `no-1-8-v`；写 `disable-wp`。
- 2.0 槽型不会输出 SEL，所以不能选 SD 2.0。

**极性风险与退路**：

1. `sdio1_sel` 的“1 = 1.8 V”**已核**：ZCU102（UG1182 Table 3-10）把 `MIO39_SDIO_SEL` 直连 IP4856CX25 的 SEL，而 IP4856 手册 Table 7 规定 SEL = H → 1.8 V、SEL = L → 2.9 V。本板 TPS2116 VIN1 = 1.8 V（PR1 高选中），极性一致。
2. ROM 在 SD1-LS 启动时是否把 `sdio1_bus_pow` 拉高未见文档明说。若首板实测 ROM 不拉，卡会一直无电、TF 启动失败。退路是贴上 ON 脚的 DNP 10 kΩ 上拉（到 1.8 V，与 4.7 kΩ 下拉分压约 0.58 V **不够**，所以贴上拉时同时**拆掉下拉**）。这样卡常上电，代价是软重启后不能保证卡回到 3.3 V，只能断电重启。

## 4. MIO 预算（以规格书 §3.3 的 ~71/78 为基线）

| 项 | MIO |
|---|---|
| 基线（含 SD1 7 根、GEM RGMII 14 根） | ~71 |
| SD1 → SD1-LS（MIO39–51 共 13 根） | **+6** → ~77 |
| SD1 bus power / SEL 若落在 SD1-LS 组内 | 0（组内） |
| **余量（保留 MIO RGMII）** | **~1**，基本触顶 |
| 把 GEM 移到 EMIO（方案 G2/G3） | −14 → **~63，余 ~15** |

结论：**SD1-LS 与 MIO RGMII 同时保留时 MIO 几乎用完**，任何后续 GPIO 增量都没有余地。

## 5. 扩展板千兆网口的三条路径

| 方案 | 走法 | MIO | 优点 | 代价 |
|---|---|---|---|---|
| G1 | GEM RGMII + MDIO 走 **MIO** → B2B | 14 | 不依赖 PL；FSBL/U-Boot 前即可用（可网络启动） | MIO 余量 ~1；RGMII 1.8 V |
| **G2（推荐）** | GEM 走 **EMIO** → PL 里 Xilinx **GMII-to-RGMII** IP（PG160）→ **HP bank 1.8 V** → B2B | **0** | 回收 14 根 MIO；B2B 本就规划 60–80 根 PL I/O，RGMII 12 + MDIO 2 从同一 bank 引出即可 | 网口要等 PL 配置后才可用（FSBL 先加载 bitstream，U-Boot TFTP 仍可用）；载板 PHY 须支持 **1.8 V RGMII**；RGMII 时钟偏移由 IP / PHY 内延时处理 |
| G3（备选） | GEM **SGMII** 走**第 4 条 PS-GTR**（当前空闲）→ B2B 差分 | **0** | 只要 1 对 TX + 1 对 RX；无 I/O 电压问题 | 需额外的 GTR 参考时钟（SGMII 常用 125 MHz，现有 `9FGV0241` 只出 100 MHz，**须核 UG1085 PS-GTR 允许的参考频率**）；DF40 高速差分 SI 待验证；载板 PHY 须支持 SGMII |

推荐 **G2**：零 MIO、零新器件、与 B2B 现有 PL I/O 规划一致；G3 作为 B2B 上那条“预留 PS-GTR”的用途之一保留，不在主板加时钟。

## 6. Gate

| 项 | 状态 | 说明 |
|---|---|---|
| 转换器 `NXS0506GU` | **LOCKED** | 2026-10-06 用户确认，不用 Q100 |
| TF 卡座 Hirose `DM3AT-SF-PEJM5` | **LOCKED** | 2026-10-06 用户确认；带 CD（常开，插卡闭合）；−25~85 °C；KiCad 官方库 `Connector_Card:microSD_HC_Hirose_DM3AT-SF-PEJM5`；**2D 图纸已入库，焊盘与禁布区已核对一致**（`docs/datasheet/DM3AT/README.md`） |
| NXS0506 手册 PDF 入库 | **DONE** | 用户手动放入 `NXS0506-2933463.pdf`、`AN90037.pdf` |
| VCCB 选择器 `TPS2116DRLR`、卡 VDD 开关 `TPS22918DBVR` | **USER_REVIEW** | 推荐，手册已入库；库存待查 |
| SEL / bus power 的 MIO 号 | **PASS（10-07 Vivado）** | MIO39 = sel、MIO43 = bus_pow、44 = WP、45 = CD（§3.3）；PS8 MIO 树逐脚一致 |
| SEL 极性 | **DONE** | 1 = 1.8 V（ZCU102 MIO39 → IP4856 SEL，SEL 高 = 1.8 V） |
| ROM 是否驱动 bus_pow | **OPEN（首板验证）** | 预留 DNP 上拉退路 |
| 网口路径 | **LOCKED = G2** | MIO 余约 15 根；B2B 上 RGMII 12 + MDIO 2 从同一 HP bank（1.8 V）引出；载板 PHY 须支持 1.8 V RGMII |
| NXS0506 封装与符号 | **DONE（10-08）** | `pascal:NXS0506GU` + `pascal:Nexperia_SOT1161-1_XQFN-16_1.8x2.6mm_P0.4mm`（Nexperia 回流焊盘图）+ 长方体 3D 模型 |
| NXS0506 锁料 | **PASS（10-08）** | `sourcing-lock.csv` U0601：订货号 `NXS0506GUX`（卷带），JLCPCB/LCSC C27795240，库存 2876，1.07 USD @10 |
