# LS 低速试布 + F24 入口铜 TRIAL 草稿 — 2026-10-26

> **Authority:** Fei t40u `1.13 LS` + `1.5/3.1 F24` bot尝试布线；parent LS/F24 brief。
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`
> **Tool:** `hardware/kicad/tools/ls_f24_trial_route.py`
> **JSON:** `D:\pascal-build\pcb\ls_f24_trial_route.json`
> **Time:** 2026-10-26 13:01:01 Asia/Shanghai

## Gate statement (unchanged)

- **入口大电流铜 = NO-GO**（本文件仅为 TRIAL 草稿，**不**抬升 freeze / 不宣称 UIS 完成）。
- F24 PAD 纸面比对此前 **COND PASS**；UIS 台架仍 **OPEN**。
- RF / JESD / LPDDR / SYNCIN / GTH / USB3 / PCIe 最终铜、电源岛最终铜、placement freeze / 发板 → 仍 **NO-GO**。
- 供应门 **CLOSED**。
- 「bot 尝试布线」≠ 自动铜 GO。

## Summary counts

| Metric | Count |
|---|---:|
| LS ROUTED (same-side) | 25 |
| LS VIA_ROUTED | 4 |
| LS skipped / blockers | 0 |
| F24 TRIAL stubs/stitches | 12 |
| Soft courtyard shoves | 18 |
| Track segments added (approx) | 78 |
| Vias added | 4 |

**Backup:** `D:\pascal-build\pcb\pascal-sdr-min.before-ls-f24-20261026-130101.kicad_pcb`

## 1) LS — low-speed CONDITIONAL GO trial

Scope: I2C/UART-ish / GPIO / LED / fan PWM-TACH / PG / EN / RESET / local sense straps.
Prefer reconnecting ratsnest after CY Pass3 inductor/IC moves. **No power plane pour.**

| Net | Status | A | B | Dist mm | Note |
|---|---|---|---|---:|---|
| `/SUPV.FAN_TACH` | ROUTED | R0189.2 | R1321.2 | 4.931 | F.Cu |
| `/M5_PERIPH/12_hmi/LED_DOUT` | ROUTED | D1201.3 | D1202.1 | 5.071 | F.Cu |
| `/M5_PERIPH/12_hmi/RTC_SDA` | ROUTED | R1324.2 | U1211.4 | 2.019 | F.Cu |
| `/M5_PERIPH/12_hmi/RTC_SCL` | ROUTED | R1323.2 | U1210.6 | 8.053 | F.Cu |
| `/I2C0.SCL` | ROUTED | U1204.2 | U1205.2 | 3.25 | F.Cu |
| `/I2C0.SDA` | ROUTED | U0110.A4 | U0402.4 | 2.991 | F.Cu |
| `/HMI_IO.TEMP_ALERT_N` | ROUTED | U1204.3 | U1205.3 | 3.25 | F.Cu |
| `/HMI_IO.USER_KEY_N` | ROUTED | SW1202.1 | C0704.1 | 2.02 | F.Cu |
| `/SUPV.PWR_KEY` | ROUTED | R1316.2 | U0114.6 | 3.446 | F.Cu |
| `/M5_PERIPH/12_hmi/PCA_EN` | ROUTED | U1210.7 | C1321.1 | 5.14 | F.Cu |
| `/PWRCTL.OCXO_EN` | ROUTED | R0439.1 | TP0367.1 | 1.706 | B.Cu |
| `/M1_POWER/02b_power_core/PG_MPM` | VIA_ROUTED | U0208.1 | U0209.1 | 1.9 | VIA_ROUTED |
| `/M1_POWER/03_power_rf_clk/PG_2V5` | ROUTED | TP0363.1 | R0406.2 | 1.97 | B.Cu |
| `/M1_POWER/03_power_rf_clk/PG_3V6` | ROUTED | U0303.1 | R0403.2 | 4.981 | F.Cu |
| `/M1_POWER/03_power_rf_clk/PG_1P3A` | VIA_ROUTED | U0308.11 | U0312.15 | 2.642 | VIA_ROUTED |
| `/CLK_CTL.AD9528_RESET_B` | VIA_ROUTED | R0487.1 | U0410.4 | 2.321 | VIA_ROUTED |
| `/ADRV_CTL.RESET_B` | ROUTED | TP0961.1 | R0603.1 | 2.544 | B.Cu |
| `/PWRCTL.RF_EN` | ROUTED | U0311.1 | U0301.7 | 3.509 | F.Cu |
| `/M2.REFCLK_OE_N` | ROUTED | R0496.2 | U0403.19 | 4.073 | F.Cu |
| `/M2_CLOCK/04_clocks/9FGV_CKPWRGD` | ROUTED | R0493.2 | U0403.22 | 5.019 | F.Cu |
| `/M1_POWER/02_power_digital/1V8_ENSW` | ROUTED | R0204.1 | R0203.2 | 7.369 | B.Cu |
| `/SYS_PG` | VIA_ROUTED | U0203.23 | TP0162.1 | 2.5 | VIA_ROUTED |
| `/M1_POWER/01_power_entry/C2_ADCIN4` | ROUTED | R0141.1 | R0140.2 | 2.057 | B.Cu |
| `/M1_POWER/01_power_entry/C1_LDO_3V3` | ROUTED | R0122.1 | R0127.1 | 2.809 | B.Cu |
| `/M1_POWER/01_power_entry/C2_LDO_3V3` | ROUTED | R0133.1 | R0134.1 | 2.561 | B.Cu |
| `/M1_POWER/01_power_entry/C1_ADCIN3` | ROUTED | R0128.1 | R0127.2 | 3.131 | B.Cu |
| `/M1_POWER/01_power_entry/C1_ADCIN4` | ROUTED | R0130.1 | R0129.2 | 4.54 | F.Cu |
| `/M1_POWER/01_power_entry/C1_ADCIN1` | ROUTED | R0124.1 | U0101.2 | 4.092 | F.Cu |
| `/SUPV.FAN_PWM` | ROUTED | R0192.1 | Q1203.1 | 8.437 | F.Cu |

### LS blockers


## 2) F24 — entry copper TRIAL draft (NOT GO)

Footprints only: **D0101/D0102** (TVS1800), **Q0110** (SQJQ980EL), **D0113** (SMAJ24CA).
Short thick local pad stitches / escape stubs. **No** claim of ampacity, UIS, or freeze lift.

| Ref | Kind | Net | Status | Width mm | Note |
|---|---|---|---|---:|---|
| Q0110 | pad_stitch | `/M1_POWER/01b_vin_efuse/NF_CS` | TRIAL | 0.6 | PowerPAK dual CS pads local stitch — TRIAL not GO |
| Q0110 | escape_stub | `/M1_POWER/01b_vin_efuse/NF_IN` | TRIAL | 0.6 | NF_IN west stub toward SMAJ — TRIAL |
| Q0110 | escape_stub | `/M1_POWER/01b_vin_efuse/NF_D2` | TRIAL | 0.6 | NF_D2 west stub toward sense path — TRIAL |
| Q0110 | gate_stub | `/M1_POWER/01b_vin_efuse/NF_G1` | TRIAL | 0.3 | gate local stub — TRIAL |
| Q0110 | gate_stub | `/M1_POWER/01b_vin_efuse/NF_G2` | TRIAL | 0.3 | gate local stub — TRIAL |
| D0113 | escape_stub | `/M1_POWER/01b_vin_efuse/NF_IN` | TRIAL | 0.6 | SMAJ NF_IN east stub — TRIAL not GO / not UIS |
| D0101 | vbus_pad_stitch | `/USB_C1.VBUS` | TRIAL | 0.6 | TVS1800 VBUS pad stitch B.Cu — TRIAL draft, NOT entry copper GO |
| D0101 | escape_stub | `/USB_C1.VBUS` | TRIAL | 0.6 | TVS VBUS stub toward Type-C bay — TRIAL |
| D0101 | gnd_pad_stitch | `GND` | TRIAL | 0.6 | TVS GND pad stitch — TRIAL |
| D0102 | vbus_pad_stitch | `/M1_POWER/01_power_entry/C2_VBUS` | TRIAL | 0.6 | TVS1800 VBUS pad stitch B.Cu — TRIAL draft, NOT entry copper GO |
| D0102 | escape_stub | `/M1_POWER/01_power_entry/C2_VBUS` | TRIAL | 0.6 | TVS VBUS stub toward Type-C bay — TRIAL |
| D0102 | gnd_pad_stitch | `GND` | TRIAL | 0.6 | TVS GND pad stitch — TRIAL |

### F24 explicit non-claims

- Not entry high-current copper GO.
- Not UIS / surge bench complete.
- Not permission to widen `application-freeze-table` or blocked-items copper gates.
- Reload + DRC required; expect cleanup vs courtyard / zone keepouts.

## 3) Soft courtyard quick wins

| Soft | Away from hard | From | To | Side |
|---|---|---|---|---|
| C0403 | L0302 | [176.505, 149.455] | [174.905, 149.455] | F |
| R0328 | L0302 | [177.765, 149.475] | [179.365, 149.475] | F |
| R0410 | U0403 | [156.225, 152.515] | [154.625, 152.515] | F |
| C0401 | L0202 | [164.395, 169.095] | [164.395, 167.495] | F |
| R0314 | U0214 | [128.975, 170.265] | [130.575, 170.265] | B |
| C0415 | Y0403 | [172.145, 157.595] | [173.745, 157.595] | F |
| C0318 | L0304 | [177.145, 167.595] | [178.745, 167.595] | F |
| R0308 | U0214 | [126.975, 169.015] | [125.375, 169.015] | B |
| R0332 | L0302 | [177.725, 147.765] | [177.725, 146.165] | F |
| C0569 | U0303 | [155.595, 173.345] | [155.595, 171.745] | F |
| R0402 | L0302 | [175.265, 149.475] | [173.665, 149.475] | F |
| R0503 | U0214 | [126.975, 171.515] | [126.975, 173.115] | B |
| R0440 | L0302 | [176.015, 147.325] | [176.015, 145.725] | F |
| R0408 | L0304 | [178.015, 167.475] | [179.615, 167.475] | F |
| C0446 | U0204 | [165.025, 156.775] | [165.025, 155.175] | F |
| C0922 | U0214 | [128.955, 167.755] | [128.955, 166.155] | B |
| C0923 | U0214 | [126.955, 167.755] | [126.955, 166.155] | B |
| C0336 | L0202 | [162.955, 172.255] | [162.955, 173.855] | F |

## Frozen / not touched

- J1201/J1202/SW120* positions (HMI)
- J0101/J0102/U0101/U0102/R0110 structural positions
- RF / JESD / LPDDR / SYNCIN / GTH / USB3 / PCIe final copper
- entry high-current copper GO / UIS close
- power-island final copper / pours
- placement freeze / fab release
- application-freeze-table copper gate text (not widened to GO)

## Next

1. Reload Pcbnew from disk; run DRC on new LS tracks + F24 TRIAL stubs.
2. Fei: review F24 TRIAL geometry; keep gate NO-GO until UIS + explicit copper GO.
3. Continue LS on remaining short PG/EN/I2C after DRC cleanup.
4. Do **not** pour VIN/VBUS planes or claim entry GO from this pass.

## Revision

| Date | Change |
|---|---|
| 2026-10-26 | Initial LS + F24 TRIAL after CY Pass3 |
