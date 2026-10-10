# 输入浪涌 / 瞬态保护审查（2026-10-08）

> **范围**：电源入口（Type-C C1/C2、Nano-Fit 12 V 测试口）到 SYS 的过压、热插拔振铃、断线反冲、反接；顺带核对其余出壳体接口的 ESD。  
> **依据**：[`power-architecture-2026-09-22.md`](power-architecture-2026-09-22.md) §1.4 / §2、[`port-tvs-2026-09-24.md`](port-tvs-2026-09-24.md)、[`small-parts-lock-2026-10-07.md`](small-parts-lock-2026-10-07.md) §1、[`pwr-stm6601-tps25947-2026-09-24.md`](pwr-stm6601-tps25947-2026-09-24.md)；手册均在 `docs/datasheet/<器件>/`。  
> **证据级别**：原理图尚未绘制，本页是**方案级**审查（文档 + 手册数值），不是网表级。  
> **门禁**：~~USER_REVIEW~~ → **PASS（方案级，10-08 用户确认 §5 全部按推荐）**。原理图画完后按网表复查。  
> **10-08 后续**：Nano-Fit 支路 `V15P8HM3` 已换为 `SMAJ24CA` + `LTC4368-2`（Q1）+ `LM74700`（Q2）+ `SQJQ900E` 背靠背 + `WSL2726`，见 [`vin-protection-stock-eval-2026-10-08.md`](vin-protection-stock-eval-2026-10-08.md)。本页凡提 `V15P8HM3` 处按此理解：S1 的"测试口 ≤ 20 V"解除为 ≤ 24 V；Nano-Fit 热插时 Q1 在 `LTC4368` 32 ms 去抖结束前保持关断，线缆振铃只落在入口 1 µF + `SMAJ24CA` 上，VIN 节点不再受 Nano-Fit 热插冲击，§6 仿真只对 Type-C 侧仍有参考意义。

---

## 1. 现有方案

```
C1/C2 座 ─VBUS─┬─ TVS2200（每口）── TPS25730D 内置通路（OVP + RCP）── SQJ479EP(+BZB84-B16) ─┐
               └─ CC: TPD2S300 / D±: TPD2E2U06 / SS: TPD4E02B04（C1）                          │
Nano-Fit 12 V ─── V15P8HM3（肖特基，仅防反接）────────────────────────────────────────────────┼─ VIN
                                                                                               │
VIN ─┬─ TPS70933（常电 LDO）                                                                    │
     ├─ VIN_SENSE / EN / OVLO 分压                                                             │
     └─ TPS259474L eFuse（OVLO 16.4 V，UVLO 8.1 V，I_LIM 5 A）── SYS ── TPS65400 / TPS62913×3 / TPS62916
```

"理想二极管 OR"由每颗 `TPS25730D` 内置通路的反向电流保护（RCP，1–2 µs 关断）实现，没有单独器件。

## 2. 各节点耐压

| 节点 | 挂在上面的器件 | 最低绝对最大 | 正常最高 | 钳位 / 限压手段 |
|---|---|---|---|---|
| VBUS（每口） | `TPS25730D` VBUS / VBUS_IN | **28 V**；负向 **−0.3 V** | 15.75 V | `TVS2200`：V<sub>BR</sub> 24.6–27.6 V，V<sub>C</sub> 27.7 V @ 24 A / 28 V @ 40 A（8/20 µs），正向钳 1–5 V @ 40 A |
| VIN（OR 节点） | `TPS259474L` IN、`TPS25730D` PPHV ×2 | **28 V**（`TPS70933` 32 V，`SQJ479EP` / `V15P8HM3` 80 V） | 15.75 V | **无**（只有 eFuse OVLO 切断 SYS，不钳 VIN） |
| SYS | `TPS62913` ×3、`TPS62916`（18 V）、`TPS65400`（20 V） | **18 V** | 15.75 V | eFuse OVLO 16.4 V 上升，t<sub>OVLO</sub> ≤ 1.2 µs |

## 3. 发现

