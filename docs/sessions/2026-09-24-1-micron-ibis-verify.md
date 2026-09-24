# 2026-09-24 — 核验 Micron D9WRW IBIS

**目标：** 检查用户已复制到 `D:\sim\models\micron_d9wrw\` 的两份 zip 是否匹配本板 `MT53D512M32D2DS-053 AUT:D`。

## 结论

| 包 | 判定 | 理由 |
|---|---|---|
| **`z11m-ibis.zip`** | ✅ **用这个** | Die Rev **D**；显式含 `[Component] MT53D512M32D2DS`；200-ball DDP WFBGA 10×14.5×0.8 |
| **`z19m-ibis.zip`** | ❌ 不用 | Die Rev **A**；2Gb `MT53E128M*` 家族，与本板无关 |

仿真首选：`z11m/z11m_1p1v_at.ibs`（1.1 V / AT 温区，对齐 AUT）。

## 文件

- 解压后模型在本机 `D:\sim\models\micron_d9wrw\z11m\`（不入库）
- 更新：`hardware/si/README.md` 缺口表与选用表

## 下一步

- 用 Zynq PS LPDDR4 IBIS + `z11m_1p1v_at.ibs` 跑 34 / 44 Ω 角点瞬态
