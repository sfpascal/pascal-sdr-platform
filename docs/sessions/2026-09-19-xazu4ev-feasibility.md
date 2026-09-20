# 2026-09-19 XAZU4EV 最小系统可行性冻结

- 日期：2026-09-19
- 目标：对「10 层 + 4 GTH(2TX2RX) + 双片 LPDDR4×32」给出完整可行性分析并冻结基线。

## 决策

- MPSoC：`XAZU4EV-1SFVC784Q`（预留 XAZU5EV 同焊盘）
- JESD：4 PL GTH，2TX+2RX；TX 重打包 L=2 可支撑约 200 MHz 全双工；放弃并发 ORx
- 内存：维持 2 × D9WQZ，×32 双 rank，共 2 GB（非 ×64）
- PCB：10 层可行（条件通过）；叠层与分割规则写入可行性分析
- 主文档基线从「8 GTH / SFVD784」改为上述方案；8 GTH 降为另一产品线

## 改动文件

- 新增 `docs/specs/xazu4ev-min-system-feasibility.md`
- `docs/specs/minimum-system-hardware-framework.md`、`te0820-xazu4ev-lpddr4-reference.md`、`docs/specs/README.md`

## 下一步

原理图按冻结器件开画；Talise/HDL 改 4 lane；投板前做 LPDDR4 眼图与 PDN 仿真。
