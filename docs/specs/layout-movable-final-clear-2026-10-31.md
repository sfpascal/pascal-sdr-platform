# 可动终清 — thermal/hard-pad → 0（严守 1.5 mm 边带）— 2026-10-31

> **Authority:** Fei t78u 续 — movable thermal/hard-pad final clear；edge ≥1.5 mm
> **时区：** Asia/Shanghai（CST，UTC+8）
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`
> **JSON:** `D:\pascal-build\pcb\layout_movable_final_clear_20261031.json`
> **Status:** EXECUTED — gates PASS；未开 P0；本地提交不推送；未动 J1303/MH*/FID*/BGA/Y*

## 0. 一句话

从 `37022e1` 续清：thermal movable **5→0**；movable hard pad **2→0**；edge movable **保持 0**；thermal unique FAIL **12→8**（均为 STRUCTURAL_ACCEPT）；hard cy **→12**（DENSITY_ACCEPT）。

## 1. Success gate

| Gate | Result |
|---|---|
| thermal movable = 0 | PASS |
| movable hard pad = 0 | PASS |
| edge movable = 0 | PASS |
| mh movable = 0 | PASS |

## 2. STRUCTURAL_ACCEPT（真锁）

| Owner | Pressers | Rationale |
|---|---|---|
| D0112 (TVS2200DRVR) | R0110 | R0110:Kelvin |
| Q0110 (SQJQ980EL) | J0601 | J0601:connector |
| U0207 (TPS82085SILR) | J0102 | J0102:connector |
| U0209 (TPS82085SILR) | Y0601 | Y0601:oscillator |
| U0308 (NCV59744MNADJTBG) | Y0402 | Y0402:oscillator |
| U0401 (AD9528BCPZ) | Y0402 | Y0402:oscillator |
| U1206 (TMP1075DSGR) | FID6 | FID6:fiducial |
| U0802 (TUSB1044RNQR) | U0701 | LPDDR/BGA keepout (protected) |

## 3. 本会话清障要点

| Ref | Action |
|---|---|
| L1201 / C0290 / R0502 / C0305 / C0418 / U0212 | 离热窗（D0112/U0203/U0211/U0606） |
| U0207 | 离 U0102 热窗（现压 J0102 → ACCEPT） |
| C0549 | force-park 离 U0214 硬焊盘 |
| R0323 | force-park 离 J1301 硬焊盘 |

## 4. 残留

- thermal movable: **(none)**
- movable hard pad: **(none)**
- hard courtyard movable: **12** — DENSITY_ACCEPT（高密度去耦/软件 courtyard，未以拉长 SW 为代价继续稀疏）
- edge connector ACCEPT: 15

## 5. 约束

- ≥1.5 mm 板边 GND 屏蔽带：可动件未再侵入。
- 未推送；未开 P0；未动 J1303/MH*/U0501/Y0402/Q0110；未撤销热 EP。
- assembly 已同步。
- **请 Reload Pcbnew**