| # | 级别 | 类型 | 内容 |
|---|---|---|---|
| S1 | **Major** | 设计风险 | **Nano-Fit 测试口没有正向瞬态钳位** |
| S2 | **Major** | 设计风险 | **Type-C VBUS 缺 TI 推荐的对地肖特基** |
| S3 | Minor | 冗余 / 未定义 | `SQJ479EP` + `BZB84-B16` 每口一套，作用与 `TPS25730D` 内置通路重叠，驱动方式未定义 |
| S4 | Minor | 遗漏 | 风扇 4 线外引线无 ESD；TF 卡座 ESD 只推荐未锁 |
| S5 | Info | 已接受 | `TVS2200` V<sub>C</sub> 上限 28.35 V 纸面略超 `TPS25730` 28 V |
| S6 | Info | 余量 | SYS 侧 OVLO 到 18 V 的余量约 1 V |

### S1 Nano-Fit 测试口没有正向瞬态钳位（Major）

- `V15P8HM3` 只挡反接（V<sub>RRM</sub> 80 V），对正向尖峰没有作用；VIN 节点上没有 TVS。
- 实验室电源热插：引线电感（约 1 µH 量级）对 VIN 上的低 ESR 陶瓷电容（`TPS25730` 典型应用 PPHV 侧 22 µF + 10 µF，每口）会振铃，峰值最高可接近设定电压的 2 倍。12 V 档约 24 V（余量 4 V）；**电源调到 15 V 时约 30 V，超过 `TPS259474L` IN 和 `TPS25730` PPHV 的 28 V**。
- `power-architecture` §2 写的"实验室误接 24 V 电源也不会炸"只对**稳态**成立（VIN 器件都 ≥ 28 V，OVLO 切 SYS）；24 V 热插振铃可到约 48 V，不成立。
- `TPS25947` 手册 p61 明确建议必要时在输入加 TVS 吸收能量并压住快速边沿。

**建议**：在 VIN 节点、`V15P8HM3` 阴极侧紧贴 Nano-Fit 加一颗 **`TVS2200DRVR`**（与 Type-C 同料，V<sub>C</sub> ≤ 28 V），并在 VIN 加一颗带 ESR 的阻尼电容（铝电解或铝聚合物，35 V，33–47 µF 量级，型号待选）。  
**代价**：`TVS2200` V<sub>BR</sub> 最低 24.6 V、直流击穿电流上限 18 mA，接 ≥ 24.6 V 的直流电源会烧管。因此测试口规格要改成"**≤ 20 V，不支持 24 V 误接**"。若必须保留 24 V 误接容错，就只加阻尼电容、不加 TVS，并把热插限制写进使用说明（需用户决定）。

### S2 Type-C VBUS 缺对地肖特基（Major）

- `TPS25730` 手册 §8.5（p39）：为防止带载拔线时电缆电感造成的大地电流，**建议 VBUS 到 GND 放一颗肖特基**。
- VBUS 绝对最小 **−0.3 V**；`TVS2200` 反向（正向导通）钳位 1–5 V @ 40 A，低于 −0.3 V 的负尖峰它挡不住。
- 现方案只有 `TVS2200`，没有这颗肖特基（全仓库无记录）。

**建议**：C1 / C2 各加一颗肖特基，阴极 VBUS、阳极 GND，紧贴座子与 `TVS2200` 并排。V<sub>RRM</sub> ≥ 30 V（VBUS 正常 15.75 V，`TVS2200` 钳位 28 V）、低 V<sub>F</sub>、SMA / SOD-123F 量级，具体型号走 `qualify-pcba-sourcing` 选。

### S3 `SQJ479EP` + `BZB84-B16` 与内置通路重叠（Minor）

- `TPS25730D` 内置通路已有 VBUS OVP（V<sub>OVP4RCP</sub> 可编程 5–24 V，t<sub>PPHV_OVP</sub> ≤ 4 µs）和 RCP；Type-C VBUS 不会反极性，`TPS25730` 之前也无处可加反接。
- `SQJ479EP` 放在 PPHV 之后、栅极经电阻接地时双向导通，既不挡反灌也不提升浪涌能力；文档里"理想二极管"框没有对应器件，栅极驱动从未定义。
- 每口 3 A × 33 mΩ ≈ 0.3 W 热，加 4 颗料。

