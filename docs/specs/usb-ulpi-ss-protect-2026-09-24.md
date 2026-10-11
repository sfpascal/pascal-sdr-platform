# USB：ULPI 用 USB3320 评估 + SuperSpeed 保护（2026-09-24）

> **10-08 接口审计更正（[`io-interface-audit-2026-10-08.md`](io-interface-audit-2026-10-08.md) §3 #5–#7、§4）**：
> - `USB3320`：**VDD18 与 VDDIO 短接 1.8V_DIG**（VDD18 = 0 时 VDDIO 绝对最大仅 0.7 V）；REFSEL[2:0] = **111**（24 MHz，三脚接 VDDIO）；device-only 模式下 ID 接 VDD33（现网 `3.3V_DIG`），不悬空。
> - `USB3320` VBUS：R<sub>VBUS</sub> **10 kΩ**（Table 5-7 仅设备）+ VBUS 脚约 **5.6 V 稳压管**到地：芯片断电时内部 OVP 不工作，15 V PD 会经分压在脚上形成约 13 V（绝对最大 6 V）。
> - `HD3SS3212`：VCC 3.3V_DIG，SEL **10 kΩ 上拉到 3.3V_DIG**（Rev F 无内部下拉），接 `TPS25730` PLUG_FLIP（开漏，高 = 插反）；SEL 高 = A → C，**C 口接 TX2/RX2，B 口接 TX1/RX1**；OEn 接 GND。
> - `TPS25730`：FAULT_IN 10 kΩ 上拉到本口 LDO_3V3；CAP_MIS 悬空。`TPD2S300`：VM 短接 VPWR，FLT 悬空。

ZU+ 的 USB0 拆成两截，**不能**用一颗 PHY 兼顾。

```
PS USB0 控制器
 ├─ SuperSpeed ── PS-GTR 1 lane ──► 翻转 mux ──► 低电容 ESD ──► Type-C C1 SSTX/SSRX
 └─ USB 2.0  ── ULPI 12 MIO ──► USB3320 ──► ESD ──► Type-C C1 D+/D-
```

CC / VBUS 已由 **`TPS25730D`** 接管。数据首版只在 **C1**；C2 供电，`TUSB1044` 岛按可施工预留（电源架构 §1.4.5）。

---

## 1. SuperSpeed 保护（推荐，C1 贴装）

GTR 差分本身不耐热插拔与 IEC 接触放电。保护在 **连接器侧**，不要加在 GTR 球旁边。

| 层 | 订货号 | 作用 | 数量（C1） |
|---|---|---|---|
| 翻转 mux | TI **`HD3SS3212IRKSR`** | 正反插 2:1，10 Gbps 无源开关；**SEL 接 `TPS25730` 翻转 GPIO** | 1 |
| SS ESD | TI **`TPD4E02B04DQAR`** | 4 路、**0.25 pF**，专为 USB3 / Type-C；座子立刻背后、flow-through | 1 |
| TX 隔直 | **100 nF X7R 0402**（10-07 改：阻容最小 0402；原写「NP0 0201」，100 nF 无 NP0 0201） | GTR TX 对；靠近发送端 | 2 |

**不要**在 C1 再贴一颗 `HD3SS3220`：它自带 CC 控制器，会和已锁的 `TPS25730D` **抢 CC**。旧文「HD3SS3220 类」只表示翻转功能，实现改成 **3212 + PD GPIO**。

升级两口都走数据：C2 岛改贴 `TUSB1044RNQR`（线性 redriver + mux，同样 **不占 CC**）。首版 C1 **不必**上 1044（方案 A 无额外插损）。

口级慢速保护（与 SS 分开，C1/C2 各一套）**已锁**，见 [`port-tvs-2026-09-24.md`](port-tvs-2026-09-24.md)：

