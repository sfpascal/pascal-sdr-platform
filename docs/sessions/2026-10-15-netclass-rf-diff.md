# 2026-10-15 RF 差分 netclass 修复

**目标：** 修复布线评估中巴伦侧差分网落在 Default 的漏配。

## 决策与约束

- 新增 netclass **`RF_DIFF`**：对应 Jupiter/本仓巴伦差分奇模 **35–40 Ω**（≈76 Ω 差分）；几何暂用已反算的 **5.4 / 6 / 5.4 mil**（与 `LPDDR4_DIFF_L5` 同值作 L1 起点），**发板前须 L1 coupon 复核**，不得当最终冻结阻抗。
- 座侧 `*_ANT` / `*_SE` / `*_M` 继续 **`RF_50`**。
- `JSYNC.ORX/RX/TX_SYNC*` → **`JESD_100`**；`AD9528_SYSREF_REQ*` 保持 **Default**（不用裸 `*SYSREF*`）。

## 变更

| 文件 | 内容 |
|---|---|
| `hardware/kicad/tools/pcb_rules.py` | `RF_DIFF` class + 24 条差分 pattern + SYNC pattern；`--netclass-only` 应用 |
| `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pro` | 11 classes / 80 patterns |
| `pascal-sdr-min.kicad_pcb` | 网上 netclass 已同步 |
| `docs/specs/pcb-layout-handbook-2026-10-11.md` | 表与 pattern 说明 |
| `docs/specs/pcb-remediation-plan-2026-10-12.md` | § netclass 条款 |
| `docs/specs/pcb-start-readiness-2026-10-12.md` | 快照 |

验收抽样：`RF_DIFF`×24、`RF_50` 座侧×18、`JESD_100` SYNC×8；清单 `D:/pascal-build/pcb/netclass_rf_fix_2026-10-15.json`。

## 文档同步

- 未改原理图；电源树/时钟树 HTML **已查无需改**。
- 未改位号/坐标，位号对照图未重出。

## 下一步

1. 板厂 L1 差分 coupon 确认后回写 `RF_DIFF` 线宽/线距。  
2. 全量「网络→netclass」导出复核其余 Default 高速名。  
3. 关键铜门禁不变：普通/关键布线仍 NO-GO。
