# RF / 电源岛 / 高速 TRIAL 扇出 — 2026-10-26

> **Authority:** Fei t40u `1.6/1.8/3.2/3.3/3.4` bot尝试布线 + parent RF/PWR/HS TRIAL brief
> **Board:** `hardware/kicad/pascal-sdr-min/pascal-sdr-min.kicad_pcb`
> **Tool:** `hardware/kicad/tools/rf_pwr_hs_trial_fanout.py`
> **JSON:** `D:\pascal-build\pcb\rf_pwr_hs_trial_fanout.json`
> **Time:** 2026-10-26 13:08:08 Asia/Shanghai

## Gate statement (UNCHANGED — TRIAL ≠ GO)

- **电源岛最终铜 = NO-GO**（本文件仅为 SW→L→Cout 局部 TRIAL 扇出，**无**整面覆铜 / **不**抬 freeze）
- **RF 最终铜 = NO-GO**（仅 π / choke / 100pF 近端 stub；**无**天线/GPPO 长走线；F28/F29 板级+VNA 仍 OPEN）
- **高速最终铜 = NO-GO**（本轮 **SKIP** JESD/LPDDR/GTH/USB3/PCIe/SYSREF/SYNCIN 长度匹配；阻塞见下）
- 入口大电流最终铜 / placement freeze / 发板 / 供应门 → 仍 **NO-GO / CLOSED**
- 「bot 尝试布线」≠ 自动铜 GO

## Summary counts

| Metric | Count |
|---|---:|
| PWR TRIAL_ROUTED | 8 |
| PWR pad stitches | 4 |
| PWR skipped / blocked | 0 |
| RF TRIAL_ROUTED | 19 |
| RF skipped / blocked | 0 |
| HS escape stubs | 0 |
| Track segments added (approx) | 58 |

**Backup:** `D:\pascal-build\pcb\pascal-sdr-min.before-rf-pwr-hs-write-20261026-130808.kicad_pcb`

## 1) F25-PWR / power island TRIAL

Scope: reconnect short **SW→L→Cout** after CY Pass3 inductor moves. Local tracks only.
**No** plane pour. **No** claiming power-island freeze GO.

| Net | Status | A | B | Dist mm | W mm | Note |
|---|---|---|---|---:|---:|---|
| `/M1_POWER/02_power_digital/SW3` | TRIAL_ROUTED | U0203.29 | L0203.1 | 3.751 | 0.4 | TRIAL ≠ GO |
| `/M1_POWER/02_power_digital/SW4` | TRIAL_ROUTED | U0203.32 | L0204.1 | 3.505 | 0.4 | TRIAL ≠ GO |
| `/M1_POWER/02_power_digital/SW1` | TRIAL_ROUTED | U0203.4 | L0201.1 | 10.034 | 0.4 | TRIAL ≠ GO |
| `/M1_POWER/03_power_rf_clk/U0302_SW` | TRIAL_ROUTED | U0302.2 | L0302.1 | 3.5 | 0.4 | TRIAL ≠ GO |
| `3V6_PRE` | TRIAL_ROUTED | L0302.2 | C0458.1 | 5.969 | 0.4 | TRIAL ≠ GO |
| `/M1_POWER/03_power_rf_clk/U0304_SW` | TRIAL_ROUTED | U0304.2 | L0304.1 | 8.856 | 0.4 | TRIAL ≠ GO |
| `3V3_SSD` | TRIAL_ROUTED | L0304.2 | C0417.1 | 3.6 | 0.4 | TRIAL ≠ GO |
| `1.8V_DIG` | TRIAL_ROUTED | L0203.2 | C0569.1 | 7.618 | 0.4 | TRIAL ≠ GO |

### Pad stitches (U0203 multi-SW)

| Ref | Pads | Status | Note |
|---|---|---|---|
| U0203 | 2-3 | TRIAL | U0203 multi-SW pad stitch TRIAL ≠ GO |
| U0203 | 3-4 | TRIAL | U0203 multi-SW pad stitch TRIAL ≠ GO |
| U0203 | 9-10 | TRIAL | U0203 multi-SW pad stitch TRIAL ≠ GO |
| U0203 | 10-11 | TRIAL | U0203 multi-SW pad stitch TRIAL ≠ GO |

