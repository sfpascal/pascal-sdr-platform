# 2026-09-17 库存内存 vs D9WQZ

- 日期：2026-09-17
- 标题：库存是否有比 D9WQZ 更合适的内存颗粒
- 目标：在 `current_bom.xlsx` 全表检索 DRAM，对照已冻结的 2×D9WQZ LPDDR4。

## 决策与约束

- 产品最小系统仍要 **PS LPDDR4 ×64**（`XAZU3TEG-SFVD784`）。
- 库存 **没有** LPDDR4 / DDR4，也 **没有** D9WQZ 本体。
- 库存 DRAM 只有 LPDDR2 拆机、DDR3 ×16、SODIMM 512 MB、SRAM/Flash；都不能替代 D9WQZ。
- 结论：**继续外购 2 × `MT53E256M32D2DS-053 AUT`（D9WQZ）**。不要为消化库存改成 DDR3/LPDDR2。

## 改动文件

- `docs/specs/current-bom-min-system-map.md`：补「内存复核」表
- 本会话存档

## 未决 / 下一步

- 下单前核 D9WQZ 温度档（AUT）与封装焊盘是否按 Micron 200-ball DS
- 若改买更大容量，需成对相同 ×32（例如两颗 D9WRW），库存里同样没有
