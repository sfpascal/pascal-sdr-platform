# F13 CUSTOM / MCU_PID 可行性（2026-10-24）

> **触发：** Fei 2026-10-24：低温关风扇 → 升温自动开 → PID-PWM 随温；温感+风扇控放在 `STM32G071`；经 I²C 与 Zynq UltraScale+ MPSoC 通信。  
> **状态：** **SIGNED（契约层，2026-10-24 Fei）** — F13=CUSTOM / MCU_PID + F13_FAILSAFE=FULL；首板仍须验 0% PWM 真停；实现/台架未关。  
> **供应门：** 已永久关闭 — 本评估不重开 LCSC/AVL/换扇选型。  
> **铜：** 不因本文放行入口/RF/高速铜。  
> **G071 范围：** `G071_SCOPE=SUPERVISOR_THERMAL`（2026-10-24 Fei）— 监管者+热控；非逐轨时序器。  
> **引脚预算：** [stm32g071-pin-budget-2026-10-24.md](stm32g071-pin-budget-2026-10-24.md)（20/20；逐轨 SHORT）。  
> **关联：** [`supervisor-mcu-2026-10-08.md`](supervisor-mcu-2026-10-08.md)、[`connectors-fpc-b2b-fan-2026-10-07.md`](connectors-fpc-b2b-fan-2026-10-07.md) §3、[`sensor-selection-2026-09-23.md`](sensor-selection-2026-09-23.md)、[`f13-f15-contract-review-packet-2026-10-23.md`](f13-f15-contract-review-packet-2026-10-23.md)、[`external-mcu-eval-2026-10-08.md`](external-mcu-eval-2026-10-08.md) §5a。

---

## 0. 一页结论

| 项 | 结论 |
|---|---|
| **总判** | **CONDITIONAL GO** — 架构已按「监管 MCU 控风扇」铺好；Fei 的 MCU_PID 策略**纸面可行**，不要求立刻改关键铜。 |
| **相对旧 SOFT** | Fei 已选 **CUSTOM ≠ SOFT/HARD 二选一**；产品意图改为「低温真关 / 升温 PID」，盖过原「固件≥25%、不承诺 0%」默认包。 |
| **SIGNED** | **是（契约，2026-10-24）** — MCU_PID + FAILSAFE=FULL；首板仍要验 0% 真停（实现桶）。 |
| **失效安全** | **F13_FAILSAFE=FULL（已签）** — MCU 挂死/高阻 → 风扇全速。 |

---

## 1. 现网硬件盘点（与需求对齐度）

### 1.1 已具备（直接支撑 MCU_PID）

| 能力 | 现状 | 出处 |
|---|---|---|
| MCU | `STM32G071EBY6TR`（WLCSP-25，1V8_AON）已锁 | supervisor-mcu §1 |
| PWM | PA6 `FAN_PWM` → TIM3_CH1 → `Si2302CDS` 开漏 → `FAN_PWM_OD`；约 **25 kHz**；MCU 高阻 = MOSFET 关 = **风扇倾向全速** | supervisor §3 / connectors §3.1 |
| TACH | PA15 `FAN_TACH` → TIM2_CH1 输入捕获；上拉 1V8_AON | 同上 |
| 与 MPSoC I²C | MCU **I2C1 从机**挂 PS **I2C0**，应用地址 **0x30**；`MCU_INT`→MIO26 | supervisor §3 / §5.2 |
| 风扇座 / 本体 | ACES `50207-00471-001` + 台达 `KDB0305HA3-00` | connectors §3（供应已冻，不重评） |
| 设计意图 | 「PS 不在时热保护/风扇」列为加 MCU 收益；固件待办含「风扇闭环、I²C 从机寄存器表」 | external-mcu §5a；supervisor §6 |

### 1.2 缺口（条件项，非否决）

| 缺口 | 影响 | 处理 |
|---|---|---|
| `TPS22918` ON = **`SYS_PG`**（10-09 让出原 `FAN_EN` 给双色灯） | MCU **不能**单独断 `FAN_5V`；「关」只能靠 PWM 侧 | 见 §3；真断电源属改图支路 |
| `KDB0305HA3-00` 原厂只保证 **25–100 %** PWM | **0% 停转未获保证**（即原 F13） | 首板测 RPM；失败再开 FAN_EN/串联开关改图 |
| MCU **无空闲 GPIO**；ADC PA3 = `VIN_SENSE` | **无独立 NTC 脚** | 温感走板上已锁数字传感器 + 总线策略（§2） |
| SHT40 / TMP1075×3 在 **PS I2C**；MCU 默认为从机 | MCU 不能「自然」主读温感 | **多主机短窗读** 或 PS 写寄存器（§2 / §4） |

---

## 2. MCU 能力评估