### PWR skipped (documented)

| Item | Reason |
|---|---|
| U0203 SW2 → L0202 | CY Pass3 south wrap ≈20 mm; exceeds local TRIAL max 12 mm — leave ratsnest; reposition L0202 or intermediate stitch later |
| L0201 → Cout (5V_DIG) | No Cout footprint within 12 mm of L0201 after CY; do not invent long island pour |
| L0202 → Cout (1.1V) | No Cout footprint within 12 mm of L0202 after CY |
| L0204 → Cout (3.3V_DIG) | Nearest Cout cross-side / >10 mm; skip |
| Full power-island pour / Kelvin / PDN | F25-PWR bench + freeze still NO-GO |

## 2) F28/F29 RF TRIAL (local stubs only)

Spirit of `f28-f29-board-sim-plan-2026-10-23.md` + π plan: **local** fanout around
π placeholder (0Ω + DNP), TCCH choke, 100pF C0G. **No** long RF to antennas/GPPO.
**No** claiming RF copper GO. Board-sim + VNA/EVM still required.

| Net | Status | A | B | Dist mm | W mm | Note |
|---|---|---|---|---:|---:|---|
| `/M4_RF/10_adrv9009_rf/RX1_M` | TRIAL_ROUTED | C1126.2 | C1127.1 | 3.044 | 0.2 | RF local stub TRIAL ≠ GO (π/100pF/choke) |
| `/M4_RF/10_adrv9009_rf/TX2_M` | TRIAL_ROUTED | C1119.2 | C1120.1 | 3.363 | 0.2 | RF local stub TRIAL ≠ GO (π/100pF/choke) |
| `/M4_RF/10_adrv9009_rf/TX2_P` | TRIAL_ROUTED | C1113.1 | R1104.1 | 2.241 | 0.2 | RF local stub TRIAL ≠ GO (π/100pF/choke) |
| `/M4_RF/10_adrv9009_rf/TX2_N` | TRIAL_ROUTED | C1113.2 | R1105.1 | 2.549 | 0.2 | RF local stub TRIAL ≠ GO (π/100pF/choke) |
| `/M4_RF/10_adrv9009_rf/TX1_BP` | TRIAL_ROUTED | C1105.1 | R1101.2 | 2.459 | 0.2 | RF local stub TRIAL ≠ GO (π/100pF/choke) |
| `/M4_RF/10_adrv9009_rf/TX2_BN` | TRIAL_ROUTED | C1114.2 | R1105.2 | 3.26 | 0.2 | RF local stub TRIAL ≠ GO (π/100pF/choke) |
| `/M4_RF/10_adrv9009_rf/TX2_BP` | TRIAL_ROUTED | C1114.1 | R1104.2 | 4.719 | 0.2 | RF local stub TRIAL ≠ GO (π/100pF/choke) |
| `/M4_RF/10_adrv9009_rf/TX1_BN` | TRIAL_ROUTED | C1105.2 | R1102.2 | 4.683 | 0.2 | RF local stub TRIAL ≠ GO (π/100pF/choke) |
| `/M4_RF/10_adrv9009_rf/ORX1_P` | TRIAL_ROUTED | C1136.1 | R1113.1 | 2.271 | 0.2 | RF local stub TRIAL ≠ GO (π/100pF/choke) |
| `/M4_RF/10_adrv9009_rf/ORX1_N` | TRIAL_ROUTED | C1136.2 | R1114.1 | 2.795 | 0.2 | RF local stub TRIAL ≠ GO (π/100pF/choke) |
| `/M4_RF/10_adrv9009_rf/ORX1_BN` | TRIAL_ROUTED | C1137.2 | R1114.2 | 2.475 | 0.2 | RF local stub TRIAL ≠ GO (π/100pF/choke) |
| `/M4_RF/10_adrv9009_rf/ORX1_BP` | TRIAL_ROUTED | C1137.1 | R1113.2 | 4.827 | 0.2 | RF local stub TRIAL ≠ GO (π/100pF/choke) |
| `/M4_RF/10_adrv9009_rf/ORX2_N` | TRIAL_ROUTED | C1143.2 | R1117.1 | 3.527 | 0.2 | RF local stub TRIAL ≠ GO (π/100pF/choke) |
| `/M4_RF/10_adrv9009_rf/ORX2_BP` | TRIAL_ROUTED | C1144.1 | R1116.2 | 3.583 | 0.2 | RF local stub TRIAL ≠ GO (π/100pF/choke) |
| `/M4_RF/10_adrv9009_rf/RX1_P` | TRIAL_ROUTED | C1122.1 | R1107.1 | 3.673 | 0.2 | RF local stub TRIAL ≠ GO (π/100pF/choke) |
| `/M4_RF/10_adrv9009_rf/RX1_BP` | TRIAL_ROUTED | C1123.1 | R1107.2 | 4.095 | 0.2 | RF local stub TRIAL ≠ GO (π/100pF/choke) |
| `/M4_RF/10_adrv9009_rf/RX2_P` | TRIAL_ROUTED | C1129.1 | R1110.1 | 3.74 | 0.2 | RF local stub TRIAL ≠ GO (π/100pF/choke) |
| `/M4_RF/10_adrv9009_rf/RX2_BP` | TRIAL_ROUTED | C1130.1 | R1110.2 | 4.585 | 0.2 | RF local stub TRIAL ≠ GO (π/100pF/choke) |
| `/M5_PERIPH/11_gnss/GNSS_RF` | TRIAL_ROUTED | L1101.1 | C1207.1 | 1.665 | 0.2 | RF local stub TRIAL ≠ GO (π/100pF/choke) |