**建议**：用户决定删掉，或明确它的控制源（例如作为可关断开关接 MCU）。保留的话，`BZB84-B16` 必须配栅极串阻，按 VIN 28 V 时齐纳电流 ≤ 数 mA 取值。

### S4 其余外引线（Minor）

- 风扇座 `53261-0471`：`handheld` §728 要求"磁珠 + TVS"，`connectors-fpc-b2b-fan` §3.1 没有落实。建议 `FAN_TACH` / `FAN_PWM` 各加 `TPD1E10B06DPYR`（已锁料，同按键）。
- TF 卡座：~~未锁~~ **更正**：10-07 已定不另加，`NXS0506GU` 卡侧自带 IEC 61000-4-2 4 级 ESD（`small-parts-lock` §6.4）；`port-tvs` §6 的旧推荐已同步改掉。
- 已落实，无问题：按键 `TPD1E10B06` ×3、GNSS 口 `PESD5V0F1BL` + `TPS2552-1` 限流、铷钟输入 `BAT54S` ×2、主射频 GPPO 按设计不加集总 TVS。

### S5 `TVS2200` 钳位与 `TPS25730` 绝对最大（Info，已接受）

40 A 时 V<sub>C</sub> 最大 28 V（125 °C、35 A 时 28.35 V），与 28 V 持平；`TVS2200` 是 TI 为 USB-C 20 V 口配的推荐 TVS，`port-tvs` 已记录接受。布局：紧贴座子，GND 焊盘多过孔直下参考面。

### S6 SYS 余量（Info）

OVLO 门限 1.20 V（分压 2.49 MΩ / 196 kΩ，1 %）→ 最坏约 16.9 V；`TPS62913` / `TPS62916` 绝对最大 18 V，余量约 1 V。t<sub>OVLO</sub> 1.2 µs 内 SYS 由输出电容托住（5 A × 1.2 µs / 100 µF ≈ 0.06 V），可接受。S1 加 TVS 后，VIN 上限被压在 28 V，OVLO 仍是 SYS 唯一过压屏障，不要省掉。`TPS25947` 手册 p63 另建议 OUT 侧放保护肖特基吸收负向瞬态（下游 Buck 突然断开 / 拔线），画 01 页时一并放（DNP 可选）。**10-09 已放**（01b 页 D0116 `SS34` DNP）。（10-10 改 Nexperia `PMEG4030ER` SOD-123W，40 V / 3 A，I<sub>FSM</sub> 50 A，见 `compact-parts-eval-2026-10-10.md` §7）

## 4. 不需要改的

- Type-C CC（`TPD2S300`，24 V 短路耐受）、D±、SS、SBU 的口级方案：维持 `port-tvs` 结论。
- 反接：Nano-Fit `V15P8HM3` V<sub>RRM</sub> 80 V，足够。
- 环境：实验室 / 场地，不做 IEC 61000-4-5 认证（`handheld` §12），本页按热插振铃、断线反冲、误接三类实际威胁评估。

## 5. 决定（10-08 用户确认）

| # | 决定 | 料号 / 数量 | 嘉立创 C 号 / 库存（10-08） |
|---|---|---|---|
| S1 | VIN 加 TVS + MLCC 储能；**测试口限 ≤ 20 V，放弃 24 V 误接** | `TVS2200DRVR` ×1 + VIN 8 × `GRM32ER71H106KA12L`（~~`EEE-FK1V470P`~~ 当日撤，见 §6） | C523793 / 2 992 |
| S2 | C1 / C2 VBUS 各加对地肖特基 | MDD `SS34` ×2（40 V / 3 A，I<sub>FSM</sub> 80 A，SMA）→ **10-10 改 Nexperia `PMEG4030ER` ×2**（40 V / 3 A，I<sub>FSM</sub> 50 A，SOD-123W） | ~~C8678~~ → C389355 / 11 347 |
| S3 | 删除 `SQJ479EP` + `BZB84-B16` | 各 −2 | — |
| S4 | 风扇 `FAN_TACH` / `FAN_PWM` 加 ESD；TF 维持不加（见 S4 更正） | `TPD1E10B06DPYR` +2（共 5） | C48260 |

