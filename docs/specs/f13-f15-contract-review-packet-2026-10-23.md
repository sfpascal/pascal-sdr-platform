# F13–F15 接口契约审签包（2026-10-23）

> **目的：** 风扇 / TC2050 / B2B 产品契约审签。  
> **状态：** F13/F14/F15 **均已 SIGNED（2026-10-24）** — F15=`COLD`；G071=`SUPERVISOR_THERMAL`；HOT 仅改版 PLAN。  
> **关联：** 契约 [f13-f15-interface-contracts-2026-10-23.md](f13-f15-interface-contracts-2026-10-23.md)；可行性 [f13-stm32g071-fan-pid-feasibility-2026-10-24.md](f13-stm32g071-fan-pid-feasibility-2026-10-24.md)；F12 已审签 [firmware-bringup-contract-2026-10-23.md](firmware-bringup-contract-2026-10-23.md)；[supervisor-mcu-2026-10-08.md](supervisor-mcu-2026-10-08.md)；[connectors-fpc-b2b-fan-2026-10-07.md](connectors-fpc-b2b-fan-2026-10-07.md)。  
> **禁止：** 因审签改入口/RF/JESD 铜；虚构台架转速；重开供应；**代签 F14/F15**。

---

## 0. 一页结论

| Finding | 现行路径 | 一句话 | 纸面可否关？ |
|---|---|---|---|
| **F13** | CUSTOM/MCU_PID + FAILSAFE=FULL；SUPERVISOR_THERMAL | 低温关 → 升温 PID；G071；I²C↔MPSoC；非逐轨时序器；挂死→全速 | **契约是（已签）**；首板 0% / 固件仍跟踪 |
| **F14** | `LABEL`（已签） | J0501 专用调试；禁标准探针与外部 UART 同接 | **契约是（已签）**；丝印/手册跟踪 |
| **F15** | `COLD`（已签） | 仅冷插拔；扩展板不得反供；HOT 改版见 DELTA PLAN | **契约是（已签）**；装配文跟踪 |

---

## 1. F13 — CUSTOM / MCU_PID — SIGNED

### 1.1 验收标准

| ID | 标准 | 状态 |
|---|---|---|
| F13-A | MCU 闭环热控路径 | **已签** CUSTOM/MCU_PID |
| F13-B | 低温 OFF；升温 PID；G071；I²C↔MPSoC | **已签**（Cond. GO 接受） |
| F13-C | 失效安全 | **已签** F13_FAILSAFE=FULL |
| F13-D | 0% / 真停转 | **OPEN** — 首板 RPM；失败则 FAN_EN 改图 |
| F13-E | 安全态 | **已冻** — 高阻→全速 |

### 1.2 证据

- MCU/风扇/I²C 0x30：[supervisor-mcu-2026-10-08.md](supervisor-mcu-2026-10-08.md)  
- 风扇规格：[connectors-fpc-b2b-fan-2026-10-07.md](connectors-fpc-b2b-fan-2026-10-07.md) §3  
- 温感：[sensor-selection-2026-09-23.md](sensor-selection-2026-09-23.md)  
- 可行性 Cond. GO → 契约签：[f13-stm32g071-fan-pid-feasibility-2026-10-24.md](f13-stm32g071-fan-pid-feasibility-2026-10-24.md)

### 1.3 仍 OPEN（实现）

| 项 | 桶 |
|---|---|
| 固件状态机 / PID / 0x30 / 多主机读温 | 实现 |
| 首板 0% RPM；必要时 FAN_EN 改图 | 首板 / 改图 |

---

## 2. F14 — TC2050 pin 9 — SIGNED LABEL

| ID | 标准 | 关闭所需 |
|---|---|---|
| F14-A | 专用定义 vs 分口 | Fei：LABEL 或 SPLIT |

---

## 3. F15 — B2B 供电 — SIGNED COLD

HOT 若选：见 [f15-hotplug-delta-plan-2026-10-24.md](f15-hotplug-delta-plan-2026-10-24.md)（推荐本修订仍 COLD）。

| ID | 标准 | 关闭所需 |
|---|---|---|
| F15-A | 冷/热插拔 | Fei：COLD 或 HOT |

---

## 4. 门禁

| 门禁 | 影响 |
|---|---|
| RF / JESD / 入口铜 | 不因 F13 签署放行 |
| 供应门 | 已永久关闭 |
| F13 原理图 | 默认不改；0% 实测失败再排 FAN_EN |

---

## 5. 审签清单

**F13（已签）：**

- [x] **F13=CUSTOM / MCU_PID** — Cond. GO 已接受  
- [x] **F13_FAILSAFE=FULL** — 2026-10-24 Fei  
- [ ] ~~SOFT / HARD / FAILSAFE=OFF~~

**F14 / F15（已签）：**

- [x] **F14=LABEL** — 2026-10-24 Fei  
- [ ] ~~F14=SPLIT~~  
- [x] **F15=COLD** — 2026-10-24 Fei  
- [ ] ~~F15=HOT~~（改版备忘）

---

## 6. 纸面动作

1. [x] F13 审签勾选 — 2026-10-24  
2. [x] 矩阵 / 冻结表 F13 → 契约已冻  
3. [x] F14=LABEL；[x] F15=COLD  
4. [ ] 固件风扇状态机 + 0x30（非铜 GO）  
5. [ ] 首板 0% PWM 真停验证  
