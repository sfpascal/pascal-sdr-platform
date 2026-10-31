# layout2: park by functional category for manual place — 2026-10-31

> **Authority:** Fei t85u — 手摆板按分类摆放，便于手摆
> **时区：** Asia/Shanghai（CST，UTC+8）
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min-layout2.kicad_pcb`
> **Backup:** `D:/pascal-build/pcb/pascal-sdr-min-layout2.before-sort-20261031-225356.kicad_pcb`
> **JSON:** `D:/pascal-build/pcb/layout2_sort_by_category_20261031-225356.json`
> **Reference (untouched):** `pascal-sdr-min.kicad_pcb`
> **Status:** EXECUTED — 本地提交不推送

## 0. 一句话

手摆板 layout2 板外元件已按**功能分类**重新分列停放（连接器优先），Dwgs.User 标签+数量；板上仅 MH/FID；无铜线。便于从右侧按类拖回。

## 1. Counts

| 项 | 数量 |
|---|---:|
| footprints total | 1166 |
| parked outside | 1151 |
| on board (MH/FID) | 15 |
| tracks/vias | 0 |
| old Dwgs labels removed | 15 |
| assembly rows | 1166 |
| main PCB untouched | True |
| flip unchanged | True |

### On-board refs

FID1, FID10, FID2, FID3, FID4, FID5, FID6, FID7, FID8, FID9, MH1, MH2, MH3, MH4, MH5

## 2. Category columns (right of outline, L→R)

Outline bbox: (99.975, 99.975) – (182.025, 196.025) mm

| Key | Label | Origin X | Count |
|---|---|---:|---:|
| A1 | A1_conn_USB_pwr_fan_AMOLED | 196.03 | 5 |
| A2 | A2_conn_RF_GPPO | 230.56 | 8 |
| A3 | A3_conn_B2B_M2_uSD_TC | 256.91 | 6 |
| B1 | B1_power_entry_IC | 329.9 | 25 |
| B2 | B2_power_entry_passives | 373.17 | 95 |
| C1 | C1_power_digital_IC | 423.73 | 19 |
| C2 | C2_power_digital_passives | 470.95 | 52 |
| D1 | D1_power_rf_clk_IC | 510.22 | 22 |
| D2 | D2_power_rf_clk_passives | 550.99 | 108 |
| E1 | E1_clocks_IC_Y | 605.41 | 14 |
| E2 | E2_clocks_passives | 660.48 | 178 |
| F1 | F1_mpsoc | 725.4 | 105 |
| F2 | F2_ps_mio | 793.56 | 38 |
| F3 | F3_lpddr4 | 839.53 | 58 |
| F4 | F4_gth_gtr | 883.09 | 31 |
| G1 | G1_adrv_digital | 923.04 | 41 |
| G2 | G2_adrv_rf | 970.32 | 54 |
| H1 | H1_gnss | 1010.06 | 71 |
| I1 | I1_hmi | 1063.47 | 103 |
| J1 | J1_storage_m2 | 1111.12 | 1 |
| K1 | K1_mechanical | 1135.75 | 12 |
| L1 | L1_aux | 1169.13 | 27 |
| M1 | M1_testpoints | 1202.47 | 78 |

每列上方 Dwgs.User 标签 + `n=…`；列内 **F / B 分子列**，**未翻转**器件面；同列内 IC 类优先于阻容。

### Category meaning

- **A1** USB-C / Nano-Fit 电源 / 风扇 / AMOLED FPC
- **A2** RF GPPO (ADRV+GNSS)
- **A3** B2B / M.2 / microSD / Tag-Connect
- **B/C/D** 电源入口 / 数字电源 / RF&时钟电源（IC 与阻容分列）
- **E** 时钟树（IC/晶振 vs 阻容）
- **F** MPSoC / MIO / LPDDR / GTH
- **G** ADRV 数字 / ADRV 射频
- **H** GNSS
- **I** HMI（含 12xx 与显示相关 13xx，按 12_hmi 原理图）
- **J** 存储周边（去掉 HMI 后的 13xx）
- **K/L** 结构 / 辅助
- **M** 全部测试点 TP*
- **N** ThermalWindow

## 3. How to open

1. 若 Pcbnew 仍开着 layout2：**File → Revert** 或关闭不保存后重开。
2. 打开 `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pro`。
3. 打开 **`pascal-sdr-min-layout2.kicad_pcb`**（手摆板）。
4. 从板右侧 Dwgs 分类列把器件拖回板内；参考板 `pascal-sdr-min.kicad_pcb` 勿改。

## 4. Assembly

- `assembly/fp-positions.csv`
- `assembly/fp-positions-layout2-sort-category-20261031-225356.csv`（1166 rows）

## 5. Timestamp

20261031-225356 Asia/Shanghai



## Follow-up (2026-10-31)
- Removed orphan standalone `pascal-sdr-min-layout2.kicad_pro`; use main `pascal-sdr-min.kicad_pro` boards entry for layout2. Also dropped accidental `*.kicad_pcb.kicad_pro` side files.