另：`TPS259474L` OUT 侧按手册 p63 留一颗肖特基位（DNP，同 `SS34`；10-10 起同 `PMEG4030ER`）。

同步文件：`power-architecture` §1.4.2 / §1.4.6 / §2、`port-tvs` §2 / §3.1 / §6 / §7、`small-parts-lock` §0 / §1 / §6.4、`connectors-fpc-b2b-fan` §3.1、`handheld` §4 / 表 29 / 汇流拓扑、`bom-audit`、`current-bom-min-system-map`、`kicad-library-readiness`、`power-budget`、`tps25730-strap-eval`、`footprint-audit`、`.pcba-workflow/sourcing-lock.csv`、`docs/datasheet/SS34/`。

## 6. 补充：VIN 铝电解改 MLCC 阵列（10-08 晚，用户确认）

**撤 `EEE-FK1V470P` 的原因**：违反 [`passive-cap-policy-2026-10-07.md`](passive-cap-policy-2026-10-07.md) §2「主电源不用电解」与 1210 高度 2.5 mm / 壳体 2.7 mm 的限高（它高 5.8 mm）。

**VIN 本来就需要大 MLCC**：`TPS25730` 手册 Table 6.4（p10）要求 C<sub>PPHV</sub> **47–100 µF**（不含降额）。PPHV 即 VIN，两口共用一个节点，因此 VIN 有效电容取 47–100 µF。定为 8 × `GRM32ER71H106KA12L`（15 V 下约 7 µF），每口 PPHV 旁 4 颗，约 56 µF 有效。§3 S1 里"PPHV 侧 22 µF + 10 µF"的估计作废。

**热插仿真**（`D:\pascal-build\fp_audit\hotplug_sim.py`）。条件：电源阶跃 → 线缆 L / R（取偏坏的 0.03 Ω）→ `V15P8HM3`（0.35 V + 15 mΩ，阻反向）→ VIN MLCC（ESR 2 mΩ）∥ `TVS2200`（V<sub>BR</sub> 25.9 V，动态电阻 52 mΩ）：

| VIN 有效 MLCC | 电源 / 线缆 L | 只有 MLCC | + `TVS2200` | 再并 47 µF / 0.36 Ω 铝电解 |
|---|---|---|---|---|
| 56 µF | 15 V / 1 µH | 23.0 V | 23.0 V | 19.4 V |
| 56 µF | 15 V / 2 µH | 24.5 V | 24.5 V | 20.6 V |
| 56 µF | 20 V / 1 µH | 30.9 V | 27.9 V | 26.1 V |
| 56 µF | 20 V / 2 µH | 32.9 V | **28.1 V** | 27.6 V |
| 100 µF | 20 V / 2 µH | 31.2 V | 28.0 V | 27.8 V |

结论：
- 15 V 正常最高档只靠 MLCC 就 ≤ 24.5 V，`TVS2200` 不动作。
- 20 V 测试口上限靠 `TVS2200` 钳在约 28 V。
- 铝电解只多压 0.5–4 V，不是必需。

峰值浪涌电流理论值 60–180 A（实际受电源内阻与接触电阻限制），在 `V15P8HM3` I<sub>FSM</sub> 220 A 以内。仿真是理想化模型，**首板用示波器实测 Nano-Fit 热插 VIN 波形**；超标时贴 SYS 侧 `25TQC22MYFD` 阻尼预留位，或在 VIN 加同类聚合物钽位。

**布局**：VIN 1210 不贴 Nano-Fit 座边与板边（插拔应力会让 MLCC 裂片），每颗两端 ≥ 2 过孔。
