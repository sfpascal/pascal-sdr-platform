# F13–F15 接口使用契约（2026-10-23）

> 状态：F13 / F14 / F15 **均已 SIGNED（2026-10-24 Fei）**。F15=`COLD`；HOT 仅改版 PLAN。  
> F13：CUSTOM / MCU_PID + F13_FAILSAFE=FULL；**G071_SCOPE=SUPERVISOR_THERMAL**；可行性 [f13-stm32g071-fan-pid-feasibility-2026-10-24.md](f13-stm32g071-fan-pid-feasibility-2026-10-24.md)。  
> **审签包：** [f13-f15-contract-review-packet-2026-10-23.md](f13-f15-contract-review-packet-2026-10-23.md)。  
> 依据：circuit-review F13–F15；[pcb-remediation-plan-2026-10-12.md](pcb-remediation-plan-2026-10-12.md) §7.2–7.4；[connectors-fpc-b2b-fan-2026-10-07.md](connectors-fpc-b2b-fan-2026-10-07.md)；[supervisor-mcu-2026-10-08.md](supervisor-mcu-2026-10-08.md)。  
> 与 F12 并列：F12 管 bring-up 时序（已审签）；本文管人机/装配/热控产品契约。

---

## F13 — 风扇热控（CUSTOM / MCU_PID）— SIGNED

| 项 | 契约 |
|---|---|
| 硬件现状 | 监管 MCU STM32G071：PA6 FAN_PWM（TIM3）、PA15 FAN_TACH；U1203/TPS22918 ON=SYS_PG（MCU 不断 FAN_5V）；KDB0305HA3-00 原厂保证约 **25–100%** PWM，**0% 停转未获保证**；MCU 为 PS I2C0 **从机 0x30** |
| **本板产品路径（SIGNED 2026-10-24）** | **F13=CUSTOM / MCU_PID** + **G071_SCOPE=SUPERVISOR_THERMAL**：低温关 → PID；G071；I²C；FULL；**非**逐轨时序器 |
| 可行性 | Cond. GO 已接受 — [f13-stm32g071-fan-pid-feasibility-2026-10-24.md](f13-stm32g071-fan-pid-feasibility-2026-10-24.md)；**不**宣称 0% 已硬件保证 |
| 安全态（已冻） | MCU 未跑 / PWM 开路 → 开漏高阻 → **全速**（F13_FAILSAFE=FULL） |
| 相对旧 SOFT/HARD | CUSTOM 盖过原 SOFT；断 FAN_5V 仅当首板 0% 不停转时再排 |

**SIGNED（2026-10-24 Fei）：** F13=CUSTOM MCU_PID FAILSAFE=FULL。首板仍须验 0% 真停。实现清单（无代码）：[f13-firmware-impl-checklist-2026-10-26.md](f13-firmware-impl-checklist-2026-10-26.md)。

---

## F14 — TC2050（J0501）pin 9 — SIGNED LABEL

| 项 | 契约 |
|---|---|
| 现状 | pin 9 复用 UART0.RX；标准 Cortex 10-pin 常作 **GNDDetect** |
| **本板契约（已冻 LABEL）** | J0501 为 **Pascal 专用调试定义**，非标准 Cortex 探针口；装配图/丝印注明 |
| 禁止 | **标准 10-pin 探针与外部 UART TX 同时连接** |
| 推荐长期 | UART 迁独立焊盘/小座；pin 9 恢复 GNDDetect（改版项，非本批必改） |

**SIGNED（2026-10-24 Fei）：** F14=LABEL。落地 stub [f14-silkscreen-manual-stub-2026-10-24.md](f14-silkscreen-manual-stub-2026-10-24.md)；SPLIT 不排。

---

## F15 — B2B 扩展口供电（J1301/J1302）— SIGNED COLD

| 项 | 契约 |
|---|---|
| 现状 | 直接引出 SYS / 5V / 3.3V / VCCO；**无逐口限流、无反灌隔离** |
| **本板契约（已冻 COLD）** | **仅冷插拔**；扩展板 **不得独立反供**；上电前先共地、插合完成后再开主机电源 |
| 文档 | 接口规范 + 装配说明写死；丝印/手册警告 |
| 若要热插拔 | 见 DELTA PLAN [f15-hotplug-delta-plan-2026-10-24.md](f15-hotplug-delta-plan-2026-10-24.md)；**未签 HOT**；本修订仍建议 COLD |

**SIGNED（2026-10-24 Fei）：** `F15=COLD；装配 [f15-cold-plug-assembly-note-2026-10-24.md](f15-cold-plug-assembly-note-2026-10-24.md)`。HOT 见 [f15-hotplug-delta-plan-2026-10-24.md](f15-hotplug-delta-plan-2026-10-24.md)（改版备忘，**未**采纳本修订）。

---

## 审签勾选

- [x] **F13=CUSTOM / MCU_PID + FAILSAFE=FULL** — SIGNED 2026-10-24 Fei
- [ ] ~~F13=SOFT / HARD~~（已被 CUSTOM 盖过）
- [x] **F14=LABEL** — SIGNED 2026-10-24 Fei
- [ ] ~~F14=SPLIT~~（不排）
- [x] **F15=COLD** — SIGNED 2026-10-24 Fei
- [ ] ~~F15=HOT~~（本修订不采纳；DELTA PLAN 仅改版）

F13/F14/F15 契约均已冻。跟踪：F13 首板 0%；F14 丝印/手册；F15 装配冷插规范文案。