| 子系统 | G071 能力 | 本方案用法 | 判定 |
|---|---|---|---|
| ADC | 12-bit；现 PA3=`VIN_SENSE` | **不**再占 ADC 做 NTC（脚满） | 可 — 改用数字温感 |
| TIM PWM | TIM3_CH1 @ ~25 kHz | 占空比：关断态尽力 0%；PID 带饱和 **25–100%**（与扇规格重叠） | **GO** |
| TIM 捕获 | TIM2_CH1 | FG 闭环 / 堵转检测 | **GO** |
| I²C 从机 | I2C1 @ 0x30 on PS I2C0 | 设定点、模式、遥测、覆盖命令 | **GO** |
| I²C 主机 | 硬件 I2C2→PD1；软 I²C→PD2；I2C1 默认为从 | **短时多主机**：在 `PS_PG` 高且约定窗口内主读 SHT40(0x44)/TMP1075(0x4C–0x4F) | **CONDITIONAL** — 须总线仲裁与固件规范 |
| 片内结温 | 有 | 仅兜底，**不得**作环境/热节流主输入 | 不够单独用 |
| IWDG | 有 | 看门狗复位后引脚默认高阻 → 风扇回全速（与现安全态一致） | 见 §7 |

**温感推荐主输入（不新开供应）：**

1. **进风 / 环境代理：** `SHT40-AD1F-R2` @ 0x44（已锁）。  
2. **热点 max：** TMP1075×3（9009 / 电源 / 手持面）取最大或加权。  
3. **可选：** PS 经 I²C 下发 `T_set` / `mode` / 强制档（覆盖，不替代 MCU 本地闭环）。

---

## 3. 热策略（冷切断 + PID）

```
T_sense = f(SHT40, max(TMP1075*), 可选 PS 覆盖)

若 T_sense < T_off − H/2     → FAN_STATE=OFF   （PWM 尽力 0%；记 RPM）
若 T_sense > T_on  + H/2     → FAN_STATE=PID   （退出 OFF）
若 FAN_STATE=PID             → PWM = saturate(PID(T_sense − T_target), 25%..100%)
若 堵转 / 超温硬限            → PWM=100% 并拉 MCU_INT；必要时经既有 POR_MR 路径（另契约）
```

| 参数（初值，固件可配，I²C 可调） | 建议起点 | 说明 |
|---|---|---|
| `T_off` | ~35 °C（进风） | 「外部环境较低」；首板按噪声/结露再调 |
| `T_on` | `T_off + H` | 避免抖振 |
| `H` 迟滞 | **3–5 °C** | 必选 |
| `T_target`（PID） | ~45–55 °C（热点或合成） | 与机壳/9009 热预算联调 |
| PWM 下限（PID 带内） | **25%** | 对齐扇规格保证区 |
| PWM「OFF」命令 | **0%** | **首板必须测是否真停** |

**与旧 F13=SOFT 差异：** SOFT 禁止把 0% 当产品停转；MCU_PID **产品要求低温关**，故 OFF 为正式态，但硬件保证仍 **CONDITIONAL** 到首板 RPM 证据（或改图断 `FAN_5V`）。

---

## 4. I²C 寄存器草图（MCU 从机 0x30）

> 草图级；最终进 MCU 固件契约。PS = I2C0 master；MCU = slave（多主机读温感时 MCU 短时变 master，见 §5）。

| 偏移 | R/W | 名 | 说明 |
|---|---|---|---|
| 0x00 | R | `STATUS` | bit0 PID_ACTIVE；bit1 OFF；bit2 FAULT_TACH；bit3 SENSOR_STALE；bit4 MULTIMASTER_BUSY |
| 0x01 | R/W | `MODE` | 0=AUTO_PID（默认）；1=PS_OVERRIDE；2=FORCE_OFF；3=FORCE_FULL |
| 0x02 | R/W | `T_OFF_x10` | 关断阈值 ×0.1 °C（有符号） |
| 0x03 | R/W | `T_ON_x10` | 开启阈值 |
| 0x04 | R/W | `T_TARGET_x10` | PID 目标 |
| 0x05–0x06 | R/W | `PID_KP/KI` | 粗量化系数（或索引表） |
| 0x07 | R | `PWM_PCT` | 当前命令 0–100 |
| 0x08–0x09 | R | `RPM` | 由 FG 换算 |
| 0x0A–0x0B | R | `T_INLET_x10` | SHT40 |
| 0x0C–0x0D | R | `T_HOT_x10` | max(TMP*) |
| 0x0E | R/W | `PWM_OVERRIDE` | MODE=1 时有效 |
| 0x0F | R | `FAULT` | 粘滞故障码；写 0xFF 清除（策略另定） |

**MPSoC 侧：** Linux/`lm75`/`sht4x` 仍可读传感器；热节流以 **MCU AUTO_PID 为准**，PS 只调设定点或应急覆盖，避免双环抢权。