| 网 | 订货号 | 为何不是 SS 那颗 |
|---|---|---|
| D+/D− | **`TPD2E2U06DRLR`**（1.5 pF） | 电容可吃 USB2，保护 USB3320 |
| CC1/CC2 | **`TPD2S300YFFR`** | 要扛 short-to-VBUS，不是 5.5 V ESD |
| VBUS | **`TVS2200DRVR`**（22 V 单向 Flat-Clamp） | `TPD4E02B04` 只耐 3.6 V，**禁止**上 15 V VBUS |
| SBU | 1 MΩ 下拉，不贴阵列 | 首版无 DP Alt Mode |

LCSC（2026-09-24）：`HD3SS3212IRKSR` **C544517**；`TPD4E02B04DQAR` **C106794**；`TVS2200DRVR` **C523793**；`TPD2S300YFFR` **C2650411**；`TPD2E2U06DRLR` **C1972959**。

`[SPEC]` SS 90 Ω 差分；ESD 封装内走线不绕；mux 贴 GTR 与座子中点偏座子；SSC 仍关（§3.6）。

---

## 2. USB 2.0 PHY：可以用 `USB3320` 评估

**可以。** TE0820-05 就是 `USB3320C-EZK`（`USB-PHY.SchDoc`）。它只做 **Hi-Speed ULPI**，与 PS-GTR SuperSpeed 无关。

| 项 | 值 |
|---|---|
| 评估 / 首版订货号 | Microchip **`USB3320C-EZK-TR`** |
| 封装 | QFN-32-EP 5×5 |
| LCSC | **C132156**（页写约 1.2 万现货） |
| VDDIO | **1.8 V**（对齐本板 MIO bank） |
| VDD33 / VBAT | 3.3 V |
| 参考钟 | 外置 24 MHz 晶振最省事；TE0820 用 52 MHz MEMS + `REFSEL`，本板评估优先 **24 MHz 晶体** |
| 角色 | UFP 设备；`ID` 按 ULPI 设备模式绑；**不要**当 Host 往口里灌 VBUS |

评估时必须同时有：ULPI 12 根到 USB0 固定 MIO、`RESETB` 晚于 1.8/3.3、`RBIAS` 按手册、D± 经 `TPD2E2U06` 进 C1。没有 SuperSpeed mux + ESD，只能测到 USB2 回落，测不了 5 Gb/s。

2026-10-12 原理图整改：

- USB3320 pin 23 `ID` 在 device-only 模式直接接 `3.3V_DIG`（VDD33），不再悬空。
- `ULPI_DATA[7:0]` 与 `ULPI_STP` 在 MPSoC 端各串 30 Ω（R0730–R0738）；`ULPI_CLK` 保持 PHY→MPSoC 直连。
- SD CLK/CMD/DATA0–3 的 R0720–R0725 保持 0 Ω调试位；NXS0506GU 已在 A/B 两侧内置约 22.5 Ω / 15 Ω串阻，不再叠加首装 30 Ω。最终阻值仍以首板波形/SI 为准。

量产若要换更新的 ULPI（`USB3343` 一类）再走替代门；**评估板就用 3320**，和 TE0820 / Xilinx 例程对齐。

---

## 3. 不要选的

| 候选 | 原因 |
|---|---|
| 用 USB3320 走 SuperSpeed | 脚上没有 SS；SS 只在 GTR |
| `HD3SS3220` 与 `TPS25730` 并联 CC | 双主 |
| `TPD4E05U06` / 普通 5 V TVS 护 SS | 电容偏大，或耐压不够 |
| `TPD4E02B04` 护 VBUS | 击穿远低于 15 V |
| `SMAJ18A` / `TVS1800` 护 VBUS | Vc 超 28 V，或 18 V 误钳 15 V PDO |
| 库存 USB-A 座代替 Type-C | 已禁 |

---

## 4. 门禁

| 项 | 状态 |
|---|---|
| ULPI 评估料 | **PASS**（`USB3320C-EZK-TR`） |
| C1 SuperSpeed 保护栈 | **PASS**（3212 + TPD4E02B04） |
| C2 数据 | 仍预留，不挡评估 |
| VBUS / CC / D± 口级套件 | **PASS**（`TVS2200` + `TPD2S300` + `TPD2E2U06`） |
