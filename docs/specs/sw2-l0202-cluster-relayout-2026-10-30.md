# SW2→L0202 集群重排 — 2026-10-30

> **Authority:** Fei t50u — 可以重拍；人机固定；目标 SW2→L ≤12 mm；assembly 同步；铜仍 NO-GO；不 commit  
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`  
> **Backup:** `D:\pascal-build\pcb\pascal-sdr-min.before-sw2-cluster-20261030-145741.kicad_pcb`  
> **JSON:** `D:\pascal-build\pcb\sw2_cluster_write_result.json`  
> **Time:** 2026-10-30 14:57–14:58 Asia/Shanghai  
> **Write:** True — **TRIAL ≠ 铜 GO**；电源岛 freeze / 入口 / RF / 高速 / placement·发板 **仍 NO-GO**

## 0. 一句话

正面无法在 **不伤 SW1、不碰 AD9545(U0402)/人机** 的前提下把 IHLP-2525 塞进 SW2 西侧口袋。本轮将 **L0202 + C0220 翻到背面**、落在 SW2 投影南侧，**SW2→L pad-min 18.3→5.0 mm（center 19.1→6.0 mm）**，硬 courtyard 对锁定件 **0**；SW 节点需过孔，属 TRIAL 折中。人机未动；assembly 已重生。

## 1. Before / After 距离

| Metric | Before | After | Δ |
|---|---:|---:|---:|
| SW2 pads → L0202 pads (min) | **18.338 mm** | **5.038 mm** | −13.3 |
| SW2 centroid → L0202 center | **19.122 mm** | **5.984 mm** | −13.1 |
| Same side as U0203 SW2 | Front | **Back** | via needed |
| SW1→L0201 (unchanged) | ~10.2 / 10.7 mm | **unchanged** (L0201 未动) | 0 |

目标 ≤12 mm：**达成**（XY）；电气上 SW 铜需 **过孔到背**，最终同面仍优于本 TRIAL（见残余风险）。

## 2. 选用方案与否决项

| 方案 | 结果 | 原因 |
|---|---|---|
| 正面西侧贴 SW2 | FAIL | **U0402 AD9545** 占西口袋；再挤会撞 U0110/U0606/U0307 |
| 正面南侧 + 挪 U0307/L0201 | 条件 hard=0 存在 | 但 L0201 需拉到 ~162 mm 东 → **SW1≈20 mm**，不可接受 |
| 正面东靠（仅挪 L0203） | FAIL | U0303 / L0201 / Y0401 / U0204 堵死 ≤12 mm 槽 |
| **背面近 SW2（本轮）** | **PASS TRIAL** | hard↔locked=0；soft 需让位；SW via |

**落点：**
- `L0202` → **(143.5, 169.5) rot 0° Back**（原 (164, 170) rot 90° Front）
- `C0220`（1.1V Cout）→ **(151.0, 171.0) rot 0° Back**（原 (162, 172) Front）
- `L0201` / `U0307` / `U0402` / 人机：**未动**

## 3. 移动清单

### 3.1 主件

| Ref | before (x,y) side rot | after (x,y) side rot | reason |
|---|---|---|---|
| `L0202` | (164.0,170.0) F 90° | (143.5,169.5) **B** 0° | shorten SW2 loop ≤12 |
| `C0220` | (162.0,172.0) F 0° | (151.0,171.0) **B** 0° | 1V1 Cout follow L0202 |

### 3.2 背面 soft 让位（成功 nudge）

| Ref | after note |
|---|---|
| `C0449`, `C0605`, `C4903` | nudged clear |
| `R0432`, `R0469`, `R0474`, `R0600`, `R0602` | nudged clear |
| `TP0363`, `TP0461`, `TP1436` | nudged clear |

### 3.3 残留 soft overlap（未强拽，免伤邻簇）

`C0448`, `C0523`, `C0526`, `C0912`, `C0920`, `R0302`, `R0354`, `R0406`, `R0473`, `TP0362` — courtyard 仍与 L/C 有 soft 相交；**无硬件冲突**。细排时可再清。

### 3.4 明确未动

- 全部 HMI / `U0501` / `U0701` / `U0901` / 入口结构 / `U0402` AD9545 / `L0201`/`L0203`/`L0204` / `U0203`/`U0204`
- **未** 覆铜、未冻电源岛、未 commit

## 4. Assembly 同步

- `silk_map.py` **exit=0**
- 已更新：
  - `hardware/kicad/pascal-sdr-min/assembly/refdes-top.pdf`（2026-10-30 14:58 Asia/Shanghai）
  - `hardware/kicad/pascal-sdr-min/assembly/refdes-bottom.pdf`（同上；背面 L0202/C0220 已出现）

## 5. 残余风险（门禁）

1. **SW2 过孔电感** — 背面电感对 1.1V 大电流非最优；最终应争取同面（需动 U0402 或更大集群）。本轮 = TRIAL。  
2. **回流 / 岛** — 1.1V 岛与 L6 分割、Kelvin sense 仍按 PDN；**岛 freeze NO-GO**。  
3. **Soft courtyard** — 上表残留；不挡局部 TRIAL 短连。  
4. **热** — 背面电感散热路径变；与下方 PMIC 热窗规划见 §6。  
5. **铜 GO** — 仍 **NO-GO**（高速/RF/入口/电源岛 freeze/发板）。

## 6. 预告：布线模块顺序 skill 前 — 需背面热过孔+铜窗的 PMIC

> Fei：SW2 完成后、**任何新布线开始前**先 skill 化「布线模块/顺序/优先级」；下列供该 skill 录入（本轮仅登记，不布铜）。

| 优先级 | Ref | 器件 | 热过孔 / 背面铜窗 | 备注 |
|---:|---|---|---|---|
| P0 | **U0203** | TPS65400 QFN-EP | EP 下矩阵热过孔 + 背面铜窗 | 四路 DIG 主 PMIC；邻 SW1–4 |
| P0 | **U0204** | MPM3860 | 模块热垫/周边过孔 + 背面铜 | VCCINT；Kelvin SNS 保留 |
| P0 | **U0301** | TPS62916 | 封装热垫过孔 + 背面窗 | RF/时钟预稳压大电流 |
| P0 | **U0302/U0304/U0311/U0303** | TPS62913 | 同上 | 3V6 / 3V3_SSD / 1V65 / 辅轨 |
| P1 | **U0305/U0306** | ADM7154 | EP 热过孔 + 背面铜（已在 B） | 低噪声 LDO；忌 SW 环回流 |
| P1 | **U0312** | ADP1763 | EP 热过孔 + 背面铜（已在 B） | 热角点 OPEN |
| P1 | **U0307–U0310** | NCV59744 | QFN-EP 热过孔 + 背面窗 | 本轮 U0307 仍在 (140,170) F |
| P1 | **U0101/U0102** | TPS25730 | EP 热过孔 | 入口；大电流铜仍 NO-GO |
| P1 | **U0117** | TPS25947 | EP 热过孔 | eFuse；入口簇 |
| P2 | **U0205–U0211** | TPS82085 模块 | 模块推荐过孔阵 | 分散 DIG 负载 |
| P2 | **U0115/U0116** | LTC4368 / LM74700 | 按 EP | 保护路径 |

布线顺序建议（待 skill 定稿，此处草案）：**P0 热窗/EP 过孔 → 电源 SW→L→Cout 短环（含本轮 SW2 via）→ PG/EN/FB → 低速 → RF 近端 stub →（等 S2+）高速**。

## 7. 建议下一步

1. Reload PCB，目视背面 L0202/C0220 与 soft 残留；跑 DRC courtyard。  
2. **先**做「布线模块/顺序/优先级」skill（含 §6 热窗表），**再**开新布线。  
3. 可选：清残留 soft；评估 U0402 微让后 L0202 **回正面**（最终铜更优）。  
4. 说「提交」再入库（本轮未 commit）。

## 8. 修订

| 日期 (Asia/Shanghai) | 内容 |
|---|---|
| 2026-10-30 | 初版：SW2 集群背面落点；assembly 同步；PMIC 热过孔预告 |
