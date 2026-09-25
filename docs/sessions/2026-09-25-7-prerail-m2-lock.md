# 2026-09-25 — 预轨与 M.2 供电定案

**目标：** 解释预算页的 `USER_REVIEW` 标记，并由用户裁定两项电源方案。

## 决策

- `USER_REVIEW` 是评审状态（等用户决定），不是电源通道名。
- **预轨（已锁）**：`TPS62913` #1 → 2.1 V（`2V1_PRE`：1.8V_TX、1.8V_BB+IF、1.8V_AD9545）；#2 → 3.6 V（`3V6_PRE`：3P3V_CLK1、3P3V_VCXO、3P3V_OCXO + 全部 VBIAS）。用户接受 AD9545 与 1.8V_TX 共预轨，放宽了射频/时钟 buck 独立原则；布局上用独立 LDO、铁氧体、星形分支补偿。
- **M.2（已锁）**：案 A，第 3 颗 `TPS62913` @ 3.3 V 从 VIN 出 `3V3_SSD`，供 M.2 + TF。
- `5V_RF` / `5V_CLK` 网名作废。

## 文件

- `docs/specs/power-budget-2026-09-25.md` §3.4、§5.2、§9
- `docs/specs/rf-clk-buck-vcxo-2026-09-24.md` 顶部框
- `docs/specs/power-architecture-2026-09-22.md` §9 第 4 项

## 未决

XPE 复核 MPSoC 核电；AMOLED 电源 IC、F9P / RTC / `VCC_PSPLL` LDO 选型；A0145、9FGV0241 电流补核；D9WRW `AUT:D` 生命周期。
