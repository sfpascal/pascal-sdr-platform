# 原理图开画复查（2026-10-09）

> **2026-10-11：** 01–14 页已经画完。现行电气审查在 [`.pcba-workflow/circuit-review.md`](../../.pcba-workflow/circuit-review.md) 第七轮（`a18e4be`，`USER_REVIEW`：连通性与分压无新缺陷，射频匹配取值和固件约束仍开放）。同日用户确认各器件手头有料，采购不再挡锁定；锁料表 216 行状态均为 PASS，校验器只剩 LPDDR4 EOL 与 SGM3833 NRND 两条生命周期。下文「可画」和 §4 采购表是 10-09 开画时的结论，不要再当成现状。

> 取代 [`schematic-readiness-2026-10-08.md`](schematic-readiness-2026-10-08.md) 的 §1 结论与 §6 门禁；10-08 文档的缺陷闭合记录（D1–D3、§3.1–3.6）仍有效。布局侧阻塞以 [`pcb-readiness-audit-2026-10-08.md`](pcb-readiness-audit-2026-10-08.md) 为准，用户待定项总表以 [`unlocked-items-audit-2026-10-07.md`](unlocked-items-audit-2026-10-07.md) 为准。
>
> 本次覆盖 10-08 之后的三处变更：`NCV59748` → `NCV59744` ×6、VIN 节点 8 × `GRM32ER71H106KA12L`、Nano-Fit 测试口保护 Option A（`LTC4368IMS-2` + `LM74700QDBVRQ1` + `SQJQ900E` + `WSL2726` + `SMAJ24CA` + `BZT52C15-7-F`）。
>
> 方法：脚本 `D:\pascal-build\bom_cover2.py` 把现行 BOM（约 85 项）逐项对到 KiCad 符号（项目库 + 官方库）、封装文件、`docs/datasheet/` 目录和 `.pcba-workflow/sourcing-lock.csv`；小件引脚另用 `D:\pascal-build\pin_check_small.py` 把 KiCad 符号脚号、封装焊盘坐标和手册对照。

## 1. 结论

**画原理图没有卡点，01–14 页都可以开画。** 剩下的事分三类，都不挡画图：

1. **边画边定**：21 路稳压器反馈电阻、`AD9528` OUTn 分配（§3）。01 页 Option A 的 4 个控制脚 10-09 已定（§3.3）。
2. **采购**：~~挡 BOM 冻结~~（10-11 用户确认手头有料，采购不再挡锁定；见文首）。§4 是 10-09 的未进表清单。
3. **布局**：~~壳体 RF 口坐标、板框~~（10-10 已定，10-11 缩为 82 × 96 mm，见 [`board-outline-floorplan-2026-10-10.md`](board-outline-floorplan-2026-10-10.md)），主天线频段仍待用户（§5）。这些挡的是 PCB，不挡原理图。

| 页 | 判定 | 本次变化 |
|---|---|---|
| 01 电源入口 / PD / MCU | **已画**（10-09，拆成 01 / 01b / 01c） | RETRY / FAULT / VCAP / EN 已定（§3.3） |
| 02 数字电源 | **可画** | `NCV59744` ×6，VBIAS 由 `5V_BIAS` 供（`power-budget` §253–258、`power-sequence` §84–85） |
| 03 射频 / 时钟电源 | **可画** | 同上；反馈电阻现算 |
| 04 时钟 | **已画** | OUTn：OUT0=DEV_CLK、OUT5=SYSREF、OUT6=FSYSREF、OUT12=GTH0、OUT13 NC |
| 05 MPSoC 电源/配置 | **已画** | 单元15+9；TPS3808；MODE QSPI32；TC2050 |
| 05b–14 | **可画** | 05 已画；其余无变化 |

## 2. 器件就绪与校验

### 2.1 符号与封装

- **符号**：BOM 全部有符号（项目库 + KiCad 官方）。Option A 新增 4 个项目库符号（`LTC4368IMS-2`、`LM74700QDBVRQ1`、`SQJQ900E` 双单元、`WSL2726`），引脚对手册核过。
- **封装**：锁料表里写的封装全部能在 `pascal.pretty` 或 KiCad 官方库找到。两处要注意：
  - `DM3AT-SF-PEJM5`（TF 卡座）的官方符号没有默认封装，放置时手动指定 `Connector_Card:microSD_HC_Hirose_DM3AT-SF-PEJM5`。
  - ~~`Vishay_PowerPAK_8x8L_Dual`、`R_Vishay_WSL2726_Kelvin` 没挂 3D 模型~~ → 10-10 已挂 `gen_box_step.py` 外形盒（Vishay STEP 有授权限制，仍不入库），见 footprint-audit §5.1。
- `AD9545` 封装 `QFN-48-1EP_7x7mm_P0.5mm_EP5.6x5.6mm` 与 CP-48-13 一致。

### 2.2 锁料表引脚核验回填

锁料表里有 21 行写着 `pinout_verified = no`，实际已在 [`footprint-audit-2026-10-08.md`](footprint-audit-2026-10-08.md) 核过焊盘，只是标记没回填。本次逐颗再核一遍后改为 `yes`，证据写进各行 `notes`：

