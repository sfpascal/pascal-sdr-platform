# 摆放可布性评估（尤其电源）— 2026-10-30

> **Authority:** Fei t48u — 人机固定；评摆放是否适合布线（重电源）；不合理可小幅调；不抬铜 GO；不 commit  
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`（post cy-review 2026-10-30）  
> **JSON:** `D:/pascal-build/pcb/placement_routability_eval_20261030.json`  
> **Script:** `hardware/kicad/tools/placement_routability_eval_20261030.py`  
> **Time:** 2026-10-30 14:34:55 Asia/Shanghai  
> **Write:** True — **TRIAL ≠ GO**；电源岛 freeze / 入口 / RF / 高速 / placement·发板 **仍 NO-GO**

## 0. 一句话

人机未动。电源：SW1/3/4 与 U0302/U0304 可局部 TRIAL；SW2≈19 mm 需集群重排（本轮未硬挪 L0202）；Cout/C0401/L0305 小挪已落盘。入口/HS 仍 BLOCKED；总体可开 TRIAL、不可冻铜。

## 1. 总体能否开 TRIAL 布线？

- **总体：** **CONDITIONAL — can start TRIAL on READY zones; SW2/cluster still NEEDS_MOVE**
- **含义：** 可继续/加强 **局部 TRIAL**（低速、电源 SW→L→Cout 短连、RF 近端 stub）；**不能**冻铜、不能当发板铜。
- **人机：** 未动（J120*/SW120*/D12*/Q120*/R130x KEEP）。

## 2. 分区裁决

| Zone | Verdict | SW→L mm | Cout mm | Issues / notes |
|---|---|---:|---:|---|
| SW1→L0201→5V_DIG | **READY_TRIAL** | 10.234 | 4.123 | SW→L 10.2 mm longish |
| SW2→L0202→1.1V | **NEEDS_MOVE** | 18.971 | 2.828 | SW→L 19.0 mm >12 |
| SW3→L0203→1.8V_DIG | **READY_TRIAL** | 4.794 | 6.89 | — |
| SW4→L0204→3.3V_DIG | **READY_TRIAL** | 4.604 | 3.606 | — |
| U0302→L0302→3V6_PRE | **READY_TRIAL** | 3.828 | 4.243 | — |
| U0304→L0304→3V3_SSD | **READY_TRIAL** | 9.529 | 5.454 | SW→L 9.5 mm longish |
| U0311→L0305→1V65_PRE | **READY_TRIAL*** | 2.246 | 1.696 | 已出 RF；中心距 2.2 mm 但仍 **跨面** → TRIAL 可过孔；最终同面 = 细排 NEEDS_MOVE |
| U0204 MPM3860 / VCCINT | **READY_TRIAL** | — | — | local module OK; Kelvin SNS + L6 island freeze still NO-GO |
| F24 entry (U0101/U0102/J010*) | **BLOCKED** | — | — | entry final copper NO-GO until UIS; local TRIAL stubs only; structure LOCKED |
| RF near-end (π/choke) | **READY_TRIAL** | — | — | local stubs OK; long RF/antenna NO-GO; F28/F29 board-sim OPEN |
| HS fanout (JESD/LPDDR/GTH) | **BLOCKED** | — | — | S1=COND only; final HS copper NO-GO; corridor rules draft allowed |
| LS corridors | **READY_TRIAL** | — | — | continue avoid HS corridors; not freeze |

## 3. 电源详评

### 3.1 TPS65400（U0203）四路

| Rail | SW→L | L pose | Cout | 结论 |
|---|---|---|---|---|
| SW1→L0201→5V_DIG | 10.234 mm same | (148.0,171.0) F | C0213 @ 4.123 mm | see verdict table |
| SW2→L0202→1.1V | 18.971 mm same | (164.0,170.0) F | C0220 @ 2.828 mm | see verdict table |
| SW3→L0203→1.8V_DIG | 4.794 mm same | (157.0,165.0) F | C0569 @ 6.89 mm | see verdict table |
| SW4→L0204→3.3V_DIG | 4.604 mm same | (157.0,160.0) F | C0233 @ 3.606 mm | see verdict table |

**关键缺口：**

1. **SW2→L0202 ≈ 19 mm** — 电感在 U0204 湾右侧；SW2 焊盘在 U0203 左侧。courtyard 仿真：在 ≤12 mm 内 **无 hard=0 落点**（撞 L0201/U0203/L0203/U0402）。→ **NEEDS_MOVE（集群）**：需与 L0201 微让位或缩小/改向后重排，**本轮不硬拽**。
2. **5V_DIG / 1.1V / 3.3V_DIG 本体 Cout 曾远到 16–30 mm** — 本轮已把 C0213/C0220/C0233 拉近对应 L（见 §5）。
3. **C0401（SYS Cin）压 L0202 courtyard** — sticky 不远拽；本轮清到 U0204 邻域，仍留电源湾。
4. **PG/EN/FB/COMP/SS** — 集中在 U0203 周边 ≤12 mm 阻容偏少；补偿网络精排仍属 F25-PWR 纸面，不挡局部 TRIAL。
5. **Sense / 回流** — VCCINT Kelvin（R0517）与 L6 分割仍按 PDN 文；**岛 freeze NO-GO**。
6. **热 keepout** — ADP1763/ADM7154 热角点仍 OPEN；摆放未宣称热 OK。

### 3.2 RF/时钟预稳压

- **U0302→L0302→C0458**：短，**READY_TRIAL**。
- **U0304→L0304→C0417**：短，**READY_TRIAL**。
- **U0311→L0305**：曾跨面且 L 在 RF 边界（y≈130.3）；write 后 L0305+C0429 南移出 RF、靠拢 U0311（仍跨面，靠过孔，短于原 RF 冲突）。→ 写后复评为 **READY_TRIAL（跨面可接受于 TRIAL）**；最终同面更优留给细排。
- **L0301（1P3_RF）** 在 RF 边界北侧电源感 — **Fei eyes**（勿与 RF 变压器混淆）。

### 3.3 入口 F24

- U0101/U0102/J010* 结构 **LOCKED**；跨度约 24×14 mm。
- **BLOCKED** 最终大电流铜（UIS OPEN）；局部 pad stitch TRIAL ≠ GO。

### 3.4 与 RF/HS 冲突

- 电源感 **L0305** 侵 RF y&lt;130.5 → 本轮南移缓解。
- L0202 东偏不直接挡 JESD/LPDDR 走廊，但拉长 1.1V 岛，不利 L6 1.1V 分区；集群重排时优先向 U0203 左/南靠拢且避 U0501 courtyard。

## 4. 其它簇（简）

| 簇 | 裁决 | 说明 |
|---|---|---|
| RF 近端 | READY_TRIAL | π/100pF/choke stub；无天线长线 |
| HS | BLOCKED | 等 S2–S6 / Fei 铜 GO；S1=COND 仅规则草稿 |
| LS | READY_TRIAL | 续避走廊 |
| CY soft 残留 | OPEN | R0488↔U0308 等；不挡电源 TRIAL 主路径 |

## 5. 本轮移动（HMI-safe）

**Backup:** `D:\pascal-build\pcb\pascal-sdr-min.before-pwr-routability-20261030-143431.kicad_pcb`  
**Assembly sync:** `silk_map.py` exit=0 — regenerated `hardware/kicad/pascal-sdr-min/assembly/refdes-top.pdf` and `refdes-bottom.pdf` (2026-10-30 14:34 Asia/Shanghai) after footprint moves.

| Ref | before (x,y) side | after (x,y) side | d mm | reason |
|---|---|---|---:|---|
| `C0213` | (178.63,177.645) F | (149.0,175.0) F | 29.748 | pull_5V_DIG_Cout_near_L0201 |
| `C0220` | (174.095,182.395) F | (162.0,172.0) F | 15.948 | pull_1V1_Cout_near_L0202 |
| `C0233` | (171.945,185.895) F | (159.0,157.0) F | 31.662 | pull_3V3_DIG_Cout_near_L0204 |
| `C0401` | (164.395,167.495) F | (162.0,165.0) F | 3.458 | clear_SYS_Cin_from_L0202_courtyard |
| `L0305` | (170.94,130.273) B | (172.5,139.0) B | 8.865 | exit_RF_zone_toward_U0311 |
| `C0429` | (170.445,131.895) B | (172.005,140.622) B | 8.865 | follow_L0305_1V65_Cout |

### 明确未做

- **未动 L0202**（无 ≤12 mm hard=0 槽；需集群方案）
- **未动** 任何 HMI / U0501 / U0701 / U0901 / 入口结构件
- **未** 覆铜、未抬电源岛 freeze、未 commit

## 6. 建议下一步（摆放）

1. **Fei / board：** 规划 **L0202+L0201** 微让集群，目标 SW2→L ≤8 mm、同面。  
2. Reload DRC；确认 Cout 拉近后 soft courtyard。  
3. 可选：U0311/L0305 **同面**化（现 TRIAL 跨面）。  
4. 续 LS TRIAL；HS/RF 长线仍 SKIP。

## 7. 门禁（不变）

| Gate | Status |
|---|---|
| 电源岛最终铜 / freeze | **NO-GO** |
| 入口大电流铜 | **NO-GO** |
| RF / 高速最终铜 | **NO-GO** |
| placement freeze / 发板 | **NO-GO** |
| 局部 TRIAL 短连 | **允许**（≠ GO） |

## 8. 修订

| 日期 (Asia/Shanghai) | 内容 |
|---|---|
| 2026-10-30 | 初版：post-CY 可布性；电源环长；小幅 Cout/L0305/C0401；assembly 同步 |