---

## 5. 风险与缓解

| 风险 | 等级 | 缓解 |
|---|---|---|
| 0% PWM 仍低速转 | **高（已知）** | 首板测 RPM/电流；失败则改图：恢复 MCU 控 `TPS22918` ON（失效默认开）或等效串联开关 — **本批不假装已关** |
| MCU 多主机与 PS 总线冲突 | 中 | 仅 `PS_PG=1`；限制窗口；冲突重试；`SENSOR_STALE` 超时则偏安全（提高 PWM） |
| PS 未起时无温感 | 中 | 多主机在 DIG 起来后即可；此前保持 OFF 或保守低速策略写进固件（建议：**传感器无效 → 不盲目全速**，除非超温硬限来自别路径） |
| MCU 固件挂死 | 中 | IWDG；引脚高阻 → **全速**（现安全态）；与「低温关」在挂死场景冲突 — **见 §7** |
| EMI（25 kHz 开漏） | 低 | 现状已按 Intel 4 线；短环、座侧 TVS 已有 |
| 风扇座热插拔 | 低 | 非热插设计；`SYS_PG` 门控供电；文档禁带电拔 |
| 双色灯 vs FAN_EN | 低 | 10-09 已取舍；真关电源要再占脚或改封装，属改图 |

---

## 6. 相对旧 F13=SOFT 的增量

| 层 | SOFT（旧默认） | MCU_PID（Fei CUSTOM） |
|---|---|---|
| 产品 | 不承诺硬件 0% 停转；固件≥25% | **低温 OFF**；升温后 PID；OFF 为正式态 |
| 控制者 | 未强调（可 PS 或 MCU） | **必须 STM32G071** |
| 温感 | 未绑 | **MCU 侧闭环**（数字传感器 + I²C） |
| 原理图 | 可不改 | **默认可不改**；仅当 0% 实测失败才改 FAN_EN 类 |
| 安全态 | 开路→全速 | **默认保持**（除非 Fei 改 §7） |
| 审签 | `F13=SOFT` | `F13=CUSTOM` / 路径标签 **`MCU_PID`**；确认本评估后再 SIGNED |

**固件增量：** 迟滞状态机 + PID + FG 监测 + 从机寄存器 +（推荐）I²C 多主机读 SHT40/TMP1075。  
**原理图增量（默认零）：** 无。可选分支：U1203 ON 改 MCU 开漏可控（失效上拉/默认开）— 对齐旧 HARD 精神，但服务的是「真 OFF」而非仅 0% 占空比。

---

## 7. 失效安全极性（须 Fei 一票）

| 选项 | MCU 挂死 / 复位默认 | 优点 | 缺点 |
|---|---|---|---|
| **A（推荐，保持现状）** | 高阻 → **全速** | 过热最安全；与现原理图/F12 同向 | 低温挂死时可能吵、费电 |
| **B** | 尽力关（PWM 低或未来断电） | 安静、省电 | **过热时风扇可能停** — 须另加硬件超温断电，本板未作为风扇失效主路径 |

**已签（2026-10-24 Fei）：F13_FAILSAFE=FULL（A）。** B 不进本板契约。

---

## 8. GO / CONDITIONAL / NO-GO

| 判定 | 含义 |
|---|---|
| **CONDITIONAL GO → 契约 SIGNED** | MCU_PID + FAILSAFE=FULL 已冻（2026-10-24）；不宣称 0% 硬件保证；首板 RPM 仍 OPEN。 |
| 纸面关 finding | **已办（2026-10-24）** — 矩阵/冻结表/审签包已标契约已冻；实现/首板跟踪。 |
| 何时仍保持 OPEN（实现） | 首板：0% RPM、PID 阶跃、多主机读温、I²C 覆盖、堵转。 |
| **NO-GO 触发** | Fei 要求「无首板、无改图也必须硬件保证断电停转」且拒绝 CONDITIONAL — 则须先排 FAN_EN 改图，否则本路径 NO-GO。 |

---

## 9. 下一步（签署后）

1. ~~Fei 确认 Cond. GO + FAILSAFE~~ → **已完成（FULL，2026-10-24）**。  
2. 固件：风扇状态机 + 0x30 寄存器 + 多主机读温（仍非铜 GO）。  
3. 首板：验 0% PWM 是否真停；失败再排 FAN_EN 改图。  
4. F14/F15：**仍未签**。


---

## 10. 修订

| 日期 | 内容 |
|---|---|
| 2026-10-24 | 初版：CUSTOM/MCU_PID；CONDITIONAL GO |
| 2026-10-24 | **SIGNED**：MCU_PID + F13_FAILSAFE=FULL；首板 0% 仍跟踪 |
| 2026-10-24 | Fei 锁定 `G071_SCOPE=SUPERVISOR_THERMAL`（与引脚预算一致） |
