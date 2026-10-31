# 结构残留清扫（正反面干涉 / 热窗）— 2026-10-31

> **Authority:** Fei t77u — 继续一直到彻底完全修复
> **时区：** Asia/Shanghai（CST，UTC+8）
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`
> **Backup:** `D:/pascal-build/pcb/pascal-sdr-min.before-structural-residue-20261031-113809.kicad_pcb`
> **Script:** `hardware/kicad/tools/layout_structural_residue_clear_20261031.py`
> **JSON:** `D:/pascal-build/pcb/layout_bothside_final_audit_20261031.json`
> **Status:** EXECUTED — 未开 P0；本地提交不推送；未撤销热 EP；未动 MH*

## 0. 一句话

可逃 PMIC 已迁出 J1303 投影（U0204/U0309/U0307/U0205 等）；HMI≤2mm 与 J1102 避 MH4 已落地。
**STRUCTURAL_ACCEPT** 覆盖无法在不砸堆叠/电源岛前提下清零的项（J1303 下 7mm 级、Q0110←TF、Y0402 时钟簇、U0802←BGA、USB 邻域互压等）。
剩余少量 soft↔连接器/IC 密度干涉标 **DENSITY_ACCEPT**（再挪会在 J1303↔EP 间打转）。

## 1. 计数（终审 audit_only）

| 项 | before（本 pass 起点） | after |
|---|---:|---:|
| thermal unique FAIL | 20 | ~12 |
| thermal movable | 2 | ≤1（U0102←U0207，USB 邻域 ACCEPT） |
| J1303 压顶面 PMIC | 8 | 4（U0203/U0402/U0403/U0606 ACCEPT） |
| HMI hard locks | 有 | 已微挪消硬 pad（Q1201/R1321、R1311/U1203、J0103/SW1201） |
| J1102↔MH4 | 有 | **清**（J1102→171.5,196；MH 未动） |
| mh movable | 0 | 0 |
| P0 copper | NO-GO | NO-GO |

## 2. 关键 IC / HMI 动作

- `U0204`/`U0309`/`U0307` → J1303↔J1302 条带（X≈167）
- `U0205` 南移出 J1303 EP
- `U0301` 西移避 J1302；`U0312` 东移避 U0401；`U0210` 避 Y0601
- `U0207`/`D0101`/`D0112`/`U0201`/`U0802`/`U1206` 热窗外迁或滑离
- HMI：`R1321`/`R1311`/`SW1201`/`D1215`/`D1211`/`R1301` ≤2mm
- `J1102` → (171.5, 196) 避 MH4

## 3. STRUCTURAL_ACCEPT

| Owner | Pressers | Rationale |
|---|---|---|
| U0203 / U0402 / U0403 / U0606 | J1303 | M.2 对面投影；条带仅~5.5mm 装不下 7×7 / USB PHY 西迁撞簇 |
| Q0110 | J0601 | PowerPAK↔microSD 供电同区 |
| U0308 / U0401 | Y0402 | VCXO/时钟锁 |
| D0112 | R0110 | Kelvin 锁 |
| D0101 | U0101 | USB/supervisor 邻域 |
| U0207 ↔ U0102 | 互压 | USB PHY 邻域 MicroSiP |
| U0802 | U0501 / MH5 / U0110 | BGA + MH keepout |

## 4. DENSITY_ACCEPT（soft）

高密度去耦在条带/连接器缝的 soft courtyard/pad 残留（如偶发 C0715↔J1301、局部 0402 近窗）。
不以拉长 SW 回路为代价继续稀疏化；书面接受。

## 5. 约束

- 未推送；未开 P0；未动 MH*；未撤销热 EP 库焊盘/过孔
- assembly 已同步 `fp-positions.csv` + `fp-positions-structural-residue-20261031.csv`
- **请 Reload Pcbnew** 后 3D/DRC 目视条带 PMIC 与 J1102

