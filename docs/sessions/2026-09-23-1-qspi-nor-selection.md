# 2026-09-23 — QSPI NOR 丝印查证与选型改正

**目标：** 给出 NOR Flash 的具体丝印；顺带核实 `RW326` 的容量与规格。

## 最重要的发现：`RW326` 不是 Winbond，是 Micron 的丝印码

用 [Micron 官方 FBGA and component marking decoder](https://www.micron.com/sales-support/design-tools/fbga-parts-decoder) 查证：

**`RW326` = `MT25QL256ABA8E12-0AUT`**（256 Mb / 32 MB，**2.7–3.6 V**，TBGA24 6×8 mm，车规 AEC-Q100，−40~+125 °C）

这推翻了本轮早先的判断（当时按 Winbond `W25Q32RW` = 32 Mb 推算，认为"两片仅 8 MB、放不下 bitstream"）：

- **容量其实够**：256 Mb ×2 = **64 MB**，放得下 bitstream（按未压缩预留 16 MB）+ 引导 + A/B 双镜像。
- **厂商也没问题**：Micron 在 AMD AR#65463 的支持厂商族内，`mt25ql256` 在 UG908 的 x8-dual_parallel 列表里。
- **真问题是电压**：型号中的 `L` = 2.7–3.6 V，与我们冻结的 **1.8 V MIO bank 500 不兼容**。

## 修正：`L` → `U`，一个字母

| 丝印 | 订货型号 | 容量（×2） | 电压 | 封装 | 温度 |
|---|---|---|---|---|---|
| `RW326`（原） | `MT25QL256ABA8E12-0AUT` | 64 MB | ❌ 3 V | TBGA24 6×8 | 车规 125 °C |
| **`RW299`（推荐）** | `MT25QU512ABB8E12-0AUT` | **128 MB** | ✅ 1.8 V | TBGA24 6×8 | 车规 125 °C |
| `RW327`（最小改动） | `MT25QU256ABA8E12-0AUT` | 64 MB | ✅ 1.8 V | TBGA24 6×8 | 车规 125 °C |
| `RW193`（降成本） | `MT25QU512ABB8E12-0SIT` | 128 MB | ✅ 1.8 V | TBGA24 6×8 | 工业 85 °C |
| `RW191`（ZCU102 同款） | `MT25QU512ABB8ESF-0SIT` | 128 MB | ✅ 1.8 V | SO16W 300 mil | 工业 85 °C |

**选 `RW299`**：与 `RW326` 同封装、同车规、同温度等级，改动只落在电源网络；容量顺带翻倍到 128 MB（与 ZCU102、Trenz TE0803 一致）。
注：`MT25QU256ABA8E12-0SIT` 在解码器中无结果 —— 256 Mb 的 TBGA24 只有车规版。

## 丝印怎么读

Micron 的 BGA 封装因空间限制**不打完整料号**，顶面第二组 5 位字符即 FBGA 码（`RW299` 这种），通常前面有 `MT` 厂商标，后面跟批次/日期码。SO16W 空间够，一般直接打完整料号。

## 顺带纠正

- **双并 QSPI 占 13 根 MIO**（AR#65463；ZCU102 用 MIO 0–12 佐证），此前记 12 根 → MIO 总计 **~71 / 78**，余量 7 根，ADS7953 与加速度计**必须**挂 PL / I²C。
- **启动模式必须 QSPI32**：>128 Mb 器件 AMD 只在 QSPI32 下验证；QSPI32 双并的镜像搜索上限 512 MB。

## 文件创建 / 变更

- 重写：`docs/specs/qspi-nor-selection-2026-09-23.md`（丝印对照表、型号字段解码、推荐、AMD 约束）
- 新增：`docs/specs/assets/micron-fbga-rw326.png`（解码器查询结果截图存证）
- 更新：`docs/specs/power-architecture-2026-09-22.md`（§6 器件改 `RW299`；§9 待决第 2 条闭合）
- 更新：`docs/specs/handheld-terminal-min-system.md`（§3.3 MIO 修订表）
- 更新：`docs/specs/design-review-2026-09-22.md`（A5 由"容量不足"改为"电压不兼容"并闭合）
- 更新：`docs/specs/README.md`

## 待确认

TBGA24（封装码 12，5×5 阵列）球距与嘉立创 HDI 能力的匹配；`RW299` / `RW193` 的库存与车规溢价；2025.2 烧写器与 FSBL 对 `mt25qu512` 的当期支持；A/B multiboot 分区偏移；两片并联 8 根数据等长与 CLK/CS 对称分支（按 UG1085 QSPI 时序）。
