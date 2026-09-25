# 2026-09-25 — SDR 整体方案复盘

**目标：** 复盘全部冻结页，找矛盾与电气边界异常，给出原理图前置步骤。

## 决策与发现

- 架构无硬冲突。异常分两类：**文档漂移**（技能/闸门/能力表/固件 README 仍是 9-20 前旧值：2×D9WQZ、12 V、SMA、PHY、xazu2eg/3eg）与**未写入的电气边界**。
- 电气边界（DS925 v1.30 Table 97 核过）：`-1` 档 >6.25 Gb/s 必须 32/40-bit 内部数据路径，VCCINT 0.85 V，禁 -1LI/0.72 V；QPLL0 下限 9.8 Gb/s 对 9.83 只余 0.3 %，PLL 选择要写死。`F_GTHMAX(-1)=12.5` 与文档一致。
- 待查表：AD9545 XOA 对 3.3 V CMOS 的摆幅上限；TPS62916 15 V→1.3 V 最小导通时间；OCXO 预热 0.45 A 在 5V_CLK 后 LDO 上 ≈0.77 W（建议改由 3.3 V 数字轨供 OCXO）。
- 新提出：仅 5 V 主机时的「PS 维护模式」、GNSS 与 TX 同边的屏蔽罩/SAW、近正方形 100 mm 板的握持方式（USER_REVIEW）。
- 主文档不逐行重写，改在 §0 加「现行值速查表」压过旧值。

## 文件

- 新建 `docs/specs/design-review-2026-09-25.md`
- 改 `.cursor/skills/pascal-sdr-pcb/{SKILL,sdr-gates,competency-map}.md` 冻结基线
- 改 `firmware/README.md` 目标器件、`minimum-system-hardware-framework.md` GPPO→SSMP
- 改 `handheld-terminal-min-system.md` §0 速查表；`docs/CATALOG.md`、`docs/specs/README.md` 目录

## 未决 / 下一步

按评审页 §4：1 电流预算 → 2 LDO/LP87524 分配 + OCXO 供电 + 1.3 V buck 拓扑 → 3 周边电源电平 → 4 保护链与 PD strap → 5 XOA 幅度与 GTH PLL 写契约 → 6 连接器 → 7 sourcing-lock → 9 建 KiCad 工程。