| 器件 | 核对结果 |
|---|---|
| `Si2302CDS` / `SI2301CDS` | SOT-23：1 G / 2 S / 3 D，与 `Q_NMOS_GSD` / `Q_PMOS_GSD` 一致 |
| `S3225000081040` 晶体 | 1、3 接晶体，2、4 接地，与 `Crystal_GND24` 一致；焊盘 1.4 × 1.2 @ ±1.1 / ±0.85 与手册一致 |
| `OT322524MJBA4SL` 晶振 | 1 三态 / 2 GND / 3 OUT / 4 VDD，与 `XO32` 一致 |
| `BAT54S` | 1 A1 / 2 K2 / 3 K1-A2，与 `Diode:BAT54S`（A / K / COM）一致 |
| `BAT54J` | 1 K / 2 A，与 `D_Schottky` + `D_SOD-323F` 一致 |
| `AD9545` | 项目库符号按手册 p37–40 引脚表生成 |
| `TPD1E10B06`、`PESD5V0F1BL` | 双向 TVS，两端对称 |
| 磁珠 3 款、电感 6 款 | 两端器件（`XGL4020` 丝印起始端接 SW） |
| `FH26W-33S`、`FX23L-60S` | 引脚号 = 焊盘号，按 Hirose 图纸核过 |
| `STM32G071EBY6TR` | 补填封装 `Package_CSP:ST_WLCSP-25_2.3x2.48mm_Layout5x5_P0.4mm`；球位 10-08 按 DS12232 核过（`supervisor-mcu` §3） |

回填后锁料表 49 行全部 `pinout_verified = yes`。`validate_sourcing_lock.py` 仍报的错误都属于采购关口（费用字段、3D 模型、库存不足），见 §4。

### 2.3 手册

10-08 文档 §5 列为"可选"的晶体、晶振、磁珠、`BAT54S` / `BAT54J`、电感、`TC2050` 手册其实已经在 `docs/datasheet/` 下。现行 BOM 只差 `GRM32ER71H106KA12L`（普通 MLCC，规格已写在锁料表，不需要存档）。

## 3. 边画边定

### 3.1 稳压器反馈电阻

`TPS82085` ×7、`TPS62913` ×3、`TPS62916`、`TPS65400` ×4、`NCV59744` ×6，共 21 路。画 02 / 03 页时按手册公式算，取 E96 值后回填 `power-budget` §6。`MPM3860` 已算（10.0 k / 24.0 k）。

### 3.2 `AD9528` 输出分配

画 04 页时按 10-08 文档 §3.2 定 OUTn。约束：只有 OUT0–3 和 OUT12/13 支持 1.25 GHz。`AD9545` → `AD9528` REFA 用哪一路 OUT、怎么做交流耦合，也在这页一起定。

### 3.3 01 页 Option A 控制脚

`vin-protection-stock-eval` §2 已经定了分压（1.40 MΩ / 52.3 kΩ / 41.2 kΩ）、GATE 对地 3.3 nF、G–S 并联 `BZT52C15`。下面 4 处还没写，画 01 页时照手册典型接法补，结果回填 `vin-protection-stock-eval` §5：

- `LTC4368` **RETRY**：选锁存还是自动重试。
- `LTC4368` **FAULT**：开漏输出，接 MCU 空闲脚还是悬空。
- `LM74700` **VCAP** 电容取值。
- `LM74700` **EN**：常开（接 ANODE），还是交给 MCU 控制。

**10-09 画 01b 页时定**（已回填 `vin-protection-stock-eval` §6）：RETRY 22 nF 自动重试（约 120 ms）；FAULT 悬空（MCU 无空闲脚）；VCAP 100 nF / 25 V；EN 接 ANODE 常开。`LTC4368` SHDN 经 100k 接 NF_IN。

## 4. 采购（10-09 快照；10-11 起不再挡锁定）

> 2026-10-11 用户确认各器件手头有料。下面这张表是开画时还没进锁料表的清单，不要再当成现行阻塞。

| 项 | 现状 | 处置 |
|---|---|---|
| `AD9545BCPZ`（U0402） | ~~嘉立创库存 2，锁料表唯一 BLOCKED 行~~ → **10-10 已解：用户手上有存量**，锁料表改 `USER_REVIEW` | 首版客供；登记数量 / 批次 |
| `STM6601CM2DDM6F` | 嘉立创库存 1 / 10 | 代理采购后客供（10-08 已定） |
| `ML414H IV01E` | 锁料表库存 0，客供数量未登记 | 用户确认手头数量 |
| 41 项主料 / 连接器未进锁料表 | `XAZU4EV`、`ADRV9009`、`AD9528`、各路电源芯片、Type-C / M.2 / B2B 连接器等 | BOM 冻结前跑 `$qualify-pcba-sourcing` 补齐 |
| 已知供货风险 | `XAZU4EV` 嘉立创零库存；`SGM3833B` NRND；`ROM1490X` 工厂料号待确认；`CVHD-950X`、`UT12113` 交期；`TPD2S300` 贴片类别 | 见 `unlocked-items-audit` |
| 锁料表 47 行 `USER_REVIEW` | 用户还没逐行批准 | BOM 冻结时批量过 |

## 5. 布局阻塞（不挡原理图）

壳体 RF 口坐标、板框、主天线频段、GNSS 天线方案仍待用户，详见 `pcb-readiness-audit-2026-10-08`。另有一条结构约束：`WSL2726` 所在位置局部净空 ≥ 3.0 mm。

## 6. 门禁

| Gate | 状态 |
|---|---|
| BOM × 符号 × 封装 | **PASS**（DM3AT 放置时指定封装；两个 Vishay 封装无 3D） |
| 引脚核验（锁料表） | **PASS**（49 / 49） |
| 跨电压域接口 | PASS（10-08 闭合，本次变更未引入新跨域接口；`NCV59744` VBIAS 由 5 V 供电，已核） |
| 无源参数 | PARTIAL（§3.1、§3.3，画图时补） |
| 原理图开画 | **01–14 页可开画** |
| BOM 冻结 / 下单 | **本批锁定**（10-11 手头有料；校验器剩 LPDDR4 EOL、SGM3833 NRND，不改型号） |
| PCB 布局 | **BLOCKED**（§5） |
