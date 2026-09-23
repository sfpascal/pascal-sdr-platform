# 2026-09-20 — PS-GTR：Type-C 全速优先

**目标：** 冻结 PS-GTR 分配原则——优先保证 Type-C USB3 Gen1 全速，NVMe 仅利用剩余 lane。

## 决策与约束

- Type-C SuperSpeed = 本芯片能达到的 **USB 3.x Gen1（5 Gb/s）**，不可为加宽 PCIe 而牺牲。
- USB 占 1 lane 后，剩余最多组成 **PCIe Gen2 ×2**（无 ×3）；第 4 lane 不接 NVMe。
- 禁止 NVMe ×4（会关掉 USB3）；GTH Quad 224 仍全部给 JESD。
- 建议映射：GTR0/1 → NVMe，GTR2 → USB0，GTR3 → 打盘/可选 B2B（精确 lane 以 Vivado 合法组合为准）。

## 变更文件

- `docs/specs/handheld-terminal-min-system.md`：§2.2、§3.1、§3.6、§4.1、§8、已决表、§15 覆盖对照同步。

## 待办

- Vivado PS 配置确认 USB+PCIe×2 合法 lane 号与参考钟频率（USB 能否共 100 MHz）。
- 首版 M.2 贴盘与否仍可后定；走线按 ×2 留。