### RF skipped (documented)

| Item | Reason |
|---|---|
| Balun T100x → SE / GPPO / antenna long routes | No same-side peer ≤6 mm on SE nets; long RF launch forbidden this pass; RF copper remains NO-GO until F28/F29 board-sim + VNA |
| TCCH L1001–L1004 RF pads → balun (TX1/2_P/N) | Cross-side (TCCH on B, balun on F) and/or >5 mm; no via RF launch this pass |
| RX2_ANT / antenna nets | Explicitly excluded (no antenna/GPPO routes) |
| 1.8V_TX stitch between TCCH bias pads | Bias rail island — not π signal stub; avoid power pour lookalike |
| F28/F29 board-level sim + first-article VNA/EVM | Still OPEN — simulation PASS alone does not close RF copper |

## 3) High-speed — SKIPPED this pass

Probe found **~230** HS-class pads (JESD/LPDDR/GTH/… on U0501/U0901/U0701) with **~200** lacking a track within 1.5 mm.

**Decision this pass: SKIP all HS escape stubs.**

Reasons:
1. Full JESD204B / LPDDR4 / GTH length matching is **not** 'trivial ratsnest'.
2. Parent brief: only short escapes if clearly not full channel — otherwise skip.
3. Blocker **S1**: fab stackup / impedance written signoff still outstanding (`docs/specs/f25-si-fab-stackup-impedance-signoff-pack-2026-10-26.md`).
4. Adding ad-hoc escape stubs without stackup / length budget risks false progress and still leaves high-speed copper **NO-GO**.

Next: wait for board-house stackup S1 → then constrained escape + SI length tables; do not treat any future HS TRIAL as GO until freeze checklist closes.

## 4) Explicit NO-GO remains

| Gate | Status after this pass |
|---|---|
| Power-island final copper | **NO-GO** (TRIAL stubs only) |
| RF final copper | **NO-GO** (local stubs only; F28/F29 board+VNA OPEN) |
| High-speed final (JESD/LPDDR/GTH/USB3/PCIe/SYSREF/SYNCIN) | **NO-GO** (skipped; needs fab stackup S1) |
| Entry high-current final | **NO-GO** (prior F24 TRIAL unchanged) |
| Placement freeze / 发板 | **NO-GO** |
| Supply freeze | **CLOSED** |

## 5) Reload

Reload Pcbnew from disk and re-run DRC. Expect new short stubs near TPS65400 / bucks / RF π.
Do **not** treat DRC-clean local stubs as freeze lift.

