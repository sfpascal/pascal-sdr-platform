# 2026-09-24 — LPDDR4 布线前角点仿真落地

**目标：** 在模型与环境已齐的前提下，搭通可重复的 34/39/44 Ω 角点扫描。

## 决策与约束

1. **不做完整 IBIS 5.0 瞬态**：KiCad KIBIS 以 IBIS 2.1 为主；Micron `z11m` 为 IBIS 5.0，论坛/issue 已知打不开。改用 IBIS 抽取的 Ron=40 / ODT=40 / C_comp≈0.79 pF + 封装 C。
2. **通道**：写方向下降沿，L5 DQ，长度 1–5 in；Z₀ = 34 / 39 / 44 Ω（板厂 ±5 Ω）。
3. **传输线**：ngspice 无损 `T` + 一阶铜损串联 R；Er 默认嘉立创 PP2116 反推 4.25。
4. **判据（pre-layout）**：L≥3 in 时 undershoot ≤15% swing → 本轮通过。

## 结果摘要

- 脚本跑通；图与 JSON 在 `D:\sim\runs\lpddr4_corner\`。
- 44 Ω 角点振铃大于 34 Ω，符合失配预期；未触发 15% undershoot 风险门。
- 属风险评估，非眼图签核。

## 文件

- 新增：`hardware/si/materials.py`、`tline.py`、`lpddr4_corner.py`
- 更新：`hardware/si/README.md`
- 本机输出：`D:\sim\runs\lpddr4_corner\write_falling_corners.png`、`summary.json`

## 下一步

- 读方向对称角点；DQS 差分简化模型
- 布线后回填实长
- 若需真 IBIS 5.0：评估自建 KiCad 补丁或外置转换，或等上游支持
