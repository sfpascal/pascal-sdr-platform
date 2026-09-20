# 2026-09-18 LPDDR4 位宽与容量更正

- 日期：2026-09-18
- 目标：确认系统内存按两片 D9WQZ，并核实位宽与容量。

## 决策与更正

内存维持 **2 × D9WQZ**（`MT53E256M32D2DS-053 AUT`），但规格更正为 **PS LPDDR4 ×32、双 rank、共 2 GB**。

两处原有错误：

1. **位宽**：DS891 明确 PS DDR 控制器对 LPDDR4 只支持 32 位（DDR4/DDR3/DDR3L/LPDDR3 才有 64 位）；UG1075 Table 2-3 的 LPDDR4 受支持配置只有 32 位的 1rank / 1rank+ECC / 2rank / 2rank+ECC。原先"两颗拼 ×64"不成立。
2. **容量**：按 Micron FBGA 标记库，D9WQZ = 256M×32 = 8 Gb = **1 GB**（原记 2 GB）。同时更正 D9WSF 512 MB、D9WRW 2 GB、D9XFS 1 GB ×16。

两颗 D9WQZ 共用 32 位总线、CS0/CS1 分 rank，属受支持配置。带宽约为 ×64 DDR4 方案的一半，双 rank 高速下可能还要降频。已记录但未采用的替代：单颗 D9WRW（2 GB ×32 单 rank，器件数减半）；4 颗 IS46QR16256B 组 DDR4 ×64（带宽翻倍）。

## 改动文件

- `docs/specs/mpsoc-memory-selection-2026-09-16.md`：容量表重算、新增"LPDDR4 只能走 32 位"一节、推荐 BOM 改写
- `docs/specs/minimum-system-hardware-framework.md`：范围表、冻结器件表、电源/框图、PS 外设表
- `docs/specs/current-bom-min-system-map.md`：禁用理由与外购缺口

## 未决

- 4 条 GTH 的 lane 排法未定（发射 200 MHz 与 ORx 并发二选一），ZU4EV 版框架因此尚未落盘。
- `minimum-system-hardware-framework.md` 主控仍写 `XAZU3TEG-1SFVD784Q`，待 lane 方案确定后统一改为 `XAZU4EV-1SFVC784Q`（并预留 XAZU5EV 兼容）。
- LPDDR4 在 XA -1 档的确切上限速率需查 DS925 后写死。
