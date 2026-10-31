# 模块外置 + 清试布铜 — 2026-10-31

> **Authority:** Fei t82u — 清已布线；非 HMI 按模块移到板外；人机交互元件不动
> **时区：** Asia/Shanghai（CST，UTC+8）
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`
> **Backup:** `D:/pascal-build/pcb/pascal-sdr-min.before-park-modules-20261031-180512.kicad_pcb`
> **JSON:** `D:/pascal-build/pcb/layout_park_modules_outside_20261031.json`
> **Status:** EXECUTED — 本地提交不推送；未开 P0；HMI/MH/FID 未动

## 0. 一句话

已删除全部 trial tracks/vias（zones 去 fill）；非人机交互器件按原理图模块分列停到板框右侧；HMI + MH/FID 留在原位，便于人工整体重摆。

## 1. Copper cleared

| 项 | 数量 |
|---|---:|
| segments before | 92 |
| vias before | 1127 |
| arcs before | 0 |
| segments removed | 92 |
| vias removed | 1127 |
| arcs removed | 0 |
| zone filled_polygon removed | 131 |
| segments after | 0 |
| tracks left (pcbnew verify) | 0 |

## 2. HMI / mech kept on board

- kept total: **120**
- on-board footprints (bbox): **120**
- parked outside: **1046**

### KEPT list

| Ref | Why | Side | X | Y | Value |
|---|---|---|---:|---:|---|
| BT1201 | HMI | F | 150.195 | 187.995 | ML414H IV01E |
| C1200 | KEPT_HMI_SHEET12 | F | 114.955 | 110.505 | 1uF/10V |
| C1201 | KEPT_HMI_SHEET12 | F | 115.765 | 115.155 | 1uF/10V |
| C1202 | KEPT_HMI_SHEET12 | F | 114.675 | 117.085 | 4.7uF/10V |
| C1203 | KEPT_HMI_SHEET12 | F | 116.975 | 115.155 | 100nF/10V |
| C1204 | KEPT_HMI_SHEET12 | F | 114.105 | 114.705 | 10nF/25V |
| C1205 | KEPT_HMI_SHEET12 | F | 108.755 | 116.955 | 100nF/10V |
| C1206 | KEPT_HMI_SHEET12 | F | 113.255 | 107.705 | DNP |
| C1207 | KEPT_HMI_SHEET12 | F | 112.205 | 110.005 | 47pF C0G |
| C1208 | KEPT_HMI_SHEET12 | F | 114.505 | 112.205 | DNP |
| C1209 | KEPT_HMI_SHEET12 | F | 108.145 | 128.635 | 4.7uF/10V |
| C1280 | HMI | F | 102.475 | 158.425 | 100nF/10V |
| C1281 | HMI | F | 102.475 | 165.625 | 100nF/10V |
| C1282 | HMI | B | 155.195 | 183.995 | 100nF/10V |
| C1300 | HMI | B | 161.875 | 174.645 | 10uF/10V |
| C1301 | HMI | B | 169.025 | 190.775 | 10uF/10V |
| C1302 | HMI | B | 109.025 | 193.775 | 10uF/10V |
| C1303 | HMI | B | 169.775 | 188.775 | 10uF/10V |
| C1304 | HMI | B | 110.025 | 191.275 | 10uF/10V |
| C1305 | HMI | F | 105.525 | 188.025 | 10uF/10V |
| C1306 | HMI | F | 176.025 | 188.275 | 10uF/10V |
| C1307 | HMI | B | 166.275 | 194.775 | 10uF/10V |
| C1308 | HMI | F | 101.505 | 187.255 | 100nF/10V |
| C1309 | HMI | B | 101.53 | 184.705 | 100nF/10V |
| C1310 | HMI | B | 109.755 | 188.205 | 100nF/10V |
| C1311 | HMI | F | 178.9 | 182.038 | 10uF/10V |
| C1312 | HMI | B | 105.255 | 180.705 | 100nF/10V |
| C1313 | HMI | F | 178.876 | 185.739 | 10uF/10V |
| C1314 | HMI | B | 105.755 | 188.455 | 10nF/10V |
| C1315 | HMI | B | 105.255 | 186.821 | 10nF/10V |
| C1316 | HMI | F | 104.005 | 187.955 | 10nF/10V |
| C1317 | HMI | B | 108.564 | 192.956 | 100nF/10V |
| C1318 | HMI | B | 104.005 | 183.705 | 100nF/10V |
| C1319 | HMI | F | 107.507 | 184.328 | 1uF/10V |
| C1320 | HMI | B | 106.775 | 175.275 | 4.7uF/10V |
| C1321 | HMI | F | 105.505 | 158.205 | 100pF/50V |
| C1322 | HMI | F | 106.275 | 177.525 | 4.7uF/10V |
| C1323 | HMI | F | 103.255 | 183.955 | 100nF/10V |
| C1324 | HMI | B | 103.505 | 187.955 | 100nF/10V |
| C1325 | HMI | B | 104.005 | 180.705 | 100nF/10V |
| D0115 | HMI | F | 167.25 | 193.955 | APHB1608CGKSURKC |
| D1201 | HMI | F | 163.16 | 193.955 | SK6805-1515 |
| D1202 | HMI | F | 159.07 | 193.955 | SK6805-1515 |
| D1211 | HMI | F | 121.3 | 177.25 | TPD1E10B06DPYR |
| D1212 | HMI | F | 136.995 | 174.195 | TPD1E10B06DPYR |
| D1213 | HMI | F | 124.495 | 184.195 | TPD1E10B06DPYR |
| D1214 | HMI | F | 134.695 | 179.495 | TPD1E10B06DPYR |
| D1215 | HMI | F | 136.948 | 171.529 | TPD1E10B06DPYR |
| FB1201 | HMI | B | 174.445 | 183.745 | BLM18KG121TN1D |
| FID1 | MH_FID | F | 106.048 | 148.046 | Fiducial |
| FID10 | MH_FID | F | 160.42 | 119.5 | Fiducial |
| FID2 | MH_FID | F | 174.048 | 132.046 | Fiducial |
| FID3 | MH_FID | F | 139.798 | 189.796 | Fiducial |
| FID4 | MH_FID | B | 106.5 | 191.5 | Fiducial |
| FID5 | MH_FID | B | 135.5 | 184.625 | Fiducial |
| FID6 | MH_FID | B | 104.5 | 132.5 | Fiducial |
| FID7 | MH_FID | F | 135.015 | 129.155 | Fiducial |
| FID8 | MH_FID | B | 127.455 | 162.936 | Fiducial |
| FID9 | MH_FID | F | 155.24 | 108.392 | Fiducial |
| J1201 | HMI | F | 163.16 | 190.3 | 33FXZT-SM1-GAN-TF |
| J1202 | HMI | F | 103.5 | 120.3 | 50207-00471-001 |
| L1201 | HMI | F | 114.092 | 182.384 | 4.7uH |
| L1202 | HMI | B | 107.695 | 180.395 | 4.7uH |
| L1203 | HMI | B | 154.555 | 174.645 | 10uH |
| MH1 | MH_FID | F | 103.6 | 103.6 | M2 |
| MH2 | MH_FID | F | 178.4 | 103.6 | M2 |
| MH3 | MH_FID | F | 103.6 | 192.4 | M2 |
| MH4 | MH_FID | F | 178.4 | 192.4 | M2 |
| MH5 | MH_FID | F | 128.945 | 160.95 | M2 |
| Q1201 | HMI | F | 106.245 | 174.275 | SI2301CDS-T1-GE3 |
| Q1202 | HMI | F | 102.745 | 178.475 | Si2302CDS-T1-GE3 |
| Q1203 | HMI | F | 107.995 | 159.225 | Si2302CDS-T1-GE3 |
| R1200 | KEPT_HMI_SHEET12 | F | 108.015 | 121.475 | 210k 1% |
| R1201 | KEPT_HMI_SHEET12 | F | 107.215 | 116.835 | 100k |
| R1202 | KEPT_HMI_SHEET12 | F | 106.775 | 113.915 | 10k |
| R1203 | KEPT_HMI_SHEET12 | F | 106.775 | 115.145 | 10k |
| R1204 | KEPT_HMI_SHEET12 | F | 107.705 | 126.955 | 1k |
| R1205 | KEPT_HMI_SHEET12 | F | 132.225 | 128.515 | 100k |
| R1206 | KEPT_HMI_SHEET12 | B | 119.863 | 140.446 | 100k |
| R1280 | HMI | F | 104.175 | 158.025 | 330 1% |
| R1300 | HMI | B | 105.245 | 178.275 | 100k |
| R1301 | HMI | F | 167.887 | 193.475 | 10k |
| R1302 | HMI | B | 177.0 | 192.5 | 10k DNP |
| R1303 | HMI | B | 170.675 | 193.765 | 10k |
| R1304 | HMI | F | 172.725 | 188.515 | 10k DNP |
| R1305 | HMI | B | 161.365 | 191.725 | 10k DNP |
| R1306 | HMI | B | 103.745 | 178.275 | 100k |
| R1307 | HMI | B | 179.0 | 189.0 | 10k |
| R1308 | HMI | B | 178.5 | 193.0 | 0 DNP |
| R1309 | HMI | B | 179.0 | 191.5 | 0 DNP |
| R1310 | HMI | F | 177.5 | 188.0 | 0 DNP |
| R1311 | HMI | B | 178.5 | 188.5 | 10.0k |
| R1312 | HMI | F | 169.975 | 179.015 | 10k |
| R1313 | HMI | B | 175.0 | 192.5 | 10k DNP |
| R1314 | HMI | B | 176.0 | 190.0 | 10k |
| R1315 | HMI | B | 177.5 | 190.0 | 10k DNP |
| R1316 | HMI | F | 106.765 | 166.725 | 10.0k |
| R1317 | HMI | B | 107.015 | 177.225 | 10.0k |
| R1318 | HMI | F | 110.515 | 142.225 | 100k |
| R1319 | HMI | F | 106.265 | 170.225 | 33 |
| R1320 | HMI | F | 102.2 | 148.225 | 100k |
| R1321 | HMI | F | 103.4 | 171.2 | 1.00k |
| R1322 | HMI | F | 105.515 | 167.225 | 200k |
| R1323 | HMI | F | 102.2 | 156.765 | 4.7k |
| R1324 | HMI | F | 104.265 | 166.225 | 4.7k |
| R1325 | HMI | F | 104.515 | 163.225 | 10k |
| SW1201 | HMI | F | 141.5 | 193.65 | SKRTLAE010 |
| SW1202 | HMI | F | 146.04 | 193.65 | SKRTLAE010 |
| SW1203 | HMI | F | 152.04 | 193.65 | SKRTLAE010 |
| U1201 | HMI | B | 157.995 | 174.645 | SGM3833BYTQ16G |
| U1202 | HMI | F | 108.995 | 151.795 | SN74LVC1T45DBVR |
| U1203 | HMI | B | 177.995 | 184.895 | TPS22918DBVR |
| U1204 | HMI | F | 102.936 | 139.878 | TMP1075DSGR |
| U1205 | HMI | F | 103.298 | 136.506 | TMP1075DSGR |
| U1206 | HMI | F | 104.85 | 132.0 | TMP1075DSGR |
| U1207 | HMI | F | 108.795 | 148.245 | SHT40-AD1F-R2 |
| U1208 | HMI | F | 108.295 | 144.795 | ISM330DHCXTR |
| U1209 | HMI | B | 108.495 | 184.895 | TPS70930QDBVRQ1 |
| U1210 | HMI | F | 108.025 | 155.795 | PCA9306DCUR |
| U1211 | HMI | F | 106.675 | 163.375 | RV-3028-C7 |

### KEPT_HMI (sheet12 fallback)

R1204, C1207, C1209, R1201, R1203, R1202, C1203, R1205, C1208, C1205, C1206, R1200, C1202, C1204, C1200, C1201, R1206


## 3. Module park map (right of outline)

Outline bbox: (99.975, 99.975) – (182.025, 196.025) mm

| Module | Label | Origin X | Count |
|---|---|---:|---:|
| 01 | 01_power_entry | 190.03 | 127 |
| 02 | 02_power_digital | 262.75 | 73 |
| 03 | 03_power_rf_clk | 313.5 | 139 |
| 04 | 04_clocks | 369.43 | 196 |
| 05 | 05_mpsoc | 459.89 | 108 |
| 06 | 06_ps_mio | 534.48 | 39 |
| 07 | 07_lpddr4 | 581.55 | 58 |
| 08 | 08_gth_gtr | 620.51 | 32 |
| 09 | 09_adrv_digital | 655.86 | 46 |
| 10 | 10_adrv_rf | 698.54 | 60 |
| 11 | 11_gnss | 743.68 | 73 |
| 13 | 13_storage_m2 | 802.49 | 4 |
| 14 | 14_mechanical | 857.75 | 64 |
| 49 | 49_aux | 886.53 | 27 |

Dwgs.User 标签在每列上方。同模块内 F/B 分子列，**未翻转**器件面。

## 4. Assembly

- `assembly/fp-positions.csv` + `fp-positions-park-modules-outside-20261031.csv`（1166 rows）

## 5. 约束 / 下一步

- 未推送；未开 P0 布线。
- **请 Reload Pcbnew**，按模块列把器件拖回板内做整体布局；HMI 已锁位勿动。
- 板边 ≥1.5 mm 屏蔽带在重摆时继续遵守。

