# 布局过孔/开槽压件与干涉清扫 — 2026-10-30

> **Authority:** Fei t52u — 丝印发现过孔/开槽上方元件异常；全面检查布局与干涉；P0 电源布线中途停止，**先修布局**
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`
> **JSON:** `D:/pascal-build/pcb/layout_via_interference_sweep_20261030.json`
> **Script:** `hardware/kicad/tools/layout_via_interference_sweep_20261030.py`
> **Status:** EXECUTED (write=True) — **未开 P0**；铜门禁 / placement freeze / 发板 **不变**
> **Time:** 2026-10-30T15:25:00 Asia/Shanghai

## 0. 一句话

人机未动。可动 soft 已从 **真开槽/NPTH** 上清走（soft 未锁残留 **0**）；MH 邻域与 hard↔soft 一并清让；挪 **62** 件；删孤儿短 stub **21** 段。assembly 丝印 PDF 已重生成。**不**续 P0 电源布线。

## 1. Hard locks（未触碰）

| Ref / class | Reason |
|---|---|
| J1201/J1202, SW120*, D12*, Q120* | HMI fixed |
| R1300–R1325, C1300–C1325 | 显示/板边邻域 KEEP（本轮扩 C13xx） |
| U0501 / U0701 / U0901 | MPSoC / LPDDR / ADRV |
| U0101/U0102 / J010* / R0110 | 电源入口 |
| J0601 / J110* / J130* | 连接器 keepout |
| MH* / FID* / BT* / Y0402 / T0401 / F04–F06 TP | 机械/时钟/探点 |

BGA 底 PDN 过孔场（U0501/U0701/U0901/U0101 投影 ±1 mm）**不**当异常 via-field 挪电容。

## 2. 审计范围

1. 真开槽 / NPTH 钻孔压 body/courtyard（跨 owner）
2. MH 螺钉 keepout r=3.2 mm 压 soft body
3. Soft 焊盘压异网 via 铜（非 BGA 底）
4. Soft 密 via 场（≥4，排除 BGA PDN 影）
5. 同面 courtyard：HH / HS / SS / MH
6. 板边越界；RF 区电源电感
7. 对照 assembly refdes-top/bottom.pdf 几何（脚本后已重导出）

- Via 总数: **1127**
- 真孔(NPTH/slot) pad: **36**
- MH keepout: **5**

## 3. 计数前后

| | before | after |
|---|---:|---:|
| courtyard total | 193 | 213 |
| hard_hard | 3 | 3 |
| hard_soft | 25 | 3 |
| soft_soft | 164 | 206 |
| mh courtyard | 1 | 1 |
| 真孔压件（全） | 33 | 7 |
| 真孔压 soft 未锁 | 26 | 0 |
| MH 压 soft | 27 | 12 |
| via-field soft(非BGA) | 0 | 0 |

- **Moved:** **62**
- **Deleted orphan stubs:** **21**（≤3 mm、靠旧位且不接新焊盘）
- **Backup:** `D:\pascal-build\pcb\pascal-sdr-min.before-via-interf-sweep-20261030-152500.kicad_pcb`
- **Assembly sync:** `assembly/refdes-top.pdf` + `refdes-bottom.pdf`（silk_map.py）

### 移动原因

| reason | n |
|---|---:|
| `clear_true_hole` | 26 |
| `clear_hard_soft` | 20 |
| `clear_mh` | 14 |
| `clear_pad_via` | 2 |

## 4. 移动清单（before → after）

| Ref | before (x,y) side | after (x,y) side | d mm | reason |
|---|---|---|---:|---|
| `C0569` | (155.595,171.745) F | (156.964,168.524) F | 3.5 | clear_true_hole |
| `C4920` | (157.071,149.371) F | (159.071,149.371) F | 2.0 | clear_true_hole |
| `C0570` | (158.595,173.345) F | (161.595,173.345) F | 3.0 | clear_true_hole |
| `C0204` | (157.781,171.576) F | (161.286,169.649) F | 4.0 | clear_true_hole |
| `R0441` | (157.015,170.475) F | (155.605,170.988) F | 1.5 | clear_true_hole |
| `R0309` | (120.225,189.765) B | (119.222,181.828) B | 8.0 | clear_true_hole |
| `C0203` | (146.455,192.755) B | (146.455,192.255) B | 0.5 | clear_true_hole |
| `R0133` | (129.225,186.515) B | (128.871,186.161) B | 0.501 | clear_true_hole |
| `C0125` | (119.455,194.455) B | (118.955,194.455) B | 0.5 | clear_true_hole |
| `C0132` | (115.205,195.005) B | (113.705,195.005) B | 1.5 | clear_true_hole |
| `R0132` | (122.825,195.315) B | (123.179,194.961) B | 0.501 | clear_true_hole |
| `R0166` | (155.765,193.975) B | (158.384,192.512) B | 3.0 | clear_true_hole |
| `R0168` | (150.015,193.725) B | (158.342,190.31) B | 9.0 | clear_true_hole |
| `R0137` | (129.975,189.515) B | (133.441,184.016) B | 6.5 | clear_true_hole |
| `R0719` | (129.015,192.225) B | (130.952,192.722) B | 2.0 | clear_true_hole |
| `D0104` | (115.145,189.545) B | (114.645,188.679) B | 1.0 | clear_true_hole |
| `C0222` | (145.755,194.705) B | (146.109,195.059) B | 0.501 | clear_true_hole |
| `R0339` | (128.875,194.2) B | (135.441,186.657) B | 10.0 | clear_true_hole |
| `D0201` | (134.645,191.995) B | (126.16,192.499) B | 8.5 | clear_true_hole |
| `C0162` | (152.005,193.705) B | (159.567,189.824) B | 8.5 | clear_true_hole |
| `C0126` | (106.755,193.455) B | (101.541,188.064) B | 7.5 | clear_true_hole |
| `R0139` | (154.015,193.975) B | (153.661,194.329) B | 0.501 | clear_true_hole |
| `R0300` | (128.725,190.265) B | (132.972,188.779) B | 4.499 | clear_true_hole |
| `C0225` | (143.455,194.505) B | (143.455,195.005) B | 0.5 | clear_true_hole |
| `R0136` | (135.975,194.015) B | (135.975,194.515) B | 0.5 | clear_true_hole |
| `C0131` | (139.595,193.145) B | (133.142,189.323) B | 7.5 | clear_true_hole |
| `D0401` | (128.391,165.829) F | (128.391,166.329) F | 0.5 | clear_mh |
| `C4928` | (104.303,195.828) F | (104.429,185.829) F | 10.0 | clear_mh |
| `C0232` | (174.345,191.395) B | (168.896,192.144) B | 5.5 | clear_mh |
| `C0557` | (129.9,163.38) B | (124.544,156.78) B | 8.5 | clear_mh |
| `D0102` | (103.545,190.745) B | (104.674,184.344) B | 6.5 | clear_mh |
| `C0187` | (178.255,189.755) B | (180.552,188.769) B | 2.5 | clear_mh |
| `D0105` | (102.645,194.995) B | (111.631,194.495) B | 9.0 | clear_mh |
| `C0541` | (127.244,159.545) B | (133.223,160.047) B | 6.0 | clear_mh |
| `C0539` | (125.85,159.235) B | (123.99,159.971) B | 2.0 | clear_mh |
| `C0475` | (132.255,162.605) B | (125.245,158.751) B | 8.0 | clear_mh |
| `C0471` | (130.025,158.025) B | (131.764,150.729) B | 7.5 | clear_mh |
| `C0205` | (173.095,190.895) B | (172.595,190.895) B | 0.5 | clear_mh |
| `FB0502` | (129.945,160.245) B | (132.864,162.176) B | 3.5 | clear_mh |
| `C0608` | (132.826,160.2) B | (139.306,160.704) B | 6.5 | clear_mh |
| `R0601` | (150.975,166.015) B | (144.519,165.26) B | 6.5 | clear_pad_via |
| `R0600` | (149.369,165.979) B | (151.369,165.979) B | 2.0 | clear_pad_via |
| `R0488` | (154.265,143.225) F | (161.286,149.625) F | 9.5 | clear_hard_soft |
| `C0401` | (162.0,165.0) F | (162.354,165.354) F | 0.501 | clear_hard_soft |
| `C0233` | (159.0,157.0) F | (164.923,164.427) F | 9.5 | clear_hard_soft |
| `C0213` | (149.0,175.0) F | (150.823,177.988) F | 3.5 | clear_hard_soft |
| `C0523` | (143.058,169.7) B | (143.562,165.228) B | 4.5 | clear_hard_soft |
| `C0906` | (173.005,137.705) B | (171.642,132.377) B | 5.5 | clear_hard_soft |
| `C0526` | (145.1,172.235) B | (135.683,170.985) B | 9.5 | clear_hard_soft |
| `C0448` | (139.495,172.025) B | (131.637,173.524) B | 8.0 | clear_hard_soft |
| `C0917` | (174.255,138.305) B | (170.327,132.511) B | 7.0 | clear_hard_soft |
| `C0916` | (173.505,140.455) B | (168.611,132.313) B | 9.5 | clear_hard_soft |
| `TP0362` | (147.7,171.4) B | (137.728,172.153) B | 10.0 | clear_hard_soft |
| `C0920` | (142.705,172.005) B | (133.234,168.796) B | 10.0 | clear_hard_soft |
| `C0542` | (130.85,132.985) B | (138.169,128.662) B | 8.5 | clear_hard_soft |
| `C0429` | (172.005,140.622) B | (166.791,146.013) B | 7.5 | clear_hard_soft |
| `C0443` | (170.525,139.745) B | (169.646,129.784) B | 10.0 | clear_hard_soft |
| `C0444` | (172.255,140.455) B | (169.521,139.219) B | 3.0 | clear_hard_soft |
| `C0568` | (130.576,136.45) B | (130.072,140.922) B | 4.5 | clear_hard_soft |
| `C0122` | (127.075,131.3) B | (133.547,126.598) B | 8.0 | clear_hard_soft |
| `R0438` | (170.515,136.825) B | (171.896,129.963) B | 7.0 | clear_hard_soft |
| `R0607` | (171.765,136.875) B | (176.193,129.039) B | 9.001 | clear_hard_soft |

## 5. 真孔/开槽 — 已修 vs 残留

### 已修（soft 未锁 true_hole → 0）

本轮 `clear_true_hole` 覆盖连接器槽孔/NPTH 上的阻容二极管等（含 J0101/J0102 槽、J1303 NPTH、SW120* NPTH 邻域可动件）。

### 残留真孔压件（Fei eyes / 锁件）

| Ref | locked | soft | hits |
|---|---|---|---|
| `U0107` | False | False | slot:J0101 |
| `U0403` | False | False | npth:J1303 |
| `U0104` | False | False | npth:J0103 |
| `U1209` | False | False | slot:J0101 |
| `C1302` | True | True | npth:J0101, slot:J0101, slot:J0101 |
| `J0601` | True | False | npth:SW1202, npth:SW1202, npth:SW1201, npth:SW1201 |
| `FID4` | True | False | slot:J0101 |

说明：`J0601`↔`SW120*`、`C1302`↔`J0101`、`FID4` 为锁件几何邻接；`U0107`/`U1209`/`U0104`/`U0403` 为硬件靠孔，**未自动挪**。

### MH keepout 残留（全为 HMI/C13 锁 soft）

| Ref | MH |
|---|---|
| `C1319` | MH3 |
| `C1305` | MH3 |
| `R1310` | MH4 |
| `R1309` | MH4 |
| `C1314` | MH3 |
| `R1313` | MH4 |
| `C1317` | MH3 |
| `R1314` | MH4 |
| `R1307` | MH4 |
| `R1315` | MH4 |
| `R1302` | MH4 |
| `R1308` | MH4 |

## 6. 干涉残留

- hard_hard: **3**（豁免对 J0102/U0102、U0101/U0102、J1201/SW1203）
- hard_soft: **3**（余量均为锁 soft / 连接器邻域）
- soft_soft: **206**（清孔/HS 代价上升；可再开 soft-only 精修）
- residual HS movable: **0**

## 7. Fei eyes（建议目视）

| Item | Class |
|---|---|
| `U0107` | true_hole [{"kind": "slot", "owner": "J0101"}] |
| `U0403` | true_hole [{"kind": "npth", "owner": "J1303"}] |
| `U0104` | true_hole [{"kind": "npth", "owner": "J0103"}] |
| `U1209` | true_hole [{"kind": "slot", "owner": "J0101"}] |
| `C1302` | true_hole [{"kind": "npth", "owner": "J0101"}, {"kind": "slot", "owner": "J0101"}, {"kind": "slot", "owner": "J0101"}] |
| `J0601` | true_hole [{"kind": "npth", "owner": "SW1202"}, {"kind": "npth", "owner": "SW1202"}, {"kind": "npth", "owner": "SW1201"}, {"kind": "npth", "owner": "SW1201"}] |
| `FID4` | true_hole [{"kind": "slot", "owner": "J0101"}] |
| `C1319` | mh_keepout [{"owner": "MH3"}] |
| `C1305` | mh_keepout [{"owner": "MH3"}] |
| `R1310` | mh_keepout [{"owner": "MH4"}] |
| `R1309` | mh_keepout [{"owner": "MH4"}] |
| `C1314` | mh_keepout [{"owner": "MH3"}] |
| `R1313` | mh_keepout [{"owner": "MH4"}] |
| `C1317` | mh_keepout [{"owner": "MH3"}] |
| `R1314` | mh_keepout [{"owner": "MH4"}] |
| `R1307` | mh_keepout [{"owner": "MH4"}] |
| `R1315` | mh_keepout [{"owner": "MH4"}] |
| `R1302` | mh_keepout [{"owner": "MH4"}] |
| `R1308` | mh_keepout [{"owner": "MH4"}] |
| `R1321` / `Q1201` | HS_near_HMI_or_conn |
| `D1215` / `U0307` | HS_near_HMI_or_conn |
| `TP0463` / `U0802` | HS_near_HMI_or_conn |
| `U0107` | hard_over_hole [{"kind": "slot", "owner": "J0101", "x": 116.6, "y": 188.55}] |
| `U0403` | hard_over_hole [{"kind": "npth", "owner": "J1303", "x": 157.195, "y": 150.95}] |
| `U0104` | hard_over_hole [{"kind": "npth", "owner": "J0103", "x": 133.5, "y": 192.25}] |
| `U1209` | hard_over_hole [{"kind": "slot", "owner": "J0101", "x": 107.4, "y": 188.55}] |
| `J0601` | hard_over_hole [{"kind": "npth", "owner": "SW1202", "x": 145.415, "y": 193.65}, {"kind": "npth", "owner": "SW1202", "x": 149.665, "y": 193.65}, {"kind": "npth", "owner": "SW1201", "x": 139.415, "y": 193.65}, {"kind": "npth", "owner": "SW1201", "x": 143.665, "y": 193.65}, {"kind": "npth", "owner": "SW1203", "x": 151.415, "y": 193.65}] |
| `FID4` | hard_over_hole [{"kind": "slot", "owner": "J0101", "x": 107.68, "y": 192.15}] |

## 8. 布线影响

- **P0 电源布线未继续**（按 Fei 中止）。
- 仅删除因挪件失联的短 stub **21** 段；无新功率环/热窗战役。
- 先前 LS/F24/RF TRIAL 铜未整段重布；Reload 后跑 DRC，若有孤儿再局部清。

## 9. 门禁

高速 / RF 长线 / 入口大电流 / 电源岛 freeze / placement freeze / 发板 → **仍 NO-GO**。布局清扫 ≠ 铜 GO。

## 10. 下一步建议

1. Reload PCB + DRC；对照新 assembly PDF 看槽孔/MH 邻域
2. 目视硬件靠孔：U0107、U1209、U0104、U0403
3. 可选：soft_soft 精修（仍不动 HMI）
4. 布局确认后再按 `routing-plan-priority-2026-10-30.md` 重开 **P0**

