# 2026-09-21 — 12V 汇流：PD + Nano-Fit 测试口 → 保护

**目标：** 明确 Type-C 经 PD 得 12 V 后的电流；在进入保护前增加测试电源口（Molex Nano-Fit 105314-1204）。

## 决策与约束

- 拓扑：`USB-C → TPS25730D (12 V) ∥ Nano-Fit 测试 12 V → OR → 保护(OVP/UVLO/OCP/反接) → VIN → 掉电开关 → SYS`。
- 电流：正常 **2.1–2.5 A**（25–30 W）；设计 **3 A 连续 / 4 A 峰值**；PD strap 2.5–3 A。
- 测试座：**105314-1204**（Nano-Fit 直角双排 4P）；+12/GND 建议各 2 针并联。
- PD 与测试口禁止无隔离硬并；用理想二极管 OR 或插拔互锁。

## 变更文件

- `docs/specs/handheld-terminal-min-system.md`：§4.1 电流预算与汇流、§4.12、§5、§11、已决表。

## 待办

- 选定 OR / 保护具体 MPN（LM74700 类 + eFuse / 热插拔）。
- 配对 Nano-Fit 壳体 105308 + 端子 105300；针脚丝印定义。
